#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""标书助手 BidMaster · 多平台安装器（只用 Python 标准库，Windows / macOS / Linux 通用）

同一套 7 个技能，可装进：
  workbuddy  WorkBuddy 插件（注册本地市场 + 缓存 + 启用记录，完整插件形态）
  dsh        DeepSeek Harness（~/.dsh/skills/）
  qwen       Qwen Code（~/.qwen/skills/）
  zcode      智谱 ZCode / GLM（~/.zcode/skills/）
  minimax    MiniMax Code（~/.agents/skills/，MiniMax Code 会扫描该目录）
  kimi       Kimi Code CLI（~/.kimi-code/skills/）
  trae       TRAE（~/.trae/skills/；国内版为 ~/.trae-cn/skills/，用 --target trae-cn）
  claude     Claude Code（~/.claude/skills/）
  codex      Codex CLI（~/.agents/skills/）
  cursor     Cursor（~/.cursor/skills/）
  gemini     Gemini CLI（~/.gemini/skills/）
  agents     通用 Agent Skills 共享目录（~/.agents/skills/，Qwen / MiniMax / Codex / Cursor / Gemini 都会读）

用法：
  python tools/install.py --list                       # 看支持哪些平台和安装位置
  python tools/install.py --target auto                # 自动检测本机已装的工具并安装（默认）
  python tools/install.py --target all                 # 全部平台都装一份（workbuddy + 各工具）
  python tools/install.py --target dsh,qwen,minimax    # 只装指定平台
  python tools/install.py --target workbuddy --config-dir ~/.workbuddy
  python tools/install.py --target qwen --scope project --project-dir D:/my-bid   # 装进项目 .agents/skills/
  python tools/install.py --target all --uninstall     # 卸载（只删本插件的 7 个技能）
  加 --dry-run 只预览不改动；加 --home <目录> 可改用户主目录（测试用）。

说明：火山方舟 ArkClaw / 豆包生态走网页上传，不读本机目录，用 tools/pack_platforms.py 出的单技能 ZIP。
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PLUGIN = "bidmaster"
MARKET = "workbuddy-plugins-local"
PLUGIN_KEY = f"{PLUGIN}@{MARKET}"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "Thumbs.db", "desktop.ini", "*.bak-*", "*.tmp")

# 各平台用户级 skills 目录（相对 home）
SKILL_DIRS = {
    "dsh": (".dsh", "skills"),
    "qwen": (".qwen", "skills"),
    "zcode": (".zcode", "skills"),
    "minimax": (".agents", "skills"),
    "kimi": (".kimi-code", "skills"),
    "trae": (".trae", "skills"),
    "trae-cn": (".trae-cn", "skills"),
    "agents": (".agents", "skills"),
    "claude": (".claude", "skills"),
    "codex": (".agents", "skills"),
    "cursor": (".cursor", "skills"),
    "gemini": (".gemini", "skills"),
}
DETECT_MARKERS = {
    "workbuddy": ".workbuddy",
    "dsh": ".dsh",
    "qwen": ".qwen",
    "zcode": ".zcode",
    "kimi": ".kimi-code",
    "trae": ".trae",
    "trae-cn": ".trae-cn",
    "claude": ".claude",
    "codex": ".codex",
    "cursor": ".cursor",
    "gemini": ".gemini",
    "minimax": ".agents",
}
ALL_TARGETS = ["workbuddy", "dsh", "qwen", "zcode", "minimax", "kimi", "trae", "trae-cn",
               "claude", "codex", "cursor", "gemini"]


def stamp() -> str:
    return time.strftime("%Y%m%d-%H%M%S")


def iso_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())


def log(msg=""):
    print(msg, flush=True)


def load_json(path: Path, default):
    if not path.is_file():
        return default, False
    try:
        obj = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(obj, dict):
            raise ValueError("配置必须是对象")
        return obj, True
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"配置无法读取，停止以保护原设置：{path}") from exc


def backup_file(path: Path):
    if path.is_file():
        bak = path.with_name(f"{path.name}.bak-{stamp()}")
        shutil.copy2(path, bak)
        return bak
    return None


