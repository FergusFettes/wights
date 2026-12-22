#!/usr/bin/env bash
# Fetch each source in data/sources.tsv (name, extension, address) into its own folder under data/raw.
cd "$(dirname "$0")/../data" || exit 1
while IFS=$'\t' read -r name ext url _; do
  [[ -z "$name" || "$name" == \#* ]] && continue
  f="raw/$name/$name.$ext"
  [[ -s "$f" ]] && continue
  mkdir -p "raw/$name"
  code=$(curl -sL -m 90 -A "Mozilla/5.0" -o "$f" -w '%{http_code} %{content_type}' "$url")
  echo "$name $code $(file -b "$f" | cut -c1-40)"
  if [[ "$ext" == pdf ]] && file -b "$f" | grep -q PDF; then pdftotext -layout "$f" "raw/$name/$name.txt"; fi
done < sources.tsv
