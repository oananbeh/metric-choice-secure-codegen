#!/bin/sh
# Regenerate every output from the extracted tables in a temporary copy and compare it with the saved files.
# Needs Python 3.10+ and matplotlib. Set PYTHON to choose an interpreter.
set -eu
cd "$(dirname "$0")"
python=${PYTHON:-python3}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -R data inputs map scripts design.md plan.sha256 "$work/"
mkdir "$work/records" "$work/results" "$work/figures"
# These files are coded or transcribed by hand. No script writes them.
manual='records/sweep.csv records/extraction.csv records/classification_check.csv results/references.csv'
for f in $manual; do cp "$f" "$work/$f"; done
saved=$(pwd)
cd "$work"
for job in measurement decision bounds other transfer model_holdout sensitivity substitution reference_points \
  evidence_map screening check paper_values; do
  echo "== $job"
  "$python" "scripts/$job.py"
done
diff -r records "$saved/records"
diff -r results "$saved/results"
test -s figures/bounds.pdf && test -s figures/weight.pdf
echo 'All saved tables reproduced.'
