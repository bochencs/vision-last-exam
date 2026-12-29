#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "ages": {
    "S01": 12,
    "S02": 11,
    "S03": 7,
    "S04": 5,
    "S05": 6,
    "S06": 10,
    "S07": 11,
    "S08": 7,
    "S09": 8,
    "S10": 12,
    "S11": 5,
    "S12": 8,
    "S13": 7,
    "S14": 5,
    "S15": 12,
    "S16": 6,
    "S17": 9,
    "S18": 10,
    "S19": 9,
    "S20": 9,
    "S21": 8,
    "S22": 10,
    "S23": 11,
    "S24": 6
  }
}
EOF
