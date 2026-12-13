#!/data/data/com.termux/files/usr/bin/bash
# Pakai:  bash scripts/termux-push.sh "pesan commit"
# Commit semua perubahan, push, lalu pantau build GitHub Actions sampai selesai.
set -e
MSG="${1:-update}"
git add -A
git commit -m "$MSG" || echo "(tidak ada perubahan untuk di-commit)"
git push
sleep 5
RUN=$(gh run list --limit 1 --json databaseId -q '.[0].databaseId')
echo "Memantau build #$RUN ..."
gh run watch "$RUN" --exit-status
echo "Build selesai. Ambil APK dengan:  bash scripts/termux-get-apk.sh"
