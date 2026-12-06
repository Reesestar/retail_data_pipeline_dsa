#!/bin/bash
# Run the whole pipeline: extract + load, check counts, then build and test with dbt.
set -euo pipefail                 # stop at the first error

cd "$(dirname "$0")"              # run from the repo folder
source .capenv/bin/activate

python src/main.py
python src/verify_counts.py
python src/run_dbt.py build

echo "Pipeline complete"