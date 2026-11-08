# AeroGrove

**Eco-Modular Cooling Wall with Bamboo-Terracotta Composite and Aromatic Herbs Mitigating Urban Heat Island Effects in Tropical Public Space**

Tim SMA Negeri 1 & SMA Negeri 7 Surakarta, dibimbing Mersif Academy (2026).

Live: https://aero-grove.web.app · AIoT console: https://aero-grove.web.app/apps

## Isi repo

| Folder | Isi |
|---|---|
| `index.html`, `login.html`, `app.html`, `apps.html`, `css/`, `js/` | Web app (HTML/CSS/JS native + Firebase Auth & Realtime Database) |
| `assets/` | Gambar, model 3D (`.glb`), video untuk web |
| `firmware/` | Sketsa ESP32 node sensor (isi WiFi/akun sendiri) |
| `calibration/` | Skrip kalibrasi model pendinginan & kenyamanan (dataset Kaggle diunduh ulang ke `data/`) |
| `blender/` | Skrip Blender CLI untuk scene, render, musik, dan edit video |
| `video/hf_logo/`, `video/hf_profile/` | Proyek HyperFrames untuk logo intro & company profile |
| `brand/` | Logo AeroGrove (SVG/PNG) |
| `paper/` | Full paper (DOCX/PDF), skrip pembuat, gambar, gambar teknis LibreCAD (`cad/`) |
| `deck/` | Presentasi PowerPoint |
| `print/` | Poster A2 & brosur tri-fold |

Tidak disertakan: surat dispensasi (data pribadi), render Blender, aset Sketchfab, dataset mentah, dan video final (terlalu besar).

## Deploy

```bash
firebase deploy --only hosting,database --project aero-grove
```

`firebase.json` mengecualikan folder non-web (paper, deck, print, surat, dll.) dari hosting.