def write_json_atomic(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".bidmaster-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def copy_tree(src: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest, ignore=IGNORE)


def workbuddy_running() -> bool:
    if os.name != "nt":
        try:
            out = subprocess.run(["pgrep", "-fi", "workbuddy"], capture_output=True, text=True, timeout=5)
            return out.returncode == 0 and bool(out.stdout.strip())
        except Exception:  # noqa: BLE001
            return False
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq WorkBuddy.exe", "/NH"], capture_output=True, timeout=10)
        text = (out.stdout or b"").decode("mbcs", errors="ignore")
        return "workbuddy.exe" in text.lower()
    except Exception:  # noqa: BLE001
        return False


def install_workbuddy(src: Path, version: str, description: str, config_dir: Path, dry: bool, force: bool) -> bool:
    market_dir = config_dir / "plugins" / "marketplaces" / MARKET
    dest = market_dir / PLUGIN
    market_json = market_dir / ".codebuddy-plugin" / "marketplace.json"
    cache_dest = config_dir / "plugins" / "cache" / MARKET / PLUGIN / version
    known_path = config_dir / "plugins" / "known_marketplaces.json"
    installed_path = config_dir / "plugins" / "installed_plugins.json"
    settings_path = config_dir / "settings.json"

    log(f"[workbuddy] 插件目录 → {dest}")
    if dry:
        return True

    if workbuddy_running() and not force and sys.stdin and sys.stdin.isatty():
        log("  ! 检测到 WorkBuddy 正在运行，建议先完全退出（托盘图标右键退出），否则退出时可能覆盖注册信息。")
        try:
            input("    已退出请按回车继续，Ctrl+C 取消…… ")
        except (EOFError, KeyboardInterrupt):
            log("\n已取消。")
            return False

    for path in (market_json, known_path, installed_path, settings_path):
        load_json(path, {})
    market_dir.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        bak = dest.with_name(f"{PLUGIN}.bak-{stamp()}")
        shutil.move(str(dest), str(bak))
        log(f"  已备份旧插件: {bak}")
    copy_tree(src, dest)
    log(f"  ✓ 插件已复制: {dest}")

    data, _ = load_json(market_json, {})
    if not isinstance(data, dict):
        data = {}
    data.setdefault("name", MARKET)
    data.setdefault("description", f"{MARKET} marketplace (auto-generated)")
    plugins = data.get("plugins")
    if not isinstance(plugins, list):
        plugins = []
        data["plugins"] = plugins
    entry = {"name": PLUGIN, "source": f"./{PLUGIN}", "description": description, "version": version}
    for i, item in enumerate(plugins):
        if isinstance(item, dict) and (item.get("name") == PLUGIN or item.get("source") == f"./{PLUGIN}"):
            plugins[i] = {**item, **entry}
            break
    else:
        plugins.append(entry)
    backup_file(market_json)
    write_json_atomic(market_json, data)
    log(f"  ✓ 本地市场清单已更新: {market_json}")

    copy_tree(src, cache_dest)
    log(f"  ✓ 插件缓存已写入: {cache_dest}")

    ts = iso_now()
    known, _ = load_json(known_path, {})
    if not isinstance(known, dict):
        known = {}
    backup_file(known_path)
    known[MARKET] = {
        "manifestName": MARKET,
        "type": "directory",
        "source": {"source": "directory", "path": str(market_dir)},
        "installLocation": str(market_dir),
        "description": "本机本地插件市场（workbuddy-plugins-local）",
        "lastUpdated": ts,
        "autoUpdate": False,
        "isBuiltIn": False,
    }
    write_json_atomic(known_path, known)

    installed, _ = load_json(installed_path, {})
    if not isinstance(installed, dict):
        installed = {}
    installed.setdefault("version", 2)
    pmap = installed.get("plugins")
    if not isinstance(pmap, dict):
        pmap = {}
        installed["plugins"] = pmap
    old = pmap.get(PLUGIN_KEY)
    installed_at = ts
    if isinstance(old, list) and old and isinstance(old[0], dict) and old[0].get("installedAt"):
        installed_at = old[0]["installedAt"]
    pmap[PLUGIN_KEY] = [{"scope": "user", "installPath": str(cache_dest), "version": version,
                         "installedAt": installed_at, "lastUpdated": ts}]
    backup_file(installed_path)
    write_json_atomic(installed_path, installed)

    settings, _ = load_json(settings_path, {})
    if not isinstance(settings, dict):
        settings = {}
    enabled = settings.get("enabledPlugins")
    if not isinstance(enabled, dict):
        enabled = {}
        settings["enabledPlugins"] = enabled
    enabled[PLUGIN_KEY] = True
    backup_file(settings_path)
    write_json_atomic(settings_path, settings)
    log(f"  ✓ 已写入注册与启用记录（{known_path.parent}）")
    return True


def uninstall_workbuddy(version: str, config_dir: Path, dry: bool) -> None:
    market_dir = config_dir / "plugins" / "marketplaces" / MARKET
    dest = market_dir / PLUGIN
    cache_root = config_dir / "plugins" / "cache" / MARKET / PLUGIN
    known_path = config_dir / "plugins" / "known_marketplaces.json"
    installed_path = config_dir / "plugins" / "installed_plugins.json"
    settings_path = config_dir / "settings.json"
    log(f"[workbuddy] 移除 {dest}")
    if dry:
        return
    if dest.exists():
        shutil.rmtree(dest)
    if cache_root.exists():
        shutil.rmtree(cache_root)
    installed, _ = load_json(installed_path, {})
    if isinstance(installed, dict) and isinstance(installed.get("plugins"), dict):
        backup_file(installed_path)
        installed["plugins"].pop(PLUGIN_KEY, None)
        write_json_atomic(installed_path, installed)
    settings, _ = load_json(settings_path, {})
    if isinstance(settings, dict) and isinstance(settings.get("enabledPlugins"), dict):
        backup_file(settings_path)
        settings["enabledPlugins"].pop(PLUGIN_KEY, None)
        write_json_atomic(settings_path, settings)
    log("  ✓ 已移除 WorkBuddy 插件与注册记录（本地市场条目保留，无影响）")


def skills_root(target: str, scope: str, home: Path, project_dir: Path) -> Path:
    if scope == "project":
        return project_dir / ".agents" / "skills"
    a, b = SKILL_DIRS[target]
    return home / a / b


def install_skills(target: str, skill_names, src_root: Path, scope: str, home: Path, project_dir: Path,
                   dry: bool, backup_root: Path) -> None:
    root = skills_root(target, scope, home, project_dir)
    log(f"[{target}] 技能目录 → {root}")
    if dry:
        return
    root.mkdir(parents=True, exist_ok=True)
    for name in skill_names:
        src = src_root / name
        dest = root / name
        if dest.exists():
            bak = backup_root / target / stamp() / name
            bak.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dest), str(bak))
        shutil.copytree(src, dest, ignore=IGNORE)
    log(f"  ✓ 已安装 {len(skill_names)} 个技能: {', '.join(skill_names)}")


