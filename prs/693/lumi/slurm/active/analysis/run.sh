#!/bin/bash -l
set -euo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export PYTHONPATH="$root:$root/python-deps${PYTHONPATH:+:$PYTHONPATH}"
export MPLCONFIGDIR="$root/cache/matplotlib" XDG_CACHE_HOME="$root/cache"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$MPLCONFIGDIR"
mode=${1:-summary}; if [ $# -gt 0 ]; then shift; fi
case "$mode" in
 timing) script=read_timing.py;;
 check) script=validate.py;;
 summary) script=summarize.py;;
 plots) script=plot_footprints.py;;
 tables) script=generate_tables.py;;
 refit) script=reanalyze.py;;
 *) echo 'Use summary, plots, tables, timing, check or refit' >&2; exit 2;;
esac
exec ~/.venv-h6/bin/python "$root/$script" "$@"
