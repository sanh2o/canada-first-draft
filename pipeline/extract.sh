#!/usr/bin/env bash
# Pull the needed rows out of the big StatCan zips, one table at a time, at low priority.
set -euo pipefail; export LC_ALL=C; D=~/canadadata/derived/23_stat_vintage; mkdir -p "$D"; cd ~/canadadata/raw/statcan_realtime
ex(){ nice -n 19 taskset -c 0-7 unzip -p "$1-eng.zip" "$1.csv" | nice -n 19 taskset -c 0-7 grep -E "$2" | gzip -1 > "$D/$3.csv.tmp"; mv "$D/$3.csv.tmp" "$D/$3.csv.gz"; echo "$3 $(zcat "$D/$3.csv.gz" | wc -l)"; }
ex 36100491 '^"[0-9-]+","Canada","[^"]*","Seasonally adjusted at annual rates","[^"]*","[^"]*\[(T00[1-7]|T010|T016|T018|[0-9]{2}(-[0-9]{2})?)\]"' gdp
ex 14100331 '^"[0-9-]+","[^"]*","[^"]*","Employment for all employees","[^"]*\[(00-91N|[0-9]{2}(-[0-9]{2})?N?)\]"' jobs
