#!/usr/bin/env bash
# 打包脚本：生成不包含依赖与敏感文件的源码压缩包
# 使用方法：在项目根运行 ./pack.sh
set -euo pipefail
PKGNAME="poetry_agent-src-$(date +%Y%m%d%H%M%S).zip"
# 要包含的路径（相对项目根）
INCLUDE=(
  app.py
  templates
  static
  tests
  README.md
  requirements.txt
)
# 临时目录
TMPDIR=$(mktemp -d)
for p in "${INCLUDE[@]}"; do
  if [ -e "$p" ]; then
    mkdir -p "$TMPDIR/$(dirname $p)"
    cp -r "$p" "$TMPDIR/$p"
  fi
done
# 保证不包含 .env, .venv, node_modules, __pycache__
(cd "$TMPDIR" && zip -r "$OLDPWD/$PKGNAME" . )
rm -rf "$TMPDIR"
echo "Created $PKGNAME"
