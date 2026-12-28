#!/usr/bin/env python3
"""把 plugins/bidmaster 安装到本机 WorkBuddy 本地市场（workbuddy-plugins-local）。

只做两件事：
1. 复制插件目录到 <配置目录>/plugins/marketplaces/workbuddy-plugins-local/bidmaster/
2. 确保该本地市场的 .codebuddy-plugin/marketplace.json 里有 bidmaster 条目（写入前备份）

不会修改应用的已安装 / 启用记录，装完仍需在 WorkBuddy 插件页面里安装或启用。

用法：
    python tools/install_local.py
    python tools/install_local.py --dry-run
    python tools/install_local.py --config-dir /path/to/.workbuddy
    python tools/install_local.py --force        # 覆盖已存在的插件目录
"""

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

MARKET = "workbuddy-plugins-local"
PLUGIN = "bidmaster"


def find_plugin_json(plugin_dir: Path) -> dict:
    for name in (".codebuddy-plugin", ".workbuddy-plugin", ".claude-plugin"):
        f = plugin_dir / name / "plugin.json"
        if f.is_file():
            return json.loads(f.read_text(encoding="utf-8"))
    raise SystemExit(f"找不到插件清单：{plugin_dir}")


def backup(path: Path) -> Path:
    stamp = time.strftime("%Y%m%d-%H%M%S")
    target = path.with_name(path.name + f".bak-{stamp}")
    shutil.copy2(path, target)
    return target


def main() -> None:
    ap = argparse.ArgumentParser(description="安装 bidmaster 到本机本地插件市场")
    ap.add_argument("--config-dir", default=os.environ.get("WORKBUDDY_CONFIG_DIR") or str(Path.home() / ".workbuddy"),
                    help="WorkBuddy 配置目录，默认 ~/.workbuddy 或环境变量 WORKBUDDY_CONFIG_DIR")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的插件目录")
    ap.add_argument("--dry-run", action="store_true", help="只打印将要执行的操作")
    args = ap.parse_args()

    repo = Path(__file__).resolve().parent.parent
    src = repo / "plugins" / PLUGIN
    if not src.is_dir():
        raise SystemExit(f"插件源目录不存在：{src}")

    manifest = find_plugin_json(src)
    version = str(manifest.get("version", "0.0.0"))
    description = str(manifest.get("description", ""))

    market_dir = Path(args.config_dir) / "plugins" / "marketplaces" / MARKET
    dest = market_dir / PLUGIN
    market_json = market_dir / ".codebuddy-plugin" / "marketplace.json"

    print(f"源插件      : {src}")
    print(f"目标市场    : {market_dir}")
    print(f"插件版本    : {version}")

    if dest.exists() and not args.force and not args.dry_run:
        raise SystemExit(f"目标已存在：{dest}\n如需覆盖请加 --force（会先备份原目录）")

    if args.dry_run:
        if dest.exists():
            print("[dry-run] 目标已存在：需要 --force 才会覆盖（覆盖前会备份原目录）")
        print("[dry-run] 将复制插件目录并更新 marketplace.json，不做任何改动")
        return

    market_dir.mkdir(parents=True, exist_ok=True)

    if dest.exists():
        stamp = time.strftime("%Y%m%d-%H%M%S")
        bak = dest.with_name(f"{PLUGIN}.bak-{stamp}")
        shutil.move(str(dest), str(bak))
        print(f"已备份原目录: {bak}")

    shutil.copytree(src, dest)
    print(f"已复制插件  : {dest}")

    if market_json.is_file():
        data = json.loads(market_json.read_text(encoding="utf-8"))
        bak = backup(market_json)
        print(f"已备份清单  : {bak}")
    else:
        market_json.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "name": MARKET,
            "description": f"{MARKET} marketplace (auto-generated)",
            "plugins": [],
        }

    plugins = data.setdefault("plugins", [])
    entry = {"name": PLUGIN, "source": f"./{PLUGIN}", "description": description, "version": version}
    for i, p in enumerate(plugins):
        if isinstance(p, dict) and p.get("name") == PLUGIN:
            plugins[i] = entry
            break
    else:
        plugins.append(entry)

    tmp = market_json.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, market_json)
    print(f"已更新清单  : {market_json}")

    print("\n完成。下一步：重启 WorkBuddy，在插件页面找到「标书助手」并安装 / 启用。")
    print("若技能未出现，可清理 ~/.workbuddy/plugins/cache 后重启再试。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
