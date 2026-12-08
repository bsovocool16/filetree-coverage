#!/bin/sh
# Score every model output in a round: score_round.sh <round dir> <rooms dir>
here=$(cd "$(dirname "$0")" && pwd)
for f in "$1"/*.md; do
  case $f in *.prompt.md) continue;; esac
  b=$(basename "$f" .md); id=${b%.*}
  python3 "$here/mike_eval.py" score "$here/cases/$id.json" "$f" --room "$2" | python3 -c "import json,sys; r=json.load(sys.stdin); r['run']='$b'; print(json.dumps(r, default=list))" > "$1/$b.score.json"
done
python3 "$here/mike_eval.py" table "$1"
