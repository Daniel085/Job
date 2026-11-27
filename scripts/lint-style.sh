#!/usr/bin/env bash
# Greps application materials for phrasing that reads as machine-written or that the candidate
# has already rewritten once (docs/Writing-Style.md). Companion to lint-claims.sh, which checks facts.
#
# Usage: scripts/lint-style.sh [files...]
#   Defaults to every resume and cover letter under applications/.
#   Exit 1 if any pattern is found. Add a pattern each time a style correction lands.
#
# Patterns are extended regular expressions, matched case-insensitively (grep -Ei).

set -u
cd "$(dirname "$0")/.." || exit 2

PATTERNS=(
  # AI tells
  'the shape of'
  "it'?s not (just |only )?[a-z ]{1,40}, it'?s"
  'I should say plainly'
  'rather than guessing'
  'at the intersection of'
  "in today'?s "
  '(^|[^a-z])(passionate|thrilled|delighted) (about|to)'
  "(I'?m|I am) excited to"
  '(^|[^a-z])leverag(e|ed|ing)([^a-z]|$)'
  '(^|[^a-z])unlock(s|ed|ing)?([^a-z]|$)'
  '(^|[^a-z])delve'
  # Hanging-clause pattern the candidate rewrote
  'trying to get done that'
  'where they struggle to get there'
  # Notation: M for millions
  '\$[0-9.]+MM([^a-z]|$)'
)

FILES=()
if [ "$#" -gt 0 ]; then
  FILES=("$@")
else
  for f in applications/*/resume-*.html applications/*/cover-letter-*.md; do
    [ -e "$f" ] && FILES+=("$f")
  done
fi

if [ "${#FILES[@]}" -eq 0 ]; then
  echo "lint-style: no files to check"
  exit 0
fi

status=0
for pat in "${PATTERNS[@]}"; do
  hits=$(grep -nEi -- "$pat" "${FILES[@]}" 2>/dev/null || true)
  if [ -n "$hits" ]; then
    echo "STYLE: /$pat/"
    echo "$hits" | sed 's/^/  /'
    status=1
  fi
done

# Exclamation marks in letters
for f in "${FILES[@]}"; do
  case "$f" in
    *.md)
      hits=$(grep -n '!' "$f" | grep -v '<!--' || true)
      if [ -n "$hits" ]; then
        echo "STYLE: exclamation mark in $f"
        echo "$hits" | sed 's/^/  /'
        status=1
      fi
      ;;
  esac
done

if [ "$status" -eq 0 ]; then
  echo "lint-style: clean (${#FILES[@]} files, ${#PATTERNS[@]} patterns)"
fi
exit "$status"
