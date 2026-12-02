set -eu
export_stamp="$1"
P=/home/efeins/.codex/worktrees/marmorstein-day-two-processor/master
X=/tmp/day2-malkhuyot-continuation/merged-export-runtime
profiles=(documentary_hebrew documentary_parallel expanded_minchah expanded_shuvah)
"$P/.venv/bin/python" compile_minchah_review.py "${profiles[@]}" > "$export_stamp.compile.log" 2>&1
mkdir -p "$export_stamp"
for p in "${profiles[@]}"; do
 mkdir -p "$export_stamp/$p" "$export_stamp/cache-$p"
 cp "compile/$p/"{print.xml,electronic.xml,manifest.json} "$export_stamp/$p/"
done
PYTHONPATH="$X" "$P/.venv/bin/python" render_review.py "$export_stamp" html "${profiles[@]}" > "$export_stamp/html.log" 2>&1 &
jobs=("$!")
for p in "${profiles[@]}"; do
  cache="$PWD/$export_stamp/cache-$p"
  TEXMFCACHE="$cache" TEXMFVAR="$cache" PYTHONPATH="$X" "$P/.venv/bin/python" render_review.py "$export_stamp" pdf "$p" > "$export_stamp/$p/render.log" 2>&1 &
  jobs+=("$!")
done
status=0
for j in "${jobs[@]}"; do wait "$j" || status=$?; done
exit "$status"
