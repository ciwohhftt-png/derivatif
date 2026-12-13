# Derivatif

Dashboard derivatif crypto untuk Android (Capacitor 6). Semua data diambil langsung dari API publik exchange di dalam app, tanpa server.

Tab: **Screener** (semua koin perpetual USDT dari 7 exchange: cari, filter, urutkan) · **Ringkasan** (OI, funding, long/short per exchange) · **CVD** (spot + futures, live + historis) · **Heatmap** (estimasi likuidasi) · **Order Block** · **Likuidasi** (live via WebSocket).

```
www/index.html              <- seluruh app (HTML+JS+CSS), edit di sini
android/                    <- proyek Android (hasil `cap add android`, sudah dikustomisasi)
ci/derivatif.keystore       <- kunci tanda tangan tetap (lihat catatan keamanan)
.github/workflows/build-apk.yml
scripts/termux-*.sh         <- helper untuk Termux
scripts/make-icons.py       <- generator ikon launcher
```

## Cara pakai dari Termux + GitHub

APK dibuild di GitHub Actions (build Android langsung di Termux tidak praktis: butuh Android SDK + AGP yang tidak tersedia untuk ARM).

**Sekali saja:**

```bash
pkg install -y unzip
cd ~ && unzip /sdcard/Download/derivatif-project.zip -d derivatif && cd derivatif
bash scripts/termux-setup.sh                 # install git, gh, nodejs
git config --global user.name  "NAMA_KAMU"
git config --global user.email "EMAIL_KAMU"
gh auth login                                # GitHub.com -> HTTPS -> login via browser/token
git init -b main
gh repo create derivatif --private --source=. --remote=origin   # atau pakai repo yang sudah ada
```

**Tiap kali mengubah app:**

```bash
nano www/index.html                          # edit
bash scripts/termux-push.sh "ubah sesuatu"   # commit + push + pantau build
bash scripts/termux-get-apk.sh               # unduh APK -> buka installer
```

Build pertama makan ~5-8 menit (download Gradle + dependency), berikutnya lebih cepat. APK juga bisa diunduh dari tab **Actions** di GitHub (artifact `derivatif-apk`). Push tag `v1.2` (`git tag v1.2 && git push --tags`) akan membuat GitHub Release berisi APK.

Kalau repo kamu sudah ada, cukup salin isi folder ini ke repo itu (timpa `www/`, tambahkan `android/`, `ci/`, `.github/`, `scripts/`, `package*.json`, `capacitor.config.json`).

## Update dari APK lama

APK lama (`app-debug.apk`) ditandatangani dengan debug key milik mesin yang membuatnya, jadi **APK baru tidak bisa menimpa-install** dan Android akan menolak dengan "App not installed / konflik tanda tangan". Uninstall app lama sekali saja (tidak ada data penting: cuma preferensi di localStorage). Mulai dari APK ini, semua build memakai keystore tetap sehingga update berikutnya langsung menimpa. Versi otomatis naik di setiap build (`versionCode` = nomor run Actions).

## Keamanan keystore

`ci/derivatif.keystore` (password `derivatif`) di-commit supaya build bisa langsung jalan dan update tidak pernah konflik. Itu cukup untuk app pribadi yang di-sideload. **Kalau repo kamu publik** atau app akan dibagikan, buat keystore sendiri dan simpan di GitHub Secrets:

```bash
keytool -genkeypair -keystore my.keystore -alias derivatif -keyalg RSA -keysize 2048 -validity 36500
base64 -w0 my.keystore | gh secret set KEYSTORE_BASE64
gh secret set KEYSTORE_PASSWORD      # password keystore
gh secret set KEY_ALIAS              # derivatif
gh secret set KEY_PASSWORD           # opsional, default = KEYSTORE_PASSWORD
```

Workflow otomatis memakai secret itu kalau ada. Simpan `my.keystore` di tempat aman; kalau hilang, update berikutnya harus uninstall dulu.

## Yang diperbaiki dari versi sebelumnya

**Bug**
- CVD Futures kosong di load pertama: `watch()` dipanggil dua kali paralel dan panggilan kedua tidak menunggu data. Sekarang spot dan futures menunggu promise inisialisasi yang sama.
- Binance aggTrades hanya diambil 1000 trade per 8 detik, jadi di pasar ramai CVD makin tertinggal. Sekarang paging sampai 5 halaman per poll, dan kalau ketinggalan >3 menit (mis. app di background) lompat ke trade terbaru.
- Tidak ada timeout: koneksi yang menggantung tidak pernah dilepas. Sekarang timeout 9 detik per request.
- Pesan error dimasukkan ke `innerHTML` tanpa escape (pesan `JSON.parse` bisa memuat potongan respons server). Sekarang semua di-escape.
- Interval refresh dievaluasi sekali saat start (`T=='snap'`), jadi tidak pernah mengikuti tab. Sekarang per tab (Ringkasan/CVD 10 dtk, Likuidasi 4 dtk, Order Block 30 dtk, Heatmap 60 dtk).
- Refresh otomatis menutup dropdown timeframe yang sedang dibuka dan melompatkan scroll. Sekarang dilewati saat dropdown aktif dan scroll dipertahankan.
- Grafik Order Block salah posisi kalau candle < 110. Grafik tidak digambar ulang saat layar diputar.
- Exchange yang membalas HTTP 200 dengan kode error di body (OKX, Bybit, Bitget, dll) sebelumnya muncul sebagai error `undefined`. Sekarang pesan aslinya tampil (mis. "Instrument ID doesn't exist").
- Request tiap exchange sekarang paralel (sebelumnya berurutan) dan `fundingInfo` Binance di-cache 1 jam.

**Tambahan**
- Tab **Likuidasi** dengan data asli: WebSocket Binance (semua koin) dan Bybit (koin terpilih), total per jendela waktu, feed terbaru, dan top koin 1 jam.
- Pengaturan (simbol, tab, timeframe) tersimpan. CVD live disimpan dan dipulihkan saat app dibuka lagi (maks 24 jam).
- Tombol segarkan, banner offline, tombol "Coba lagi", label waktu di sumbu grafik CVD, label harga di heatmap, input simbol menerima `BTCUSDT`/`ethusdt`.
- Native: ikon launcher baru, tema/splash gelap (tanpa kilatan putih), `allowBackup=false`, build release (bukan debug), keystore tetap, versionCode otomatis, lint tidak menggagalkan build.

## Batasan yang perlu kamu tahu

- Perubahan ini dites dengan **data mock** di browser (semua tab, error path, WebSocket, simpan/pulihkan, rotate layar). Belum dites terhadap API exchange asli dan belum dibuild jadi APK, karena lingkungan tempat ini dikerjakan tidak bisa menjangkau exchange maupun Android SDK. Build pertama di GitHub Actions adalah uji sebenarnya; kalau gagal, kirim log-nya.
- Format pesan WebSocket likuidasi (Binance `!forceOrder@arr`, Bybit `allLiquidation.<SYMBOL>`) ditulis dari dokumentasi dan belum dicoba live. Status koneksi tampil di tab Likuidasi.
- Beberapa exchange memblokir wilayah tertentu (HTTP 403/451); itu muncul di daftar "Tidak tersedia" dan tidak merusak exchange lain.
- Heatmap tetap **estimasi** dari perubahan OI Binance, bukan data likuidasi asli. CVD live bersifat estimasi di pasar sangat ramai.
- Koin berawalan `1000` (mis. `1000PEPE`) hanya ada di sebagian exchange.
