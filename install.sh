#!/bin/sh
# نصب‌کنندهٔ اسکیل mano-idea-discovery در OpenCode / Claude Code یا مسیر دلخواه
# استفاده:
#   curl -fsSL https://raw.githubusercontent.com/mahyarnoorozi/mano-idea-discovery/main/install.sh | sh
#   ... | sh -s -- --opencode
#   ... | sh -s -- --claude
#   ... | sh -s -- --dir ~/my-skills
set -eu

REPO_GIT="https://github.com/mahyarnoorozi/mano-idea-discovery.git"
REPO_TARBALL="https://github.com/mahyarnoorozi/mano-idea-discovery/archive/refs/heads/main.tar.gz"
SKILL_NAME="mano-idea-discovery"

custom=""
want_oc=0
want_cl=0

while [ $# -gt 0 ]; do
  case "$1" in
    --opencode) want_oc=1 ;;
    --claude) want_cl=1 ;;
    --all) want_oc=1; want_cl=1 ;;
    --dir)
      shift
      if [ $# -eq 0 ]; then
        echo "خطا: بعد از --dir باید مسیر مقصد بنویسی." >&2
        exit 1
      fi
      custom="$1"
      case "$custom" in
        "~") custom="$HOME" ;;
        "~/"*) custom="$HOME/${custom#\~/}" ;;
      esac
      ;;
    -h|--help)
      echo "استفاده: install.sh [--opencode] [--claude] [--all] [--dir <مسیر>]"
      exit 0
      ;;
    *)
      echo "گزینهٔ ناشناس: $1" >&2
      echo "استفاده: install.sh [--opencode] [--claude] [--all] [--dir <مسیر>]" >&2
      exit 1
      ;;
  esac
  shift
done

# اگر گزینه‌ای ندادی، ابزارهای موجود را خودکار تشخیص بده
if [ -z "$custom" ] && [ "$want_oc" -eq 0 ] && [ "$want_cl" -eq 0 ]; then
  if [ -d "$HOME/.config/opencode" ]; then want_oc=1; fi
  if [ -d "$HOME/.claude" ]; then want_cl=1; fi
  # اگر هیچ‌کدام پیدا نشد، پیش‌فرض OpenCode
  if [ "$want_oc" -eq 0 ] && [ "$want_cl" -eq 0 ]; then want_oc=1; fi
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

if command -v git >/dev/null 2>&1; then
  git clone --depth 1 -q "$REPO_GIT" "$tmp/repo"
else
  mkdir -p "$tmp/repo"
  curl -fsSL "$REPO_TARBALL" | tar -xz -C "$tmp"
  # نام پوشهٔ استخراج‌شده: mano-idea-discovery-main
  src=""
  for d in "$tmp"/mano-idea-discovery-*; do
    if [ -d "$d" ]; then src="$d"; break; fi
  done
  if [ -z "$src" ]; then
    echo "خطا: دریافت فایل‌ها از گیت‌هاب ناموفق بود. اینترنت یا دسترسی گیت‌هاب را چک کن." >&2
    exit 1
  fi
  rm -rf "$tmp/repo"
  mv "$src" "$tmp/repo"
fi

install_to() {
  dest_root="$1"
  dest="$dest_root/$SKILL_NAME"
  mkdir -p "$dest_root"
  rm -rf "$dest"
  mkdir -p "$dest"
  cp "$tmp/repo/SKILL.md" "$tmp/repo/README.md" "$tmp/repo/LICENSE" "$dest/"
  cp -R "$tmp/repo/references" "$dest/"
  echo "✅ نصب شد: $dest"
}

if [ -n "$custom" ]; then
  install_to "$custom"
else
  if [ "$want_oc" -eq 1 ]; then
    install_to "$HOME/.config/opencode/skills"
  fi
  if [ "$want_cl" -eq 1 ]; then
    install_to "$HOME/.claude/skills"
  fi
fi

echo ""
echo "حالا ابزارت را ری‌استارت کن؛ اسکیل با نام mano-idea-discovery در فهرست اسکیل‌ها ظاهر می‌شود."
echo "برای AIهای چت وب (ChatGPT/Claude/Gemini): فایل SKILL.md را از ریپو کپی/بچسبان یا لینک Raw را بده:"
echo "https://raw.githubusercontent.com/mahyarnoorozi/mano-idea-discovery/main/SKILL.md"
