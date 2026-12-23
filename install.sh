#!/bin/sh
# نصب اسکیل mano-idea-discovery در OpenCode / Claude Code یا مسیر دلخواه
# نصب از پوشه استخراج شده: sh install.sh --local
#   sh install.sh --local --opencode
#   sh install.sh --local --claude
#   sh install.sh --local --dir ~/my-skills
set -eu

REPO_GIT="https://github.com/mahyarnoorozi/mano-idea-discovery.git"
REPO_TARBALL="https://github.com/mahyarnoorozi/mano-idea-discovery/archive/refs/heads/main.tar.gz"
SKILL_NAME="mano-idea-discovery"

custom=""
local_install=0
want_oc=0
want_cl=0
usage='استفاده: sh install.sh [--local] [--opencode | --claude | --all | --dir <مسیر>]'

fail() {
  echo "خطا: $1" >&2
  exit 1
}

while [ $# -gt 0 ]; do
  case "$1" in
    --local) local_install=1 ;;
    --opencode) want_oc=1 ;;
    --claude) want_cl=1 ;;
    --all) want_oc=1; want_cl=1 ;;
    --dir)
      shift
      [ -z "$custom" ] || fail 'مسیر نصب را فقط یک بار وارد کن.'
      case "${1:-}" in ''|-*) fail 'بعد از --dir یک مسیر معتبر بنویس.' ;; esac
      custom="$1"
      case "$custom" in
        "~") custom="$HOME" ;;
        "~/"*) custom="$HOME/${custom#\~/}" ;;
      esac
      ;;
    -h|--help)
      echo "$usage"
      exit 0
      ;;
    *)
      echo "گزینه ناشناس: $1" >&2
      echo "$usage" >&2
      exit 1
      ;;
  esac
  shift
done

if [ -n "$custom" ] && [ $((want_oc + want_cl)) -gt 0 ]; then
  fail 'مسیر دلخواه را با انتخاب برنامه ترکیب نکن.'
fi

# اگر گزینه‌ای ندادی، ابزارهای موجود را خودکار تشخیص بده
if [ -z "$custom" ] && [ "$want_oc" -eq 0 ] && [ "$want_cl" -eq 0 ]; then
  if [ -d "$HOME/.config/opencode" ]; then want_oc=1; fi
  if [ -d "$HOME/.claude" ]; then want_cl=1; fi
  # اگر هیچ‌کدام پیدا نشد، پیش‌فرض OpenCode
  if [ "$want_oc" -eq 0 ] && [ "$want_cl" -eq 0 ]; then want_oc=1; fi
fi

# Running the script in a downloaded package should install that exact copy.
if [ -f "$0" ] && [ -f "$(dirname "$0")/SKILL.md" ]; then
  local_install=1
fi
if [ "$local_install" -eq 1 ]; then
  [ -f "$0" ] || fail 'برای نصب محلی، فایل install.sh را از پوشه اسکیل اجرا کن.'
  src=$(CDPATH='' cd -P "$(dirname "$0")" && pwd)
else
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  if command -v git >/dev/null 2>&1 && git clone --depth 1 --branch main -q "$REPO_GIT" "$tmp/repo"; then
    src="$tmp/repo"
  else
    curl -fsSL "$REPO_TARBALL" -o "$tmp/source.tar.gz" || fail 'دریافت اسکیل از گیت‌هاب انجام نشد.'
    tar -xzf "$tmp/source.tar.gz" -C "$tmp"
    src="$tmp/$SKILL_NAME-main"
  fi
fi

# Only replace the published files; leave local notes and other additions intact.
files='SKILL.md README.md LICENSE references/iranian-sources.md references/templates.md references/tools-and-skills.md scripts/read_public.py'
for folder in "$src/references" "$src/scripts"; do
  [ ! -L "$folder" ] || fail "پوشه بسته پیوند نمادین است: $folder"
done
for file in $files; do
  [ -s "$src/$file" ] && [ -f "$src/$file" ] && [ ! -L "$src/$file" ] || fail "فایل بسته موجود یا معتبر نیست: $file"
done
grep -qx "name: $SKILL_NAME" "$src/SKILL.md" || fail 'نام اسکیل در بسته معتبر نیست.'

install_to() {
  dest_root="$1"
  dest="$dest_root/$SKILL_NAME"
  for path in "$dest_root" "$dest" "$dest/references" "$dest/scripts"; do
    [ ! -L "$path" ] || fail "مسیر نصب پیوند نمادین است: $path"
    [ ! -e "$path" ] || [ -d "$path" ] || fail "مسیر نصب پوشه نیست: $path"
  done
  for file in $files; do
    path="$dest/$file"
    [ ! -L "$path" ] || fail "فایل مقصد پیوند نمادین است: $path"
    [ ! -e "$path" ] || [ -f "$path" ] || fail "نوع فایل مقصد نامعتبر است: $path"
  done
  mkdir -p "$dest/references" "$dest/scripts"
  for file in $files; do
    if ! cmp -s "$src/$file" "$dest/$file"; then
      cp "$src/$file" "$dest/$file"
    fi
  done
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
echo "برای چت وب، فایل SKILL.md همین نسخه را به گفتگو ضمیمه کن."
