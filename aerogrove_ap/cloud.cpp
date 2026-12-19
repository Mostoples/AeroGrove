#include "cloud.h"
#include "config.h"
#include <WiFi.h>
#include <Preferences.h>
#include <esp_http_client.h>
#include <esp_crt_bundle.h>
#include <cJSON.h>

static SemaphoreHandle_t lock;
static String pendingStatus;          // loop -> task
static String pendingCmd;             // task -> loop
static String staSsid, staPass;       // WiFi internet (flash NVS; bawaan dari config.h)
static volatile bool wifiChanged = false, scanHold = false;
static volatile uint32_t scanHoldAt = 0;

static String idToken;
static uint32_t tokenAt = 0;

struct Response { int code = -1; String body; String etag; };   // code hanya dipakai saat login

bool cloudEnabled() {
  return strlen(FB_EMAIL) && strlen(FB_PASSWORD);
}

String netSsid() {
  xSemaphoreTake(lock, portMAX_DELAY);
  String s = staSsid;
  xSemaphoreGive(lock);
  return s;
}

void netSetWifi(const String &ssid, const String &pass) {
  Preferences p;
  p.begin("net", false);
  p.putString("ssid", ssid);
  p.putString("pass", pass);
  p.end();
  xSemaphoreTake(lock, portMAX_DELAY);
  staSsid = ssid; staPass = pass;
  xSemaphoreGive(lock);
  scanHold = false;
  wifiChanged = true;
}

void netHoldForScan() {
  scanHoldAt = millis();
  scanHold = true;
}

static esp_err_t onHttp(esp_http_client_event_t *e) {
  Response *r = static_cast<Response *>(e->user_data);
  if (e->event_id == HTTP_EVENT_ON_HEADER && !strcasecmp(e->header_key, "ETag")) r->etag = e->header_value;
  else if (e->event_id == HTTP_EVENT_ON_DATA) r->body.concat((const char *)e->data, e->data_len);
  return ESP_OK;
}

static esp_http_client_handle_t newClient(const char *url, Response *r) {
  esp_http_client_config_t cfg = {};
  cfg.url = url;
  cfg.crt_bundle_attach = esp_crt_bundle_attach;    // sertifikat server diverifikasi
  cfg.event_handler = onHttp;
  cfg.user_data = r;
  cfg.timeout_ms = 8000;
  cfg.buffer_size = 2048;
  cfg.buffer_size_tx = 2560;                        // token login dikirim di URL (panjang)
  cfg.keep_alive_enable = true;
  cfg.max_authorization_retries = -1;
  return esp_http_client_init(&cfg);
}

// ------------------------------------------------------------ login email/password
static bool signIn() {
  cJSON *req = cJSON_CreateObject();
  cJSON_AddStringToObject(req, "email", FB_EMAIL);
  cJSON_AddStringToObject(req, "password", FB_PASSWORD);
  cJSON_AddBoolToObject(req, "returnSecureToken", true);
  char *payload = cJSON_PrintUnformatted(req);
  cJSON_Delete(req);
  if (!payload) return false;

  Response r;
  esp_http_client_handle_t c = newClient("https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=" FB_API_KEY, &r);
  if (c) {
    esp_http_client_set_method(c, HTTP_METHOD_POST);
    esp_http_client_set_header(c, "Content-Type", "application/json");
    esp_http_client_set_post_field(c, payload, strlen(payload));
    if (esp_http_client_perform(c) == ESP_OK) r.code = esp_http_client_get_status_code(c);
    esp_http_client_cleanup(c);
  }
  cJSON_free(payload);

  idToken = "";
  if (r.code == 200) {
    cJSON *j = cJSON_Parse(r.body.c_str());
    const cJSON *t = cJSON_GetObjectItem(j, "idToken");
    if (cJSON_IsString(t)) idToken = t->valuestring;
    cJSON_Delete(j);
  }
  if (!idToken.length()) { Serial.printf("[cloud] login gagal (HTTP %d) %s\n", r.code, r.body.c_str()); return false; }
  tokenAt = millis();
  Serial.println("[cloud] login Firebase berhasil");
  return true;
}

// ------------------------------------------------------------ akses database
static esp_http_client_handle_t db = nullptr;
static Response dbRes;

static void dbClose() {
  if (db) { esp_http_client_cleanup(db); db = nullptr; }
}

static int dbRequest(esp_http_client_method_t method, const char *path, const String *body = nullptr,
                     bool wantEtag = false, const char *ifMatch = nullptr) {
  String url = String(FB_DB_URL FB_ROOT) + path + ".json?auth=" + idToken;
  dbRes = Response();
  if (!db) db = newClient(url.c_str(), &dbRes);
  if (!db) return -1;
  esp_http_client_set_url(db, url.c_str());
  esp_http_client_set_method(db, method);
  esp_http_client_delete_header(db, "X-Firebase-ETag");
  esp_http_client_delete_header(db, "if-match");
  if (wantEtag) esp_http_client_set_header(db, "X-Firebase-ETag", "true");
  if (ifMatch)  esp_http_client_set_header(db, "if-match", ifMatch);
  esp_http_client_set_header(db, "Content-Type", "application/json");
  esp_http_client_set_post_field(db, body ? body->c_str() : nullptr, body ? body->length() : 0);

  if (esp_http_client_perform(db) != ESP_OK) { dbClose(); return -1; }
  const int code = esp_http_client_get_status_code(db);
  if (code == 401) { idToken = ""; dbClose(); }         // token kedaluwarsa/ditolak: login ulang
  if (code != 200 && code != 412) Serial.printf("[cloud] %s HTTP %d %s\n", path, code, dbRes.body.c_str());
  return code;
}

