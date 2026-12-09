#!/usr/bin/env bash
# 编译整个网站（GitHub Actions 与本机共用）：
#   1. 浅克隆 Robotics_Tutorial 的最新版（或用 ROBOTICS_TUTORIAL_DIR 指定本地副本）；
#   2. 把各卷转成网站内容（原文不改）；
#   3. 编译到 dist/。全书编译时内存峰值约 7–8 GB（打包各页渲染结果那一步），
#      所以不在 Vercel 上编（免费版编译机 8 GB），而在 GitHub Actions（16 GB）上编。
set -euo pipefail
SRC="${ROBOTICS_TUTORIAL_DIR:-.source/Robotics_Tutorial}"
if [ ! -d "$SRC/volumes" ]; then
	git clone --depth 1 https://github.com/Michael-Jetson/Robotics_Tutorial.git "$SRC"
fi
echo "内容来源：$(git -C "$SRC" log -1 --format='%h %cd' --date=iso 2>/dev/null || echo "$SRC")"
python3 scripts/build_content.py "$SRC"
NODE_OPTIONS="--max-old-space-size=${HEAP_MB:-8192}" npx astro build
