#!/usr/bin/env bash
set -Eeuo pipefail

# Cancel only the MEYS Actions runs identified in the incident review.
# The workflow running this script is intentionally not included.
REPO="${GITHUB_REPOSITORY:-mmm13921/fleur-overclock}"
RUN_IDS=(
  52001547968
  47899782964
  52001543605
  52001534574
  52001530157
)

command -v gh >/dev/null 2>&1 || { echo "ERROR: gh CLI is required"; exit 1; }
: "${GH_TOKEN:?GH_TOKEN is required}"

echo "Repository: $REPO"
for run_id in "${RUN_IDS[@]}"; do
  echo "Requesting cancellation: $run_id"
  if gh api --method POST "repos/$REPO/actions/runs/$run_id/cancel" >/dev/null; then
    echo "Cancellation request accepted: $run_id"
  else
    echo "Cancellation request failed (possibly already completed): $run_id" >&2
  fi
done

echo
echo "Cancellation requests submitted. Verify each run status in GitHub Actions."
