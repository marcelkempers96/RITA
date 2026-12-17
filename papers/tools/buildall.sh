#!/bin/bash
# Build every paper (or those named) in parallel and print the layout checks.
# Usage: bash papers/tools/buildall.sh [paper-dir ...]
T=$(cd "$(dirname "$0")" && pwd); cd "$T/.."
for d in ${@:-*/}; do d=${d%/}; [ -f $d/main.tex ] || continue
 (cd $d; latexmk -lualatex -interaction=nonstopmode -silent main.tex >/dev/null 2>&1
  e=$(grep -c '^! ' main.log); o=$(grep -c 'Overfull \\vbox' main.log); pg=$(pdfinfo main.pdf|awk '/Pages/{print $2}')
  hi=$(bash $T/bottom.sh main.pdf | grep -vc LOW)
  echo "== ${d:0:24} errors=$e overfull=$o pages=$pg footer=$hi spills: $(python3 $T/spills.py main.pdf 0.25)") & done; wait
