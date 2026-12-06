#!/usr/bin/env bash
# Безперервний аудит актуальності: порівнює review_date з front matter із поточною датою
set -euo pipefail
today=$(date -u +%F)
overdue=0
while IFS= read -r f; do
  rd=$(awk '/^---$/{n++; next} n==1 && /^review_date:/{print $2}' "$f")
  st=$(awk '/^---$/{n++; next} n==1 && /^status:/{print $2}' "$f")
  if [ -z "$rd" ]; then
    echo "::error file=$f::немає review_date у front matter"; overdue=$((overdue+1)); continue
  fi
  if [ "$st" != "deprecated" ] && [[ "$rd" < "$today" ]]; then
    echo "::warning file=$f::перегляд прострочено ($rd)"; overdue=$((overdue+1))
  else
    printf '%-50s %-10s %s\n' "$f" "$st" "$rd"
  fi
done < <(find docs -name '*.md' | sort)
echo "Прострочених або без review_date: $overdue"
