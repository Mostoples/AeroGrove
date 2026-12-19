// Halaman web lokal AeroGrove (disajikan dari flash ESP32 di http://192.168.4.1)
#pragma once
#include <pgmspace.h>

static const char INDEX_HTML[] PROGMEM = R"AEROUI(<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AeroGrove</title>
<style>
:root{color-scheme:dark;--bg:#0c1310;--card:#16201b;--tile:#0f1713;--line:#243029;--ink:#e8f1ec;--mut:#8ea397;--acc:#3ecf8e;--accInk:#06140d;--bad:#ef6b5e;--warn:#e8b64c;--info:#5aa9e6}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:18px 16px 50px}
@font-face{font-family:'Fraunces';font-style:normal;font-weight:700;src:url(data:font/woff2;base64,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) format('woff2')}
.brand{display:flex;align-items:center;gap:.65rem;margin:0 0 18px;font-family:'Fraunces',Georgia,serif;font-weight:700;font-size:1.9rem;line-height:1;color:#fff}
.brand-logo{height:52px;width:auto;flex:none;background:#fff;border-radius:12px;padding:3px}
h1{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--mut);margin:0 0 16px}
code{font-family:ui-monospace,Consolas,monospace;font-size:.92em}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px}
h2{font-size:18px;margin:0 0 4px}
.lead{color:var(--mut);font-size:13.5px;margin:0 0 12px}
h3{font-size:12.5px;margin:18px 0 8px;color:var(--mut);font-weight:700;text-transform:uppercase;letter-spacing:.06em}
h3:first-of-type{margin-top:6px}
.bar{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:14px}
button{font:inherit;color:var(--ink);background:#1d2924;border:1px solid var(--line);padding:9px 14px;border-radius:10px;cursor:pointer}
button:hover:not(:disabled){border-color:var(--acc)}
button:disabled{opacity:.45;cursor:not-allowed}
button.pri,button.on{background:var(--acc);border-color:var(--acc);color:var(--accInk);font-weight:650}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.seg button{border:0;border-radius:0;background:#1d2924}
.seg button.on{background:var(--acc);color:var(--accInk)}
.chip{display:inline-flex;align-items:center;gap:8px;color:var(--mut);font-size:14px}
.dot{width:10px;height:10px;border-radius:50%;background:var(--mut);flex:none}
.dot.on{background:var(--acc);box-shadow:0 0 8px var(--acc)} .dot.bad{background:var(--bad)}
.cols{display:grid;gap:14px;grid-template-columns:1fr 1fr}
@media(max-width:820px){.cols{grid-template-columns:1fr}}
.pill{display:inline-block;padding:5px 14px;border-radius:99px;font-weight:700;font-size:13px;letter-spacing:.03em;background:var(--acc);color:var(--accInk)}
.pill.warn{background:var(--warn)} .pill.bad{background:var(--bad)} .pill.info{background:var(--info)}
.row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.tiles{display:grid;gap:10px;grid-template-columns:1fr 1fr 1fr}
@media(max-width:560px){.tiles{grid-template-columns:1fr 1fr}}
.tile{background:var(--tile);border:1px solid #1b2620;border-radius:12px;padding:12px 14px}
.tile small{display:block;color:var(--mut);font-size:13px}
.tile b{display:block;font-size:21px;margin-top:2px;font-variant-numeric:tabular-nums}
.tile b.sm{font-size:16px}
.tile.hi{border-color:var(--acc)} .tile.bad{border-color:var(--bad)}
.tile.bad b{color:var(--bad)}
canvas{width:100%;height:120px;display:block;margin-top:14px}
label.f{display:block;color:var(--mut);font-size:14px;margin:10px 0 4px}
input[type=range]{width:100%;accent-color:#2f7cf6}
input[type=number]{width:96px;font:inherit;color:var(--ink);background:#0b110e;border:1px solid var(--line);border-radius:10px;padding:9px 10px}
input[type=text],input[type=password]{width:100%;font:inherit;color:var(--ink);background:#0b110e;border:1px solid var(--line);border-radius:10px;padding:9px 10px}
#wList{width:100%;margin-top:10px}
input[type=color]{width:46px;height:38px;border:1px solid var(--line);border-radius:10px;background:#0b110e;padding:2px}
select{font:inherit;color:var(--ink);background:#0b110e;border:1px solid var(--line);border-radius:10px;padding:9px 10px}
.hr{border:0;border-top:1px solid var(--line);margin:16px 0}
.sw{display:flex;align-items:center;justify-content:space-between;padding:8px 0;border-bottom:1px solid #1b2620}
.sw:last-of-type{border-bottom:0}
.sw input{width:20px;height:20px;accent-color:var(--acc)}
.note{color:var(--mut);font-size:13px;margin-top:10px}
.alert{border-radius:12px;padding:10px 14px;margin-bottom:12px;font-weight:600;display:none}
.alert.bad{background:rgba(239,107,94,.15);border:1px solid var(--bad);color:var(--bad)}
.alert.warn{background:rgba(232,182,76,.13);border:1px solid var(--warn);color:var(--warn)}
.kv{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;color:var(--mut);font-size:14px}
.kv b{color:var(--ink);font-weight:600}
.mod{display:grid;gap:10px;grid-template-columns:1fr 1fr}
@media(max-width:560px){.mod{grid-template-columns:1fr}}
.ledsw{display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;margin-right:6px;border:1px solid #3b4a41}
fieldset{border:0;padding:0;margin:0} fieldset:disabled{opacity:.45}
</style>
</head>
<body>
<div class="wrap">
  <h1 class="brand"><img class="brand-logo" alt="" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgNzAgNzQwIDQ3MCIgd2lkdGg9Ijc0MCIgaGVpZ2h0PSI0NzAiPjxzdHlsZT4jaGVyYnMsI3dpbmRHLCNhcmMsI3NwYXJre2Rpc3BsYXk6bm9uZX08L3N0eWxlPjxkZWZzPjxsaW5lYXJHcmFkaWVudCBpZD0idGVycmEiIHgxPSIwIiB5MT0iMCIgeDI9IjEiIHkyPSIxIj48c3RvcCBvZmZzZXQ9IjAiIHN0b3AtY29sb3I9IiNkOTg4NGYiLz48c3RvcCBvZmZzZXQ9Ii41NSIgc3RvcC1jb2xvcj0iI2M0NmEzNyIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iI2EyNGYyNCIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJiYW1ib29WIiB4MT0iMCIgeTE9IjAiIHgyPSIxIiB5Mj0iMCI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjYjk4YTNlIi8+PHN0b3Agb2Zmc2V0PSIuMzUiIHN0b3AtY29sb3I9IiNlY2M3N2EiLz48c3RvcCBvZmZzZXQ9Ii43IiBzdG9wLWNvbG9yPSIjZDlhYzVjIi8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjYTk3NzJmIi8+PC9saW5lYXJHcmFkaWVudD48bGluZWFyR3JhZGllbnQgaWQ9ImdyZWVuQSIgeDE9IjAiIHkxPSIwIiB4Mj0iMSIgeTI9IjEiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iIzNmNmIzNSIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzJjNTIyOCIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJsZWFmRyIgeDE9IjAiIHkxPSIxIiB4Mj0iMSIgeTI9IjAiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iIzJmNWEyYiIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzVmOTQ1MCIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJsZWFmRzIiIHgxPSIwIiB5MT0iMSIgeDI9IjEiIHkyPSIwIj48c3RvcCBvZmZzZXQ9IjAiIHN0b3AtY29sb3I9IiM0Njc4M2QiLz48c3RvcCBvZmZzZXQ9IjEiIHN0b3AtY29sb3I9IiM3ZmFlNjgiLz48L2xpbmVhckdyYWRpZW50PjxsaW5lYXJHcmFkaWVudCBpZD0id2luZCIgeDE9IjAiIHkxPSIwIiB4Mj0iMSIgeTI9IjAiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iIzhmYWU4NiIgc3RvcC1vcGFjaXR5PSIuMiIvPjxzdG9wIG9mZnNldD0iLjM1IiBzdG9wLWNvbG9yPSIjOGZhZTg2Ii8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjYTljM2EwIiBzdG9wLW9wYWNpdHk9Ii44NSIvPjwvbGluZWFyR3JhZGllbnQ+PGNsaXBQYXRoIGlkPSJ0cmlDbGlwIj48cGF0aCBkPSJNIDMwIDUxOCBMIDI1MiAxNjAgTCAyNTIgNTE4IFoiLz48L2NsaXBQYXRoPjxyYWRpYWxHcmFkaWVudCBpZD0iaG9sZSIgY3g9Ii40NSIgY3k9Ii40IiByPSIuNiI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjNmUyYTEwIi8+PHN0b3Agb2Zmc2V0PSIuNzUiIHN0b3AtY29sb3I9IiM4YTNhMTciLz48c3RvcCBvZmZzZXQ9IjEiIHN0b3AtY29sb3I9IiNhMzRiMjAiLz48L3JhZGlhbEdyYWRpZW50PjwvZGVmcz48IS0tIGJ1c3VyICYgYmludGFuZyAtLT48cGF0aCBpZD0iYXJjIiBkPSJNIDEzMiAxNTAgUSAzNTYgLTM4IDU5MCAxMjgiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2MwNjgyZiIgc3Ryb2tlLXdpZHRoPSI1IiBzdHJva2UtbGluZWNhcD0icm91bmQiLz48cGF0aCBpZD0ic3BhcmsiIGQ9Ik0gNjI4IDE1MCBDIDYzMSAxNzAgNjQwIDE3OSA2NjAgMTgyIEMgNjQwIDE4NSA2MzEgMTk0IDYyOCAyMTQgQyA2MjUgMTk0IDYxNiAxODUgNTk2IDE4MiBDIDYxNiAxNzkgNjI1IDE3MCA2MjggMTUwIFoiIGZpbGw9IiNjMDY4MmYiLz48IS0tIGhlcmJhOiBsYXZlbmRlciwgc2FnZSwgcm9zZW1hcnkgKGRpIGJlbGFrYW5nIHNlZ2l0aWdhKSAtLT48ZyBpZD0iaGVyYnMiIHRyYW5zZm9ybT0idHJhbnNsYXRlKC00NiAtNikiPjxwYXRoIGQ9Ik0gMTE4IDQ3MCBDIDExMiAzODAgMTAwIDMwMCA5MiAxOTAiIHN0cm9rZT0iIzRkNmUzYyIgc3Ryb2tlLXdpZHRoPSI0IiBmaWxsPSJub25lIiBzdHJva2UtbGluZWNhcD0icm91bmQiLz48cGF0aCBkPSJNIDEyOCA0NTUgQyAxNDAgMzgwIDE1MCAzMzAgMTcwIDI1MCIgc3Ryb2tlPSIjNGQ2ZTNjIiBzdHJva2Utd2lkdGg9IjMuNSIgZmlsbD0ibm9uZSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIi8+PHBhdGggZD0iTSAxMDUgNDgwIEMgODAgNDMwIDYwIDQwMCA0MCAzODAiIHN0cm9rZT0iIzRkNmUzYyIgc3Ryb2tlLXdpZHRoPSIzIiBmaWxsPSJub25lIiBzdHJva2UtbGluZWNhcD0icm91bmQiLz48ZyBpZD0ibGF2IiBmaWxsPSIjN2M1OGE4Ij48ZWxsaXBzZSBjeD0iOTAiIGN5PSI5NiIgcng9IjciIHJ5PSIxMSIgZmlsbD0iIzlhN2NjNiIvPjxlbGxpcHNlIGN4PSI4MyIgY3k9IjExNCIgcng9IjgiIHJ5PSIxMiIgdHJhbnNmb3JtPSJyb3RhdGUoLTI1IDgzIDExNCkiLz48ZWxsaXBzZSBjeD0iOTkiIGN5PSIxMTYiIHJ4PSI4IiByeT0iMTIiIHRyYW5zZm9ybT0icm90YXRlKDI1IDk5IDExNikiLz48ZWxsaXBzZSBjeD0iODIiIGN5PSIxMzgiIHJ4PSI5IiByeT0iMTMiIHRyYW5zZm9ybT0icm90YXRlKC0yNSA4MiAxMzgpIiBmaWxsPSIjOGQ2YmJiIi8+PGVsbGlwc2UgY3g9IjEwMSIgY3k9IjE0MCIgcng9IjkiIHJ5PSIxMyIgdHJhbnNmb3JtPSJyb3RhdGUoMjUgMTAxIDE0MCkiIGZpbGw9IiM2YzRhOTgiLz48ZWxsaXBzZSBjeD0iODQiIGN5PSIxNjMiIHJ4PSI5IiByeT0iMTMiIHRyYW5zZm9ybT0icm90YXRlKC0yNSA4NCAxNjMpIi8+PGVsbGlwc2UgY3g9IjEwMiIgY3k9IjE2NSIgcng9IjkiIHJ5PSIxMyIgdHJhbnNmb3JtPSJyb3RhdGUoMjUgMTAyIDE2NSkiIGZpbGw9IiM4ZDZiYmIiLz48ZWxsaXBzZSBjeD0iODYiIGN5PSIxODgiIHJ4PSI4IiByeT0iMTIiIHRyYW5zZm9ybT0icm90YXRlKC0yNSA4NiAxODgpIiBmaWxsPSIjNmM0YTk4Ii8+PGVsbGlwc2UgY3g9IjEwMyIgY3k9IjE5MCIgcng9IjgiIHJ5PSIxMiIgdHJhbnNmb3JtPSJyb3RhdGUoMjUgMTAzIDE5MCkiLz48cGF0aCBkPSJNIDkwIDkyIEwgOTIgMjAwIiBzdHJva2U9IiM1YzdhNDUiIHN0cm9rZS13aWR0aD0iMi41Ii8+PC9nPjxwYXRoIGQ9Ik0gMTQ2IDQ3MCBDIDE1MCA0MDAgMTYwIDMzMCAxNzYgMjUwIiBzdHJva2U9IiM0ZDZlM2MiIHN0cm9rZS13aWR0aD0iMy41IiBmaWxsPSJub25lIiBzdHJva2UtbGluZWNhcD0icm91bmQiLz48ZyBpZD0ibGF2MiIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoNzAgNzApIHJvdGF0ZSgxMiA5MCAyMDApIHNjYWxlKC44NSkiIGZpbGw9IiM3YzU4YTgiPjxlbGxpcHNlIGN4PSI5MCIgY3k9Ijk2IiByeD0iNyIgcnk9IjExIiBmaWxsPSIjOWE3Y2M2Ii8+PGVsbGlwc2UgY3g9IjgzIiBjeT0iMTE0IiByeD0iOCIgcnk9IjEyIiB0cmFuc2Zvcm09InJvdGF0ZSgtMjUgODMgMTE0KSIvPjxlbGxpcHNlIGN4PSI5OSIgY3k9IjExNiIgcng9IjgiIHJ5PSIxMiIgdHJhbnNmb3JtPSJyb3RhdGUoMjUgOTkgMTE2KSIvPjxlbGxpcHNlIGN4PSI4MiIgY3k9IjEzOCIgcng9IjkiIHJ5PSIxMyIgdHJhbnNmb3JtPSJyb3RhdGUoLTI1IDgyIDEzOCkiIGZpbGw9IiM4ZDZiYmIiLz48ZWxsaXBzZSBjeD0iMTAxIiBjeT0iMTQwIiByeD0iOSIgcnk9IjEzIiB0cmFuc2Zvcm09InJvdGF0ZSgyNSAxMDEgMTQwKSIgZmlsbD0iIzZjNGE5OCIvPjxlbGxpcHNlIGN4PSI4NCIgY3k9IjE2MyIgcng9IjkiIHJ5PSIxMyIgdHJhbnNmb3JtPSJyb3RhdGUoLTI1IDg0IDE2MykiLz48ZWxsaXBzZSBjeD0iMTAyIiBjeT0iMTY1IiByeD0iOSIgcnk9IjEzIiB0cmFuc2Zvcm09InJvdGF0ZSgyNSAxMDIgMTY1KSIgZmlsbD0iIzhkNmJiYiIvPjxlbGxpcHNlIGN4PSI4NiIgY3k9IjE4OCIgcng9IjgiIHJ5PSIxMiIgdHJhbnNmb3JtPSJyb3RhdGUoLTI1IDg2IDE4OCkiIGZpbGw9IiM2YzRhOTgiLz48ZWxsaXBzZSBjeD0iMTAzIiBjeT0iMTkwIiByeD0iOCIgcnk9IjEyIiB0cmFuc2Zvcm09InJvdGF0ZSgyNSAxMDMgMTkwKSIvPjxwYXRoIGQ9Ik0gOTAgOTIgTCA5MiAyMDAiIHN0cm9rZT0iIzVjN2E0NSIgc3Ryb2tlLXdpZHRoPSIyLjUiLz48L2c+PCEtLSBzYWdlOiBkYXVuIGxlYmFyIC0tPjxnIGZpbGw9InVybCgjbGVhZkcyKSI+PHBhdGggZD0iTSAxMTYgMzMwIEMgODAgMzAwIDMwIDMwMCA0IDMxOCBDIDMyIDM0NSA4NCAzNTAgMTE2IDMzMCBaIi8+PHBhdGggZD0iTSAxMjAgNDAwIEMgOTAgMzYwIDQwIDM1MCAxNCAzNjAgQyAzNiAzOTUgODYgNDEyIDEyMCA0MDAgWiIgZmlsbD0idXJsKCNsZWFmRykiLz48cGF0aCBkPSJNIDEwNCA0NDAgQyA3MCA0MzAgMzQgNDUwIDIyIDQ3MCBDIDUyIDQ4MiA4OCA0NzAgMTA0IDQ0MCBaIi8+PHBhdGggZD0iTSAxMzIgMzMwIEMgMTQwIDI5MCAxNzIgMjYyIDIwNiAyNTQgQyAyMDAgMjkwIDE3MCAzMjAgMTMyIDMzMCBaIiBmaWxsPSJ1cmwoI2xlYWZHKSIvPjxwYXRoIGQ9Ik0gMTQyIDM5MiBDIDE2MCAzNjAgMTk2IDM1MCAyMTggMzUyIEMgMjA0IDM4MCAxNzIgMzk2IDE0MiAzOTIgWiIvPjwvZz48ZyBzdHJva2U9IiNlOWUzY2YiIHN0cm9rZS13aWR0aD0iMiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjc1IiBzdHJva2UtbGluZWNhcD0icm91bmQiPjxwYXRoIGQ9Ik0gMTEyIDMzMCBDIDgwIDMyMiA0MCAzMTggMTAgMzE4Ii8+PHBhdGggZD0iTSAxMTYgMzk5IEMgODYgMzgwIDQ4IDM2NiAxOCAzNjEiLz48cGF0aCBkPSJNIDEzNiAzMjggQyAxNTYgMzAwIDE4MCAyNzQgMjAyIDI1NyIvPjwvZz48L2c+PCEtLSBrYWtpIGtpcmkgaHVydWYgQTogc2VnaXRpZ2EgdGVyYWtvdGEgYmVycG9yaSBkYWxhbSBiaW5na2FpIGJhbWJ1IC0tPjxnIGlkPSJ0ZXJyYVRyaSI+PHBhdGggZD0iTSAzMCA1MTggTCAyNTIgMTYwIEwgMjUyIDUxOCBaIiBmaWxsPSJ1cmwoI3RlcnJhKSIvPjxnIGNsaXAtcGF0aD0idXJsKCN0cmlDbGlwKSI+PGcgaWQ9ImhvbGVzIj48ZWxsaXBzZSBjeD0iMjI2LjQiIGN5PSIzMzYuNyIgcng9IjEwIiByeT0iOC41IiBmaWxsPSJ1cmwoI2hvbGUpIi8+PHBhdGggZD0iTSAyMTguNCAzNDAuMiBBIDEwIDguNSAwIDAgMCAyMzQuNCAzNDAuMiIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMjA1LjciIGN5PSI0MDguNCIgcng9IjYiIHJ5PSI1LjEiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDIwMC45IDQxMC41IEEgNiA1LjEgMCAwIDAgMjEwLjUgNDEwLjUiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjE0MS41IiBjeT0iNDIyLjgiIHJ4PSIxMiIgcnk9IjEwLjIiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDEzMS45IDQyNy4wIEEgMTIgMTAuMiAwIDAgMCAxNTEuMSA0MjcuMCIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMTM5LjMiIGN5PSI0NTUuNCIgcng9IjEwIiByeT0iOC41IiBmaWxsPSJ1cmwoI2hvbGUpIi8+PHBhdGggZD0iTSAxMzEuMyA0NTguOSBBIDEwIDguNSAwIDAgMCAxNDcuMyA0NTguOSIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMTc3LjkiIGN5PSIzMTguMSIgcng9IjEwIiByeT0iOC41IiBmaWxsPSJ1cmwoI2hvbGUpIi8+PHBhdGggZD0iTSAxNjkuOSAzMjEuNiBBIDEwIDguNSAwIDAgMCAxODUuOSAzMjEuNiIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMjM5LjIiIGN5PSI0NTQuNyIgcng9IjEyIiByeT0iMTAuMiIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMjI5LjYgNDU4LjkgQSAxMiAxMC4yIDAgMCAwIDI0OC44IDQ1OC45IiBzdHJva2U9IiNlN2EwNzIiIHN0cm9rZS13aWR0aD0iMS42IiBmaWxsPSJub25lIiBvcGFjaXR5PSIuNyIvPjxlbGxpcHNlIGN4PSIxMDUuNyIgY3k9IjQyOC44IiByeD0iMTAiIHJ5PSI4LjUiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDk3LjcgNDMyLjMgQSAxMCA4LjUgMCAwIDAgMTEzLjcgNDMyLjMiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9Ijk4LjQiIGN5PSI0ODIuMCIgcng9IjYiIHJ5PSI1LjEiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDkzLjYgNDg0LjEgQSA2IDUuMSAwIDAgMCAxMDMuMiA0ODQuMSIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMTQ0LjYiIGN5PSI0OTguOCIgcng9IjkiIHJ5PSI3LjYiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDEzNy40IDUwMi4wIEEgOSA3LjY0OTk5OTk5OTk5OTk5OTUgMCAwIDAgMTUxLjggNTAyLjAiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjIyNi4xIiBjeT0iMjMyLjQiIHJ4PSIxMiIgcnk9IjEwLjIiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDIxNi41IDIzNi42IEEgMTIgMTAuMiAwIDAgMCAyMzUuNyAyMzYuNiIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iOTMuNyIgY3k9IjUwMy43IiByeD0iMTAiIHJ5PSI4LjUiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDg1LjcgNTA3LjIgQSAxMCA4LjUgMCAwIDAgMTAxLjcgNTA3LjIiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjIzOC4xIiBjeT0iMjU3LjIiIHJ4PSI4IiByeT0iNi44IiBmaWxsPSJ1cmwoI2hvbGUpIi8+PHBhdGggZD0iTSAyMzEuNyAyNjAuMCBBIDggNi44IDAgMCAwIDI0NC41IDI2MC4wIiBzdHJva2U9IiNlN2EwNzIiIHN0cm9rZS13aWR0aD0iMS42IiBmaWxsPSJub25lIiBvcGFjaXR5PSIuNyIvPjxlbGxpcHNlIGN4PSIyMDkuNSIgY3k9IjMxMS42IiByeD0iNiIgcnk9IjUuMSIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMjA0LjcgMzEzLjcgQSA2IDUuMSAwIDAgMCAyMTQuMyAzMTMuNyIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMTczLjIiIGN5PSIzNjQuNSIgcng9IjEyIiByeT0iMTAuMiIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMTYzLjYgMzY4LjcgQSAxMiAxMC4yIDAgMCAwIDE4Mi44IDM2OC43IiBzdHJva2U9IiNlN2EwNzIiIHN0cm9rZS13aWR0aD0iMS42IiBmaWxsPSJub25lIiBvcGFjaXR5PSIuNyIvPjxlbGxpcHNlIGN4PSIyMjQuNyIgY3k9IjQyNS45IiByeD0iNiIgcnk9IjUuMSIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMjE5LjkgNDI4LjAgQSA2IDUuMSAwIDAgMCAyMjkuNSA0MjguMCIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMjIwLjQiIGN5PSI0OTguOSIgcng9IjEyIiByeT0iMTAuMiIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMjEwLjggNTAzLjEgQSAxMiAxMC4yIDAgMCAwIDIzMC4wIDUwMy4xIiBzdHJva2U9IiNlN2EwNzIiIHN0cm9rZS13aWR0aD0iMS42IiBmaWxsPSJub25lIiBvcGFjaXR5PSIuNyIvPjxlbGxpcHNlIGN4PSIxNjYuMiIgY3k9IjQ4MC45IiByeD0iOSIgcnk9IjcuNiIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMTU5LjAgNDg0LjEgQSA5IDcuNjQ5OTk5OTk5OTk5OTk5NSAwIDAgMCAxNzMuNCA0ODQuMSIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMjMzLjQiIGN5PSIyOTcuNiIgcng9IjYiIHJ5PSI1LjEiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDIyOC42IDI5OS43IEEgNiA1LjEgMCAwIDAgMjM4LjIgMjk5LjciIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjIxNS40IiBjeT0iMzcwLjQiIHJ4PSIxMCIgcnk9IjguNSIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMjA3LjQgMzczLjkgQSAxMCA4LjUgMCAwIDAgMjIzLjQgMzczLjkiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjE3NS4xIiBjeT0iNTAyLjkiIHJ4PSI5IiByeT0iNy42IiBmaWxsPSJ1cmwoI2hvbGUpIi8+PHBhdGggZD0iTSAxNjcuOSA1MDYuMCBBIDkgNy42NDk5OTk5OTk5OTk5OTk1IDAgMCAwIDE4Mi4zIDUwNi4wIiBzdHJva2U9IiNlN2EwNzIiIHN0cm9rZS13aWR0aD0iMS42IiBmaWxsPSJub25lIiBvcGFjaXR5PSIuNyIvPjxlbGxpcHNlIGN4PSIyMDUuMSIgY3k9IjQ3OC4wIiByeD0iNyIgcnk9IjYuMCIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMTk5LjUgNDgwLjQgQSA3IDUuOTUgMCAwIDAgMjEwLjcgNDgwLjQiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjE4OC45IiBjeT0iNDU1LjIiIHJ4PSIxMCIgcnk9IjguNSIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMTgwLjkgNDU4LjcgQSAxMCA4LjUgMCAwIDAgMTk2LjkgNDU4LjciIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjE0MC40IiBjeT0iMzg4LjQiIHJ4PSIxMiIgcnk9IjEwLjIiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDEzMC44IDM5Mi42IEEgMTIgMTAuMiAwIDAgMCAxNTAuMCAzOTIuNiIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMjA4LjMiIGN5PSIyNzAuNyIgcng9IjEyIiByeT0iMTAuMiIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMTk4LjcgMjc0LjkgQSAxMiAxMC4yIDAgMCAwIDIxNy45IDI3NC45IiBzdHJva2U9IiNlN2EwNzIiIHN0cm9rZS13aWR0aD0iMS42IiBmaWxsPSJub25lIiBvcGFjaXR5PSIuNyIvPjxlbGxpcHNlIGN4PSIxMTguOCIgY3k9IjQ5OS40IiByeD0iNiIgcnk9IjUuMSIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMTE0LjAgNTAxLjUgQSA2IDUuMSAwIDAgMCAxMjMuNiA1MDEuNSIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMTkxLjIiIGN5PSIzOTEuMiIgcng9IjEwIiByeT0iOC41IiBmaWxsPSJ1cmwoI2hvbGUpIi8+PHBhdGggZD0iTSAxODMuMiAzOTQuNyBBIDEwIDguNSAwIDAgMCAxOTkuMiAzOTQuNyIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMjA5LjkiIGN5PSI0NDIuOSIgcng9IjkiIHJ5PSI3LjYiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDIwMi43IDQ0Ni4wIEEgOSA3LjY0OTk5OTk5OTk5OTk5OTUgMCAwIDAgMjE3LjEgNDQ2LjAiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjIyNy4zIiBjeT0iMzk5LjAiIHJ4PSIxMiIgcnk9IjEwLjIiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDIxNy43IDQwMy4yIEEgMTIgMTAuMiAwIDAgMCAyMzYuOSA0MDMuMiIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMTcyLjMiIGN5PSI0MzIuMiIgcng9IjciIHJ5PSI2LjAiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDE2Ni43IDQzNC42IEEgNyA1Ljk1IDAgMCAwIDE3Ny45IDQzNC42IiBzdHJva2U9IiNlN2EwNzIiIHN0cm9rZS13aWR0aD0iMS42IiBmaWxsPSJub25lIiBvcGFjaXR5PSIuNyIvPjxlbGxpcHNlIGN4PSIxMTkuMCIgY3k9IjQ2Ny43IiByeD0iNyIgcnk9IjYuMCIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMTEzLjQgNDcwLjIgQSA3IDUuOTUgMCAwIDAgMTI0LjYgNDcwLjIiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9Ijc5LjgiIGN5PSI0ODAuOSIgcng9IjciIHJ5PSI2LjAiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDc0LjIgNDgzLjQgQSA3IDUuOTUgMCAwIDAgODUuNCA0ODMuNCIgc3Ryb2tlPSIjZTdhMDcyIiBzdHJva2Utd2lkdGg9IjEuNiIgZmlsbD0ibm9uZSIgb3BhY2l0eT0iLjciLz48ZWxsaXBzZSBjeD0iMTI0LjciIGN5PSI0MDYuNCIgcng9IjYiIHJ5PSI1LjEiIGZpbGw9InVybCgjaG9sZSkiLz48cGF0aCBkPSJNIDExOS45IDQwOC41IEEgNiA1LjEgMCAwIDAgMTI5LjUgNDA4LjUiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PGVsbGlwc2UgY3g9IjYxLjkiIGN5PSI1MDIuNCIgcng9IjEzIiByeT0iMTEuMCIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gNTEuNSA1MDYuOSBBIDEzIDExLjA0OTk5OTk5OTk5OTk5OSAwIDAgMCA3Mi4zIDUwNi45IiBzdHJva2U9IiNlN2EwNzIiIHN0cm9rZS13aWR0aD0iMS42IiBmaWxsPSJub25lIiBvcGFjaXR5PSIuNyIvPjxlbGxpcHNlIGN4PSIxODIuMCIgY3k9IjQxMy4xIiByeD0iNyIgcnk9IjYuMCIgZmlsbD0idXJsKCNob2xlKSIvPjxwYXRoIGQ9Ik0gMTc2LjQgNDE1LjYgQSA3IDUuOTUgMCAwIDAgMTg3LjYgNDE1LjYiIHN0cm9rZT0iI2U3YTA3MiIgc3Ryb2tlLXdpZHRoPSIxLjYiIGZpbGw9Im5vbmUiIG9wYWNpdHk9Ii43Ii8+PC9nPjxwYXRoIGQ9Ik0gMzAgNTE4IEwgMjUyIDE2MCIgc3Ryb2tlPSIjMDAwIiBzdHJva2Utb3BhY2l0eT0iLjEyIiBzdHJva2Utd2lkdGg9IjE2Ii8+PC9nPjwvZz48ZyBpZD0iYmFtYm9vIj48cGF0aCBpZD0icG9sZURpYWciIGQ9Ik0gMjIgNTIwIEwgMjQ0IDE1OCIgc3Ryb2tlPSIjZDZhOTU3IiBzdHJva2Utd2lkdGg9IjIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiLz48cGF0aCBkPSJNIDIyIDUyMCBMIDI0NCAxNTgiIHN0cm9rZT0iI2YwZDA4YSIgc3Ryb2tlLXdpZHRoPSI3IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1vcGFjaXR5PSIuNyIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoLTQgLTIpIi8+PGcgaWQ9ImRpYWdOb2RlcyIgc3Ryb2tlPSIjOWI2ZDJiIiBzdHJva2Utd2lkdGg9IjQiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCI+PHBhdGggZD0iTSA0OC4yIDQ1Ni4zIEwgNjYuOSA0NjcuOSIvPjxwYXRoIGQ9Ik0gOTcuMCAzNzYuNyBMIDExNS43IDM4OC4yIi8+PHBhdGggZD0iTSAxNDUuOCAyOTcuMCBMIDE2NC42IDMwOC42Ii8+PHBhdGggZD0iTSAxOTQuNyAyMTcuNCBMIDIxMy40IDIyOC45Ii8+PC9nPjwhLS0gdGlhbmcgdGVnYWsgLS0+PHJlY3QgeD0iMjQ2IiB5PSIxNDYiIHdpZHRoPSIyNiIgaGVpZ2h0PSIzODAiIHJ4PSIxMCIgZmlsbD0idXJsKCNiYW1ib29WKSIvPjxnIGlkPSJ2Tm9kZXMiPjxyZWN0IHg9IjI0NCIgeT0iMjE1IiB3aWR0aD0iMzAiIGhlaWdodD0iNyIgcng9IjMuNSIgZmlsbD0iI2E5NzcyZiIvPjxyZWN0IHg9IjI0NiIgeT0iMjEzIiB3aWR0aD0iMjYiIGhlaWdodD0iMi41IiByeD0iMSIgZmlsbD0iI2YzZDQ4ZSIgb3BhY2l0eT0iLjgiLz48cmVjdCB4PSIyNDQiIHk9IjMwMCIgd2lkdGg9IjMwIiBoZWlnaHQ9IjciIHJ4PSIzLjUiIGZpbGw9IiNhOTc3MmYiLz48cmVjdCB4PSIyNDYiIHk9IjI5OCIgd2lkdGg9IjI2IiBoZWlnaHQ9IjIuNSIgcng9IjEiIGZpbGw9IiNmM2Q0OGUiIG9wYWNpdHk9Ii44Ii8+PHJlY3QgeD0iMjQ0IiB5PSIzODUiIHdpZHRoPSIzMCIgaGVpZ2h0PSI3IiByeD0iMy41IiBmaWxsPSIjYTk3NzJmIi8+PHJlY3QgeD0iMjQ2IiB5PSIzODMiIHdpZHRoPSIyNiIgaGVpZ2h0PSIyLjUiIHJ4PSIxIiBmaWxsPSIjZjNkNDhlIiBvcGFjaXR5PSIuOCIvPjxyZWN0IHg9IjI0NCIgeT0iNDcwIiB3aWR0aD0iMzAiIGhlaWdodD0iNyIgcng9IjMuNSIgZmlsbD0iI2E5NzcyZiIvPjxyZWN0IHg9IjI0NiIgeT0iNDY4IiB3aWR0aD0iMjYiIGhlaWdodD0iMi41IiByeD0iMSIgZmlsbD0iI2YzZDQ4ZSIgb3BhY2l0eT0iLjgiLz48L2c+PC9nPjwhLS0ga2FraSBrYW5hbiBodXJ1ZiBBOiBsZW5na3VuZyBoaWphdSAtLT48cGF0aCBpZD0iZ3JlZW5BIiBmaWxsPSJ1cmwoI2dyZWVuQSkiIGZpbGwtcnVsZT0iZXZlbm9kZCIgZD0iTSAyODAgNTI0IEwgMjgwIDI1MiBDIDI4MiAxNzAgMzI2IDk4IDM3MiA4NiBDIDQxMiA3NiA0NDYgMTAyIDQ2NiAxNDYgTCA2MTggNDgwIEMgNjMyIDUxMCA2NjQgNTIwIDcxNiA1MjQgWiBNIDMwNiA1MjIgTCAzMDYgMjc0IEMgMzEwIDIyNiAzMzYgMTg4IDM2NCAxODQgQyAzODggMTgxIDQwMyAxOTYgNDEzIDIyMCBMIDU1MiA1MjIgWiIvPjwhLS0gZ2FyaXMgdGFuYWggbWVsZW5na3VuZyAtLT48cGF0aCBpZD0iZ3JvdW5kIiBkPSJNIDMwMCA1MjggQyA0MjAgNTA2IDU5MCA1MDQgNzI0IDUyOCBDIDU5MCA1MTggNDMwIDUyMCAzMDAgNTI4IFoiIGZpbGw9IiMzZjZiMzUiLz48IS0tIHBhbGFuZyA9IGRhdW4gLS0+PGcgaWQ9ImxlYWZCYXIiPjxwYXRoIGQ9Ik0gMzIyIDQ3MCBDIDM2MCAzODAgNDQwIDMwMCA1NjYgMjYyIEMgNTMwIDM3MCA0NDAgNDQ2IDMyMiA0NzAgWiIgZmlsbD0idXJsKCNsZWFmRykiLz48cGF0aCBkPSJNIDMzMCA0NjIgQyA0MTAgNDAwIDQ4MCAzMzAgNTYwIDI2OCIgc3Ryb2tlPSIjZjNlYWQyIiBzdHJva2Utd2lkdGg9IjMuNSIgZmlsbD0ibm9uZSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBvcGFjaXR5PSIuODUiLz48cGF0aCBkPSJNIDM1MiA1MDAgQyAzODAgNDUwIDQyMCA0MTggNDcwIDQwNCBDIDQ1MiA0NDYgNDEwIDQ4NiAzNTIgNTAwIFoiIGZpbGw9InVybCgjbGVhZkcyKSIvPjwvZz48IS0tIGFuZ2luIC0tPjxnIGlkPSJ3aW5kRyIgZmlsbD0idXJsKCN3aW5kKSI+PHBhdGggZD0iTSA1NjAgMzMwIEMgNjIwIDMwMCA2ODAgMzE2IDczMCAyOTYgQyA3NzYgMjc4IDgwMCAyNTAgODQ2IDI1OCBDIDgxMiAyNjIgNzkyIDI5MiA3NDIgMzE0IEMgNjkwIDMzNiA2MzAgMzIyIDU2NiAzNDQgWiIvPjxwYXRoIGQ9Ik0gNTcyIDM3MiBDIDYzMCAzNDYgNjkwIDM2MiA3NDIgMzQyIEMgNzkwIDMyNCA4MTIgMzAyIDg1MiAzMTIgQyA4MjAgMzE4IDgwMCAzNDAgNzUyIDM2MCBDIDcwMCAzODIgNjQwIDM2OCA1NzggMzg2IFoiIG9wYWNpdHk9Ii44Ii8+PHBhdGggZD0iTSA1ODYgNDE0IEMgNjQwIDM5NCA2OTYgNDA4IDc0NCAzOTIgQyA3ODQgMzc4IDgwNiAzNjAgODM4IDM2OCBDIDgxMCAzNzQgNzkwIDM5NCA3NTAgNDA4IEMgNzAyIDQyNiA2NTAgNDE0IDU5MiA0MjggWiIgb3BhY2l0eT0iLjYiLz48L2c+PC9zdmc+IA==">AeroGrove</h1>

  <div class="card bar">
    <span class="seg"><button id="bAuto">Otomatis</button><button id="bMan">Manual</button></span>
    <span class="pill" id="state">–</span>
    <button id="bReset">Mulai ulang alat</button>
    <span class="chip"><i class="dot" id="dot"></i><span id="connTxt">Menghubungkan…</span></span>
  </div>

  <div class="alert bad" id="aDry"></div>

  <div class="cols">
    <div class="card">
      <h2>Kondisi lingkungan &amp; energi</h2>
      <p class="lead">Data sensor yang dibaca alat setiap beberapa detik.</p>

      <h3>Udara &amp; air</h3>
      <div class="tiles">
        <div class="tile"><small>Suhu udara masuk</small><b id="tIn">–</b></div>
        <div class="tile"><small>Suhu udara keluar</small><b id="tOut">–</b></div>
        <div class="tile hi"><small>Penurunan suhu</small><b id="dT">–</b></div>
        <div class="tile"><small>Kelembapan masuk</small><b id="rhIn">–</b></div>
        <div class="tile"><small>Kelembapan keluar</small><b id="rhOut">–</b></div>
        <div class="tile" id="flT"><small>Air di bak</small><b id="fl" class="sm">–</b></div>
      </div>

      <h3>Listrik</h3>
      <div class="tiles">
        <div class="tile" id="ti0"><small>Arus baterai</small><b id="i1">–</b></div>
      </div>

      <h3>Grafik suhu</h3>
      <canvas id="cv"></canvas>
      <div class="note"><i class="ledsw" style="background:#3ecf8e"></i>Suhu masuk &nbsp; <i class="ledsw" style="background:#5aa9e6"></i>Suhu keluar</div>
    </div>

    <div class="card">
      <h2>Komponen modul</h2>
      <p class="lead">Keadaan setiap komponen saat ini.</p>
      <div class="tiles">
        <div class="tile hi" style="grid-column:span 3"><small>Kipas (4 unit)</small><b id="fanO">–</b></div>
        <div class="tile hi" style="grid-column:span 3"><small>Pompa peristaltik (2 unit)</small><b id="pp">–</b><small id="pps"></small></div>
        <div style="grid-column:1/-1;display:grid;gap:10px;grid-template-columns:1fr 1fr">
          <div class="tile"><small>Mist maker 1</small><b id="rlm1" class="sm">–</b></div>
          <div class="tile"><small>Mist maker 2</small><b id="rlm2" class="sm">–</b></div>
        </div>
        <div class="tile" style="grid-column:span 3"><small>Lampu</small><b id="led" class="sm">–</b></div>
      </div>
      <div class="note" id="mistNote"></div>

      <hr class="hr">
      <h3 style="margin-top:0">Aturan otomatis</h3>
      <div class="kv">
        <span>Mode sekarang</span><b id="cT">–</b>
        <span>Kipas</span><b id="cF">–</b>
        <span>Pompa peristaltik</span><b id="cP">–</b>
        <span>Mist maker</span><b id="cM">–</b>
      </div>
    </div>
  </div>

  <div class="cols" style="margin-top:14px">
    <div class="card">
      <h2>Kontrol manual</h2>
      <div class="note" id="manNote" style="margin:0 0 8px">Pilih mode <b>Manual</b> di atas untuk mengubah. Pengaman air habis untuk mist maker tetap aktif.</div>
      <h3>Pompa (selalu manual, 0 = mati)</h3>
      <label class="f">Pompa peristaltik, 2 unit (kekuatan): <b id="pumpv">0</b>%</label>
      <input type="range" id="pump" min="0" max="100" step="1" value="0">
      <div class="sw"><span>Lampu merah saat air habis</span><input type="checkbox" id="dryled" checked></div>
      <fieldset id="manSet" disabled>
        <h3>Kipas</h3>
        <label class="f">Kipas, 4 unit: <b id="fanv">0</b>%</label>
        <input type="range" id="fan" min="0" max="100" step="5" value="0">
        <h3>Saklar</h3>
        <div class="sw"><span>Mist maker 1</span><input type="checkbox" id="mist1"></div>
        <div class="sw"><span>Mist maker 2</span><input type="checkbox" id="mist2"></div>
        <h3>Lampu</h3>
        <div class="row"><input type="color" id="ledc" value="#ffa03c"><span class="chip"><input type="checkbox" id="ledon" checked style="width:20px;height:20px;accent-color:var(--acc)"> Lampu menyala</span>
          <button id="bWarm">Putih hangat</button></div>
        <label class="f" for="ledfx">Mode lampu</label>
        <select id="ledfx">
          <option value="0">Warna tetap</option>
          <option value="1">Running</option>
          <option value="2">Komet</option>
          <option value="3">Pelangi</option>
          <option value="4">Napas (redup-terang)</option>
          <option value="5">Isi-kosong</option>
        </select>
      </fieldset>
    </div>

    <div class="card">
      <h2>WiFi internet</h2>
      <p class="lead">Sambungkan alat ke WiFi rumah atau hotspot (2,4 GHz) agar data terkirim ke cloud.</p>
      <div class="chip"><i class="dot" id="wDot"></i><span id="wTxt">Memeriksa…</span></div>
      <div style="margin-top:12px"><button id="wScan">Cari jaringan</button></div>
      <select id="wList" hidden></select>
      <label class="f" for="wSsid">Nama WiFi</label>
      <input type="text" id="wSsid" maxlength="32" autocomplete="off" autocapitalize="off" spellcheck="false">
      <label class="f" for="wPass">Password (kosongkan bila jaringan terbuka)</label>
      <input type="password" id="wPass" maxlength="63" autocomplete="off">
      <label class="chip" style="margin-top:8px"><input type="checkbox" id="wShow"> Tampilkan password</label>
      <div class="row" style="margin-top:12px"><button id="wSave" class="pri">Simpan &amp; sambungkan</button><button id="wForget">Lupakan WiFi</button></div>
      <div class="note" id="wMsg">Saat alat pindah jaringan, sambungan ke WiFi AEROGROVE bisa terputus sebentar.</div>
    </div>
  </div>
</div>

<script>
const $=id=>document.getElementById(id);
let cfg=null, st=null, hist=[], polling=false;
const cm=s=>String(s).replace('.',',');
const fmt=(n,d=1,u='')=>(n==null||isNaN(n))?'–':cm(Number(n).toFixed(d))+u;

async function api(path,ms=2500){
  const c=new AbortController(), t=setTimeout(()=>c.abort(),ms);
  try{ const r=await fetch(path,{signal:c.signal,cache:'no-store'}); if(!r.ok) throw new Error('HTTP '+r.status); return await r.json(); }
  finally{ clearTimeout(t); }
}
const cmd=p=>api('/api/cmd?'+new URLSearchParams(p)).then(s=>{st=s;render(s);}).catch(()=>{});
const onoff=b=>b?'Menyala':'Mati';
const rgbhex=a=>'#'+a.map(v=>v.toString(16).padStart(2,'0')).join('');
const busy=el=>document.activeElement===el;
const LEDPAT={'dry-blink':'merah berkedip (air habis)','manual':'warna pilihan','cooling':'hijau (mendinginkan)','warm-white':'putih hangat','off':'mati'};

function render(s){
  const man=s.mode==='manual';
  $('bAuto').className=man?'':'on'; $('bMan').className=man?'on':'';
  const pill=$('state');
  if(s.dry){pill.textContent='AIR HABIS';pill.className='pill bad';}
  else if(man){pill.textContent='MANUAL';pill.className='pill info';}
  else {pill.textContent=s.hot?'MENDINGINKAN':'SIAGA (SEJUK)';pill.className='pill';}
  $('connTxt').textContent='Terhubung · '+s.clients+' perangkat · menyala '+Math.floor(s.up/60)+' mnt '+(s.up%60)+' dtk';
  $('dot').className='dot on';

  const ad=$('aDry');
  if(s.dry){ ad.textContent='Air di bak habis. Mist maker dimatikan (pompa tetap bisa dinyalakan). Isi air untuk melanjutkan.'; ad.style.display='block'; } else ad.style.display='none';
  $('tIn').textContent=fmt(s.tIn,1,' °C'); $('tOut').textContent=fmt(s.tOut,1,' °C'); $('dT').textContent=fmt(s.dT,1,' °C');
  $('rhIn').textContent=fmt(s.rhIn,0,'%'); $('rhOut').textContent=fmt(s.rhOut,0,'%');
  $('fl').textContent=s.dry?'HABIS':'Terisi'; $('flT').className='tile'+(s.dry?' bad':'');
  $('i1').textContent=s.iBat==null?'tidak terbaca':fmt(s.iBat,2,' A'); $('ti0').className='tile'+(s.iBat==null?' bad':'');

  $('fanO').textContent=s.fan>0?s.fan+'%':'Mati';
  $('pp').textContent=s.pump>0?fmt(s.pump,0,'%'):'Mati';
  $('pps').textContent='';
  $('rlm1').textContent=onoff(s.relay.mist1); $('rlm2').textContent=onoff(s.relay.mist2);  $('mistNote').textContent=(!s.relay.mist1&&!s.relay.mist2&&s.mistBlock)?'Mist maker ditahan: udara keluar sudah lembap.':'';
  $('led').innerHTML='<i class="ledsw" style="background:'+rgbhex(s.led.rgb)+'"></i>'+(LEDPAT[s.led.pat]||s.led.pat);
  $('cT').textContent=s.hot?'Panas (suhu masuk di atas '+cm(cfg.tHot)+' °C)':'Sejuk (suhu masuk di bawah '+cm(cfg.tCool)+' °C)';
  $('cF').textContent=cfg.fanMin+'% pada '+cm(cfg.tHot)+' °C, naik ke 100% pada '+cm(cfg.tFull)+' °C; saat sejuk '+cfg.fanStandby+'%';
  $('cP').textContent='Manual: nyala/mati diatur lewat slider pompa';
  $('cM').textContent='Menyala bila kelembapan masuk < '+cfg.mistOn+'%; ditahan bila kelembapan keluar > '+cfg.mistOff+'%';

  $('manSet').disabled=!man; $('manNote').style.display=man?'none':'';
  if(!busy($('fan'))){ $('fan').value=s.cmd.fan; $('fanv').textContent=s.cmd.fan; }
  if(!busy($('pump'))){ $('pump').value=s.cmd.pump; $('pumpv').textContent=s.cmd.pump; }
  for(const k of ['mist1','mist2']) if(!busy($(k))) $(k).checked=s.cmd.relay[k];
  if(!busy($('ledc'))) $('ledc').value='#'+s.cmd.led;
  if(!busy($('ledon'))) $('ledon').checked=s.cmd.ledOn;
  if(!busy($('dryled'))) $('dryled').checked=s.cmd.dryLed;
  if(!busy($('ledfx'))) $('ledfx').value=s.cmd.ledFx;

  hist.push({a:s.tIn,b:s.tOut}); if(hist.length>150) hist.shift();
  draw();
}

function draw(){
  const c=$('cv'), r=devicePixelRatio||1, w=c.clientWidth, h=c.clientHeight;
  if(c.width!==w*r){ c.width=w*r; c.height=h*r; }
  const x=c.getContext('2d'); x.setTransform(r,0,0,r,0,0); x.clearRect(0,0,w,h);
  const vals=hist.flatMap(q=>[q.a,q.b]).filter(v=>v!=null);
  if(vals.length<2) return;
  const lo=Math.floor(Math.min(...vals)-1), hi=Math.ceil(Math.max(...vals)+1), Y=v=>h-4-((v-lo)/(hi-lo))*(h-8);
  if(cfg){ x.setLineDash([2,4]); x.strokeStyle='#3b4a41'; x.lineWidth=1;
    for(const p of [cfg.tHot,cfg.tCool]) if(p>=lo&&p<=hi){ x.beginPath(); x.moveTo(0,Y(p)); x.lineTo(w,Y(p)); x.stroke(); } x.setLineDash([]); }
  for(const [k,col] of [['a','#3ecf8e'],['b','#5aa9e6']]){
    x.beginPath(); x.strokeStyle=col; x.lineWidth=2; x.lineJoin='round'; let started=false;
    hist.forEach((q,i)=>{ if(q[k]==null) return; const px=w-(hist.length-1-i)*(w/149), py=Y(q[k]); started?x.lineTo(px,py):x.moveTo(px,py); started=true; });
    x.stroke(); }
}

async function poll(){
  if(polling||!cfg) return; polling=true;
  try{ st=await api('/api/status'); render(st); }
  catch(e){ $('dot').className='dot bad'; $('connTxt').textContent='Koneksi terputus, mencoba lagi…'; }
  polling=false;
}
async function init(){
  for(;;){ try{ cfg=await api('/api/cfg'); break; }catch(e){ await new Promise(r=>setTimeout(r,1500)); } }
  poll(); setInterval(poll,1000);
}

/* ---------- kontrol ---------- */
$('bAuto').onclick=()=>cmd({mode:'auto'});
$('bMan').onclick=()=>cmd({mode:'manual'});
for(const id of ['fan','pump']){
  $(id).oninput=()=>{ $(id+'v').textContent=$(id).value; };
  $(id).onchange=()=>cmd({[id]:$(id).value});
}
for(const k of ['mist1','mist2']) $(k).onchange=()=>cmd({[k]:$(k).checked?1:0});
$('ledc').onchange=()=>cmd({led:$('ledc').value.slice(1),ledon:1});
$('ledon').onchange=()=>cmd({ledon:$('ledon').checked?1:0});
$('dryled').onchange=()=>cmd({dryled:$('dryled').checked?1:0});
$('ledfx').onchange=()=>{ cmd({ledfx:$('ledfx').value,ledon:1}); $('ledfx').blur(); };
$('bWarm').onclick=()=>cmd({led:'ffa03c',ledon:1});
$('bReset').onclick=async()=>{ if(!confirm('Mulai ulang alat? WiFi akan terputus beberapa detik.')) return;
  try{ await api('/api/reset'); }catch(e){} $('connTxt').textContent='Alat dimulai ulang…'; };

/* ---------- WiFi internet ---------- */
async function wifiStatus(){
  try{
    const w=await api('/api/wifi');
    $('wDot').className='dot'+(w.connected?' on':w.ssid?' bad':'');
    $('wTxt').textContent=!w.ssid?'Belum diatur':w.connected?'Tersambung ke '+w.ssid+' · '+w.ip:'Belum tersambung ke '+w.ssid+' (periksa password / sinyal)';
    if(!w.cloud) $('wTxt').textContent+=' · akun cloud belum diisi';
  }catch(e){}
}
async function wifiScan(){
  const b=$('wScan'); b.disabled=true; b.textContent='Mencari…';
  try{
    let r;
    for(let i=0;i<12;i++){ r=await api('/api/wifi/scan',8000); if(!r.busy) break; await new Promise(z=>setTimeout(z,1000)); }
    if(r.busy) throw new Error('Pencarian terlalu lama, coba lagi.');
    if(r.error) throw new Error(r.error);
    const l=$('wList'); l.length=0;
    l.add(new Option(r.list.length?'Pilih jaringan…':'Tidak ada jaringan ditemukan',''));
    for(const n of r.list.sort((a,b)=>b.rssi-a.rssi)) l.add(new Option(n.ssid+' ('+n.rssi+' dBm'+(n.open?', terbuka':'')+')',n.ssid));
    l.hidden=false;
  }catch(e){ $('wMsg').textContent=e.message==='HTTP 403'?'Sambungkan ke WiFi AEROGROVE untuk mengubah pengaturan.':'Gagal mencari jaringan, coba lagi.'; }
  b.disabled=false; b.textContent='Cari jaringan';
}
async function wifiSave(ssid,pass){
  try{
    const r=await fetch('/api/wifi/save',{method:'POST',body:new URLSearchParams({ssid,pass})}), j=await r.json();
    $('wMsg').textContent=j.ok?(ssid?'Tersimpan. Menyambungkan…':'WiFi dilupakan.'):j.error;
    if(j.ok) $('wPass').value='';
  }catch(e){ $('wMsg').textContent='Gagal menyimpan, coba lagi.'; }
}
$('wScan').onclick=wifiScan;
$('wList').onchange=()=>{ if($('wList').value){ $('wSsid').value=$('wList').value; $('wPass').focus(); } };
$('wShow').onchange=()=>{ $('wPass').type=$('wShow').checked?'text':'password'; };
$('wSave').onclick=()=>{ const s=$('wSsid').value, p=$('wPass').value;
  if(!s){ $('wMsg').textContent='Isi nama WiFi dulu.'; return; }
  if(p&&p.length<8){ $('wMsg').textContent='Password minimal 8 karakter.'; return; }
  wifiSave(s,p); };
$('wForget').onclick=()=>{ if(confirm('Lupakan WiFi internet?')) wifiSave('',''); };
wifiStatus(); setInterval(wifiStatus,3000);

addEventListener('resize',draw);
init();
</script>
</body>
</html>
)AEROUI";
