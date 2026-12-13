#!/data/data/com.termux/files/usr/bin/bash
# Unduh APK dari build GitHub Actions terakhir yang sukses lalu buka installer Android.
set -e
OUT="${HOME}/storage/downloads/derivatif"
RUN=$(gh run list --workflow build-apk.yml --status success --limit 1 --json databaseId -q '.[0].databaseId')
[ -n "$RUN" ] || { echo "Belum ada build sukses."; exit 1; }
rm -rf "$OUT"; mkdir -p "$OUT"
gh run download "$RUN" -n derivatif-apk -D "$OUT"
APK=$(ls -t "$OUT"/*.apk | head -1)
echo "APK: $APK"
termux-open "$APK" || echo "Buka manual lewat app File Manager: Download/derivatif/"
