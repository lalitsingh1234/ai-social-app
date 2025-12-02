#!/usr/bin/env zsh
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 <tag>  (e.g. ./scripts/release.sh v1.0.0)"
  exit 1
fi

TAG=$1

# Verify we're in a git repository
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "Not a git repository. Run this from the repository root."
  exit 1
fi

# Ensure working tree is clean
if [ -n "$(git status --porcelain)" ]; then
  echo "Working tree has uncommitted changes. Commit or stash them before releasing."
  git status --porcelain
  exit 1
fi

BRANCH=$(git rev-parse --abbrev-ref HEAD)
echo "On branch: $BRANCH"

echo "Pushing current branch to origin/$BRANCH..."
git push origin "$BRANCH"

# Check tag doesn't already exist
if git rev-parse -q --verify "refs/tags/$TAG" >/dev/null; then
  echo "Tag $TAG already exists. Aborting."
  exit 1
fi

echo "Creating annotated git tag $TAG..."
git tag -a "$TAG" -m "Release $TAG"

echo "Pushing tag $TAG to origin..."
git push origin "$TAG"

echo "Tag pushed. GitHub Actions (release workflow) should run and create release artifacts."
echo "If you want to create a GitHub Release immediately with a body, consider using 'gh release create' or the GitHub API."
