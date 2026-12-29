#!/bin/bash
# Runs every citation check in order; read-only on the plan, the committed files and the repository. Python 3 only (no third-party modules).
cd "$(dirname "$0")"
for s in extract.py committed_quotes.py anchors.py index_check.py depends_check.py evidence_check.py step5_check.py files_check.py \
         repo_paths.py forms_count.py counts_committed.py tags_check.py requote_check.py running_counts.py; do
  echo "=== $s"; python3 "$s" 2>&1 | tail -n 25
done
python3 where_is.py
python3 undelivered.py
