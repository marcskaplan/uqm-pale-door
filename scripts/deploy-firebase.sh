#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="${1:-}"
if [ -z "$PROJECT_ID" ]; then
  echo "Usage: ./scripts/deploy-firebase.sh <your-firebase-project-id>"
  echo "Example: ./scripts/deploy-firebase.sh uqm-pale-door"
  exit 1
fi

if ! command -v firebase >/dev/null 2>&1; then
  echo "Installing firebase-tools..."
  npm install -g firebase-tools
fi

firebase deploy --only hosting --project "$PROJECT_ID"
