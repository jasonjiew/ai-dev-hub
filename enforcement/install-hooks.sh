#!/usr/bin/env bash
# 把 enforcement/git-hooks/* 安装到指定 Git 仓库（写 .git/hooks，属于 R-01 “新增 Hook”，须仓库负责人同意后由人执行）。
# 用法：bash enforcement/install-hooks.sh <仓库目录>...
set -eu
here=$(cd "$(dirname "$0")" && pwd)
[ $# -ge 1 ] || { echo "用法: $0 <仓库目录>..." >&2; exit 2; }
for repo in "$@"; do
  hooks=$(git -C "$repo" rev-parse --git-path hooks)
  case "$hooks" in /*|?:*) ;; *) hooks="$repo/$hooks";; esac
  for h in "$here"/git-hooks/*; do
    name=$(basename "$h")
    if [ -e "$hooks/$name" ] && ! cmp -s "$h" "$hooks/$name"; then
      echo "跳过 $repo：已有不同的 $name，请人工合并" >&2; continue
    fi
    cp "$h" "$hooks/$name" && chmod +x "$hooks/$name" && echo "已安装 $repo -> $name"
  done
done