// Ambil lalu hapus <root>/cmd. Perintah hanya dipakai bila penghapusan berhasil (tepat satu kali).
// if-match mencegah perintah yang baru ditulis di sela GET dan DELETE ikut terhapus.
static bool pollCommand(bool discard) {       // true bila <root>/cmd sudah diperiksa/dikosongkan
  xSemaphoreTake(lock, portMAX_DELAY);
  const bool busy = pendingCmd.length() > 0;
  xSemaphoreGive(lock);
  if (busy) return false;

  if (dbRequest(HTTP_METHOD_GET, "/cmd", nullptr, true) != 200) return false;
  if (dbRes.body == "null") return true;
  if (!dbRes.etag.length()) return false;
  const String cmd = dbRes.body, etag = dbRes.etag;
  if (dbRequest(HTTP_METHOD_DELETE, "/cmd", nullptr, false, etag.c_str()) != 200) return false;
  if (discard) { Serial.println("[cloud] perintah lama (sebelum tersambung) dibuang"); return true; }

  xSemaphoreTake(lock, portMAX_DELAY);
  pendingCmd = cmd;
  xSemaphoreGive(lock);
  return true;
}

static void cloudTask(void *) {
  uint32_t tWifi = 0, tStatus = 0, tCmd = 0, tLogin = 0;
  bool fresh = true;                  // baru tersambung: buang perintah yang menumpuk saat offline
  for (;;) {
    vTaskDelay(pdMS_TO_TICKS(100));
    uint32_t now = millis();

    if (wifiChanged) {                  // WiFi diganti dari web
      wifiChanged = false;
      dbClose(); fresh = true; tWifi = 0;
      WiFi.disconnect();
      vTaskDelay(pdMS_TO_TICKS(300));
      continue;
    }
    if (scanHold && now - scanHoldAt >= 10000UL) scanHold = false;

    if (WiFi.status() != WL_CONNECTED) {
      fresh = true; dbClose();
      // coba ulang jarang-jarang: pemindaian WiFi mengganggu klien AP
      if (!scanHold && (!tWifi || now - tWifi >= 30000UL)) {
        xSemaphoreTake(lock, portMAX_DELAY);
        const String ssid = staSsid, pass = staPass;
        xSemaphoreGive(lock);
        if (ssid.length()) { tWifi = now; WiFi.begin(ssid.c_str(), pass.c_str()); }
      }
      continue;
    }
    if (!cloudEnabled()) continue;

    if (!idToken.length() || now - tokenAt >= 3000000UL) {   // token berlaku 60 menit, perbarui tiap 50
      if (tLogin && now - tLogin < 15000UL) continue;
      tLogin = now;
      dbClose();
      if (!signIn()) continue;
    }

    if (now - tCmd >= CLOUD_CMD_MS) {
      tCmd = now;
      if (pollCommand(fresh)) fresh = false;
    }

    if (idToken.length() && now - tStatus >= CLOUD_STATUS_MS) {
      tStatus = now;
      xSemaphoreTake(lock, portMAX_DELAY);
      String s = pendingStatus;
      pendingStatus = "";
      xSemaphoreGive(lock);
      if (s.length()) {
        s.remove(s.length() - 1);
        s += ",\"ts\":{\".sv\":\"timestamp\"}}";             // jam server Firebase
        dbRequest(HTTP_METHOD_PUT, "/status", &s);
      }
    }
  }
}

void cloudBegin() {
  lock = xSemaphoreCreateMutex();
  Preferences p;
  p.begin("net", false);
  staSsid = p.isKey("ssid") ? p.getString("ssid") : String(WIFI_STA_SSID);
  staPass = p.isKey("ssid") ? p.getString("pass") : String(WIFI_STA_PASS);
  p.end();
  WiFi.setAutoReconnect(false);
  xTaskCreatePinnedToCore(cloudTask, "cloud", 10240, nullptr, 1, nullptr, 0);
}

void cloudPublish(const String &json) {
  if (!lock) return;
  xSemaphoreTake(lock, portMAX_DELAY);
  pendingStatus = json;
  xSemaphoreGive(lock);
}

bool cloudTakeCommand(String &json) {
  if (!lock) return false;
  xSemaphoreTake(lock, portMAX_DELAY);
  json = pendingCmd;
  pendingCmd = "";
  xSemaphoreGive(lock);
  return json.length() > 0;
}
