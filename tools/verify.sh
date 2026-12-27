#!/bin/sh
# The one command after any content or code change: regenerate, check, build.
#   sh tools/verify.sh           regenerate knowledge/index.json and docs tables, then check and build
#   sh tools/verify.sh --ci      check only; fail if generated files are out of date
#   sh tools/verify.sh --e2e     also run the browser tests (needs Chrome)
set -e
cd "$(dirname "$0")/.."
write=--write; e2e=
for a in "$@"; do
  case "$a" in --ci) write= ;; --e2e) e2e=1 ;; *) echo "unknown option $a"; exit 2 ;; esac
done
python3 tools/build_knowledge.py $write
python3 tools/check_products.py $write
python3 tools/check_docs.py
python3 tools/tests/test_level.py
python3 tools/tests/test_learning.py
cd website/app
[ -d node_modules ] || npm ci
(cd ../.. && python3 tools/check_concept_code.py && python3 tools/check_exercises.py)
npm test
npm run typecheck
npm run build
npm run check:ids
npm run check:links
if [ -n "$e2e" ]; then npm run test:e2e -- --trace off; fi
