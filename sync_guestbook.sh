#!/usr/bin/env bash
# 拉取 ntfy 上的新留言 → 写入 guestbook.json → 提交并推送
set -u
cd /d/Projects/test-atlas || exit 1

python sync_guestbook.py
rc=$?
if [ "$rc" -ne 0 ]; then
  [ "$rc" -eq 3 ] && echo "nothing new"
  exit 0
fi

if git status --porcelain guestbook.json | grep -q .; then
  git add guestbook.json
  git -c user.name=atlas-bot -c user.email=atlas-bot@users.noreply.github.com \
      commit -q -m "chore(guestbook): 归档新留言"
  git push -q origin main && echo "pushed"
else
  echo "no file change"
fi
