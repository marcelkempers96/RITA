#!/bin/sh
# prints pages whose lowest body text (excluding footer at ~799) sits below the normal text bottom
pdf=$1; n=$(pdfinfo $pdf | awk '/Pages/{print $2}')
for p in $(seq 3 $n); do y=$(pdftotext -f $p -l $p -bbox $pdf - | grep -o 'yMax="[0-9.]*"' | cut -d'"' -f2 | awk '$1<795' | sort -n | tail -1); echo "$p ${y:-0}"; done | awk '$2>766{print "LOW page "$1": "$2}'
