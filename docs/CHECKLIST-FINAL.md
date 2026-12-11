# Checklist final — Superteam Long Tail Analytics

Deadline submit: **15 Des 2026 23:59 UTC / 16 Des 2026 08:59 WIT**
Deadline klaim Analyst access: **12 Des 2026 23:59 UTC / 13 Des 2026 08:59 WIT**
Sumber resmi: https://superteam.fun/earn/listing/long-tail-analytics-data-and-media-with-coingecko-data/

## Sudah disiapkan Azizi (tanpa tindakan pemilik)
- [x] Model skor transparan + attention gap + risk flags + data confidence
- [x] Dashboard (KPI insight, filter verdict/kategori, sort, search, metodologi, atribusi CoinGecko)
- [x] Client CoinGecko live (trending pools Solana + token info), key hanya dari environment/secure storage
- [x] Analyst access diklaim dan key terverifikasi lewat secure storage
- [x] Snapshot live asli tersimpan di `data/live-snapshot.json` (40 pool, 40 token-info, 0 error)
- [x] Board live dibangun dari snapshot: mode=live, generated_at=2026-12-11T10:10:50.005215+00:00, median health 63.3, fragile 5.0%
- [x] Mode demo sintetis berlabel jelas; mode live gagal keras tanpa key (anti data karangan)
- [x] README setup + How CoinGecko API is used + How Solana is used + .env.example tanpa key + .gitignore
- [x] Tes unit 6/6 (skor, summary, normalisasi API, snapshot live, key tidak bocor ke URL)
- [x] Naskah video ≤3 menit (`docs/VIDEO-SCRIPT.md`)
- [x] Draft deskripsi submit (`docs/SUBMISSION-DRAFT.md`)
- [x] Rencana screenshot/GIF + repo/live demo (`docs/SCREENSHOT-DAN-DEPLOY-PLAN.md`)
- [x] Repo publik dibuat: https://github.com/belangazizi-hub/solana-long-tail-health-index (manifest publik tanpa raw snapshot/secret)
- [ ] GitHub Pages diaktifkan (main/root) dan live demo terverifikasi: https://belangazizi-hub.github.io/solana-long-tail-health-index/

## Blocker pemilik (minimum, berurutan)
1. **Repo publik + live demo disetujui Firman 11 Des 2026 19:13 WIT.**
   Repo publik https://github.com/belangazizi-hub/solana-long-tail-health-index
   sudah dibuat (masih kosong); push paket ini ke branch main tertahan 403
   integrasi GitHub (repo baru belum masuk pilihan GitHub App Muse), jadi
   upload perlu lewat browser login Firman atau repo ditambahkan ke pilihan
   App lalu push diulang. Calon live demo:
   https://belangazizi-hub.github.io/solana-long-tail-health-index/ — GitHub
   Pages masih perlu diaktifkan dari branch main/root lewat browser login
   Firman, lalu URL demo diverifikasi bisa dibuka tanpa login. Raw snapshot
   CoinGecko tidak ikut publik.
2. **Setujui video final** (rekam sesuai naskah, upload YouTube/Loom/X publik).
3. **Setujui submit final** di Superteam sebelum 16 Des 08:59 WIT.

## Gerbang kualitas sebelum submit
- [x] Board live: mode=live, generated_at=2026-12-11T10:10:50.005215+00:00, 40 baris asli, tidak ada baris DEMO-*
- [x] Visual ringkasan board live masuk README `assets/live-board-summary.svg` (+ PNG lokal, bukan screenshot UI)
- [ ] Screenshot UI browser 2–4 dari board live masuk README `assets/` (VM ini tidak punya Chromium/browser)
- [ ] Angka di video/deskripsi = angka board live hari rekam
- [ ] Tidak ada key di repo, screenshot, video, atau board.json
- [ ] Link demo/repo/video bisa dibuka tanpa login
