#!/usr/bin/env bash
# Commit the given paths and push, retrying on races. Fails loudly (exit 1) if the push never lands.
# usage: bash scripts/git_save.sh "message" path1 path2 ...
set -u
msg="$1"; shift
git config user.name "github-actions"; git config user.email "github-actions@users.noreply.github.com"
git add -- "$@" 2>/dev/null || true
if git diff --cached --quiet; then echo "nothing to commit"; exit 0; fi
git commit -q -m "$msg"
for i in 1 2 3 4 5; do
  if git pull --rebase -q && git push -q; then echo "saved: $msg"; exit 0; fi
  git rebase --abort 2>/dev/null || true
  echo "push attempt $i failed, retrying"; sleep $((i * 5))
done
echo "::error::could not push '$msg' — files are in the run's artifact"; exit 1