def uninstall_skills(target: str, skill_names, scope: str, home: Path, project_dir: Path, dry: bool) -> None:
    root = skills_root(target, scope, home, project_dir)
    log(f"[{target}] 从 {root} 移除本插件技能")
    if dry:
        return
    for name in skill_names:
        dest = root / name
        if dest.exists():
            shutil.rmtree(dest)


def detect_targets(home: Path, config_dir: Path):
    found = []
    for t, marker in DETECT_MARKERS.items():
        base = config_dir if t == "workbuddy" else home / marker
        if base.exists():
            found.append(t)
    if "minimax" in found and "codex" in found:
        # 两者都映射到 ~/.agents/skills，去重
        found.remove("codex")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description="把标书助手 BidMaster 安装到 WorkBuddy / dsh / Qwen / ZCode / MiniMax / Kimi / TRAE 等 AI 工具")
    ap.add_argument("--target", default="auto",
                    help="平台：auto（默认）/ all / workbuddy / dsh / qwen / zcode / minimax / kimi / trae / trae-cn / claude / codex / cursor / gemini / agents，可用逗号分隔多个")
    ap.add_argument("--scope", choices=["user", "project"], default="user", help="技能安装范围：user（全局，默认）或 project（项目 .agents/skills）")
    ap.add_argument("--project-dir", default=".", help="--scope project 时的项目目录（默认当前目录）")
    ap.add_argument("--config-dir", default=None, help="WorkBuddy 配置目录（默认 ~/.workbuddy 或 WORKBUDDY_CONFIG_DIR）")
    ap.add_argument("--home", default=None, help="用户主目录（默认当前用户主目录，测试用）")
    ap.add_argument("--uninstall", action="store_true", help="卸载本插件（只删这 7 个技能）")
    ap.add_argument("--dry-run", action="store_true", help="只预览，不做改动")
    ap.add_argument("--force", action="store_true", help="WorkBuddy 正在运行时也不询问")
    ap.add_argument("--list", action="store_true", help="列出支持的平台与安装位置后退出")
    args = ap.parse_args()

    home = Path(args.home or os.environ.get("HOME") or os.environ.get("USERPROFILE") or Path.home()).expanduser().resolve()
    config_dir = Path(args.config_dir or os.environ.get("WORKBUDDY_CONFIG_DIR") or (home / ".workbuddy")).expanduser().resolve()
    project_dir = Path(args.project_dir).expanduser().resolve()

    if args.list:
        log("支持的平台：")
        log(f"  workbuddy  WorkBuddy 插件      → {config_dir / 'plugins' / 'marketplaces' / MARKET / PLUGIN}")
        for t, (a, b) in SKILL_DIRS.items():
            if t == "codex":
                continue
            log(f"  {t:<10} Agent Skills        → {home / a / b}")
        log("  all / auto / 逗号分隔的多个平台名")
        return 0

    here = Path(__file__).resolve().parent
    plugin_dir = here.parent / "plugins" / PLUGIN
    skills_src = plugin_dir / "skills"
    if not skills_src.is_dir():
        log(f"✗ 找不到技能目录：{skills_src}")
        return 1
    skill_names = sorted([d.name for d in skills_src.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()])
    if not skill_names:
        log("✗ 没有找到任何技能（skills/*/SKILL.md）")
        return 1
    manifest = json.loads((plugin_dir / ".codebuddy-plugin" / "plugin.json").read_text(encoding="utf-8-sig"))
    version = str(manifest.get("version", "0.0.0"))
    description = str(manifest.get("description", ""))

    raw = [t.strip().lower() for t in args.target.split(",") if t.strip()]
    if raw == ["auto"]:
        targets = detect_targets(home, config_dir)
        if not targets:
            targets = ["agents"]
            log("! 没有检测到已安装的 AI 工具目录，默认装到通用共享目录 ~/.agents/skills/")
    elif raw == ["all"]:
        targets = list(ALL_TARGETS)
    else:
        targets = raw
    if args.scope == "project":
        targets = [t for t in targets if t != "workbuddy"]
        if not targets:
            targets = ["agents"]
    unknown = [t for t in targets if t != "workbuddy" and t not in SKILL_DIRS]
    if unknown:
        log(f"✗ 不支持的平台：{', '.join(unknown)}（可选：{', '.join(ALL_TARGETS)}）")
        return 1

    log("=" * 58)
    log(f"  标书助手 BidMaster v{version} · 多平台{'卸载' if args.uninstall else '安装'}")
    log("=" * 58)
    log(f"技能（{len(skill_names)}）: {', '.join(skill_names)}")
    log(f"平台        : {', '.join(targets)}    范围: {args.scope}")
    if args.dry_run:
        log("[dry-run] 只预览，不做任何改动。")

    backup_root = home / ".bidmaster-install-backups"
    ok = True
    visited = set()
    for t in targets:
        if t != "workbuddy":
            destination = skills_root(t, args.scope, home, project_dir)
            if destination in visited:
                continue
            visited.add(destination)
        if t == "workbuddy":
            if args.uninstall:
                uninstall_workbuddy(version, config_dir, args.dry_run)
            else:
                ok = install_workbuddy(plugin_dir, version, description, config_dir, args.dry_run, args.force) and ok
        else:
            if args.uninstall:
                uninstall_skills(t, skill_names, args.scope, home, project_dir, args.dry_run)
            else:
                install_skills(t, skill_names, skills_src, args.scope, home, project_dir, args.dry_run, backup_root)

    log("")
    if args.dry_run:
        log("预览结束，未修改任何文件。")
        return 0
    if not ok:
        log("安装未完成。")
        return 1
    if args.uninstall:
        log("卸载完成。重启对应工具后生效。")
    else:
        log("安装完成。重启对应工具（或新开会话）后，在技能列表里应能看到这 7 个技能：")
        log("  bidmaster / tender-analysis / bid-drafting / bid-price-check / bid-compliance-check / company-profile / bidmaster-workbench")
        log("也可以直接说：'帮我看看这份招标文件' 或 '帮我做标书' 触发。")
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        log("\n已取消。")
        sys.exit(130)
