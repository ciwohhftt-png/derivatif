#!/data/data/com.termux/files/usr/bin/bash
# Setup sekali saja di Termux: git + GitHub CLI + akses storage.
set -e
pkg update -y
pkg install -y git gh nodejs
termux-setup-storage || true
echo
echo "Selanjutnya:"
echo "  git config --global user.name  \"NAMA_KAMU\""
echo "  git config --global user.email \"EMAIL_KAMU\""
echo "  gh auth login        # pilih GitHub.com -> HTTPS -> Login with a web browser / paste token"
