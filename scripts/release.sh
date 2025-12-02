#!/usr/bin/env zsh
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 <tag>  (e.g. ./scripts/release.sh v1.0.0)"
  exit 1
fi

TAG=$1

echo "Creating git tag $TAG and pushing to origin..."
git tag -a "$TAG" -m "Release $TAG"
git push origin "$TAG"

echo "Tag pushed. GitHub Actions will run the release workflow to build and attach release artifacts."
