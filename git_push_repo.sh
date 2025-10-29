#!/usr/bin/env bash
set -e
GITHUB_USER="sambanarohith-rgb"
REPO="Grover-Project-Complete"
BRANCH="main"
if [ ! -d .git ]; then
  git init
  git checkout -b ${BRANCH} || git checkout --orphan ${BRANCH}
fi
git add .
git commit -m "Initial commit: Grover project complete" || true
if command -v gh >/dev/null 2>&1; then
  gh repo create ${GITHUB_USER}/${REPO} --public --source=. --remote=origin --push --confirm || true
else
  git remote add origin https://github.com/${GITHUB_USER}/${REPO}.git || true
  git push -u origin ${BRANCH} || true
fi
echo "Done."
