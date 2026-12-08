#!/bin/sh
# Render every case's prompt for one round of model runs.
#   run_round.sh <round dir> <rooms dir> [workflow dir] [case ids...]
set -e
out=$1; rooms=$2; shift 2
here=$(cd "$(dirname "$0")" && pwd)
wf=${1:-"$here/../document-review-coverage-pack/document-coverage-audit"}; [ $# -gt 0 ] && shift
mkdir -p "$out"
ids="$*"
[ -z "$ids" ] && ids=$(cd "$here/cases" && ls *.json | sed 's/\.json$//')
for id in $ids; do
  python3 "$here/mike_eval.py" render "$here/cases/$id.json" --room "$rooms" --workflow "$wf" -o "$out/$id.prompt.md"
done
ls "$out"/*.prompt.md | wc -l
