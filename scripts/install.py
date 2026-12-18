#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""青果狂摘 · 跨平台安装脚本（纯标准库，Windows/macOS/Linux 通用）

用法：
  python scripts/install.py --target all                 # 安装到全部 4 个平台的用户目录
  python scripts/install.py --target claude,codex        # 仅指定平台
  python scripts/install.py --target all --workspace .   # 安装到项目工作区
  python scripts/install.py --target all --mode symlink  # 软链接（开发者模式）

平台路径：
  agy    : ~/.gemini/config/skills/qingguo-kuangzhai      | <ws>/.agents/skills/qingguo-kuangzhai
  claude : ~/.claude/skills/qingguo-kuangzhai             | <ws>/.claude/skills/qingguo-kuangzhai
  codex  : ~/.codex/skills/qingguo-kuangzhai              | <ws>/.agents/skills/qingguo-kuangzhai
  dsh    : ~/.agents/skills/qingguo-kuangzhai             | <ws>/.agents/skills/qingguo-kuangzhai
"""
import argparse, os, shutil, sys

SKILL_NAME = "qingguo-kuangzhai"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "skills", SKILL_NAME)
HOME = os.path.expanduser("~")

PLATFORMS = {
    "agy":    ("~/.gemini/config/skills", ".agents/skills"),
    "claude": ("~/.claude/skills",        ".claude/skills"),
    "codex":  ("~/.codex/skills",         ".agents/skills"),
    "dsh":    ("~/.agents/skills",        ".agents/skills"),
}


def expand(p):
    return os.path.expanduser(p)


def install_one(dest, mode):
    if os.path.lexists(dest):
        if os.path.isdir(dest) and not os.path.islink(dest):
            shutil.rmtree(dest)
        else:
            os.remove(dest)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if mode == "symlink":
        os.symlink(SRC, dest, target_is_directory=True)
    else:
        shutil.copytree(SRC, dest)
    return dest


def main():
    ap = argparse.ArgumentParser(description="安装青果狂摘 Skill")
    ap.add_argument("--target", default="all", help="all 或逗号分隔: agy,claude,codex,dsh")
    ap.add_argument("--mode", default="copy", choices=["copy", "symlink"])
    ap.add_argument("--workspace", default="", help="安装到指定工作区（项目级）而不是用户全局目录")
    a = ap.parse_args()

    if not os.path.isdir(SRC):
        print("找不到 Skill 源目录:", SRC); sys.exit(1)
    targets = list(PLATFORMS) if a.target.strip().lower() == "all" else [t.strip().lower() for t in a.target.split(",") if t.strip()]
    bad = [t for t in targets if t not in PLATFORMS]
    if bad:
        print("未知平台:", bad, "可选:", list(PLATFORMS)); sys.exit(1)

    done = []
    for t in targets:
        glob, ws = PLATFORMS[t]
        base = os.path.join(os.path.abspath(a.workspace), ws) if a.workspace else expand(glob)
        dest = os.path.join(base, SKILL_NAME)
        try:
            install_one(dest, a.mode)
            done.append((t, dest))
            print(f"[ok] {t:<6} -> {dest}")
        except Exception as e:
            print(f"[fail] {t}: {e}")
    print(f"\n完成 {len(done)}/{len(targets)} 个平台。重开对话后说“青果狂摘一下这个猜想”即可使用。")
    if a.mode == "symlink" and os.name == "nt":
        print("提示：Windows 创建软链接可能需要开发者权限；失败时请改用 --mode copy。")


if __name__ == "__main__":
    main()
