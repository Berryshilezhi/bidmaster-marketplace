#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把插件里的技能（plugins/bidmaster/skills/）同步到仓库根目录的 skills/。

插件本体是唯一来源；根目录 skills/ 是给通用工具（npx skills add、手动拷贝、qwen/gemini skills install 等）用的镜像。
用法：
    python tools/sync_skills.py           # 同步
    python tools/sync_skills.py --check   # 只检查是否一致（不一致退出码 1）
"""

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "Thumbs.db", "desktop.ini")


def collect(root: Path):
    return {p.relative_to(root).as_posix(): p for p in sorted(root.rglob("*")) if p.is_file()}


def main() -> int:
    ap = argparse.ArgumentParser(description="同步插件技能到仓库根目录 skills/")
    ap.add_argument("--check", action="store_true", help="只检查是否一致，不改动")
    args = ap.parse_args()

    repo = Path(__file__).resolve().parent.parent
    src = repo / "plugins" / "bidmaster" / "skills"
    dst = repo / "skills"
    if not src.is_dir():
        print(f"✗ 找不到源目录：{src}")
        return 1

    src_files = collect(src)
    dst_files = collect(dst) if dst.is_dir() else {}
    only_src = sorted(set(src_files) - set(dst_files))
    only_dst = sorted(set(dst_files) - set(src_files))
    diff = sorted(k for k in set(src_files) & set(dst_files) if not filecmp.cmp(src_files[k], dst_files[k], shallow=False))

    if args.check:
        if only_src or only_dst or diff:
            print("✗ skills/ 与插件技能不一致：")
            for k in only_src:
                print("  缺少:", k)
            for k in only_dst:
                print("  多余:", k)
            for k in diff:
                print("  内容不同:", k)
            return 1
        print(f"✓ skills/ 与插件技能一致（{len(src_files)} 个文件）")
        return 0

    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=IGNORE)
    print(f"✓ 已同步 {len(src_files)} 个文件 → {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
