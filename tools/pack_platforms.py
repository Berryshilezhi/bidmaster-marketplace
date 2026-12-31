#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 plugins/bidmaster 打成一端一包的分发包（只用 Python 标准库）。

输出到仓库同级目录 BidMaster-PlatformPacks-v<version>/：

  agent-plugins/   Qwen Code、TRAE 轻量版等 Agent Plugins 1.0.0 宿主（根 plugin.json）
  kimi/            Kimi Code CLI（kimi.plugin.json）
  minimax/         MiniMax Code（.minimax-plugin/plugin.json，ZIP 根直接放清单，不套目录）
  zcode/           智谱 ZCode / GLM（.zcode-plugin/plugin.json）
  arkclaw/         火山方舟 ArkClaw / 豆包生态（每个技能一个 ZIP，单顶层目录）
  dsh/             DeepSeek Harness（纯技能目录包）

每个包写完立即回读校验，任何一项不符就报错退出，不留半成品。
"""

import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLUGIN = REPO / "plugins" / "bidmaster"
SKILLS = PLUGIN / "skills"

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
AGENT_PLUGIN_NAME_RE = re.compile(r"^(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def skill_files():
    """返回 {技能名: [相对 skills/ 的路径...]}，只收普通文件。"""
    out = {}
    for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        if not (d / "SKILL.md").is_file():
            continue
        files = sorted(p.relative_to(SKILLS).as_posix() for p in d.rglob("*") if p.is_file())
        out[d.name] = files
    return out


def frontmatter(skill: str):
    text = (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
    lines = text.split("\n")
    if lines[0].strip() != "---":
        raise ValueError(f"{skill}/SKILL.md 缺少 frontmatter 起始 ---")
    end = lines.index("---", 1)
    fm = {}
    for line in lines[1:end]:
        if not line.strip() or line.startswith((" ", "\t")):
            continue
        key, _, value = line.partition(":")
        fm[key.strip()] = value.strip()
    return fm, "\n".join(lines[end + 1:])


def write_zip(path: Path, entries: dict):
    """entries: {包内路径: bytes}。先写临时文件再改名，失败不留残包。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".zip.tmp")
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            for name, blob in entries.items():
                z.writestr(name, blob)
        with zipfile.ZipFile(tmp) as z:
            if z.testzip() is not None:
                raise ValueError("ZIP CRC 校验失败")
            if set(z.namelist()) != set(entries):
                raise ValueError("ZIP 条目与预期不一致")
            for name, blob in entries.items():
                if z.read(name) != blob:
                    raise ValueError(f"ZIP 内容回读不一致：{name}")
        tmp.replace(path)
    except BaseException:
        if tmp.exists():
            tmp.unlink()
        raise


def base_entries(skills, prefix="", include_license=True, include_readme=True):
    entries = {}
    for skill, files in skills.items():
        for rel in files:
            entries[f"{prefix}skills/{rel}"] = (SKILLS / rel).read_bytes()
    if include_license:
        entries[f"{prefix}LICENSE"] = (REPO / "LICENSE").read_bytes()
    if include_readme:
        entries[f"{prefix}README.md"] = (PLUGIN / "README.md").read_bytes()
    return entries


def check_versions(version):
    """五处清单版本号必须一致，否则各平台会看到不同版本。"""
    others = {
        "plugins/bidmaster/plugin.json": None,
        "plugins/bidmaster/kimi.plugin.json": None,
        "plugins/bidmaster/.zcode-plugin/plugin.json": None,
        "plugins/bidmaster/.minimax-plugin/plugin.json": None,
        ".codebuddy-plugin/marketplace.json": None,
    }
    for rel in others:
        data = read_json(REPO / rel)
        if "plugins" in data:
            others[rel] = str(data["plugins"][0].get("version", ""))
        else:
            others[rel] = str(data.get("version", ""))
    bad = {rel: v for rel, v in others.items() if v != version}
    if bad:
        detail = "；".join(f"{rel}={v}" for rel, v in bad.items())
        raise ValueError(f"清单版本号不一致（应为 {version}）：{detail}")


def check_common(skills):
    if len(skills) != 7:
        raise ValueError(f"技能数量应为 7，实际 {len(skills)}")
    for skill in skills:
        if not SKILL_NAME_RE.fullmatch(skill):
            raise ValueError(f"技能名不符合 kebab-case：{skill}")
        fm, body = frontmatter(skill)
        if fm.get("name") != skill:
            raise ValueError(f"{skill}/SKILL.md 的 name 与目录名不一致：{fm.get('name')}")
        if not fm.get("description"):
            raise ValueError(f"{skill}/SKILL.md 缺少 description")
        if "<" in fm["description"]:
            raise ValueError(f"{skill} 的 description 含 XML 标签字符")
        if not body.strip():
            raise ValueError(f"{skill}/SKILL.md 正文为空")


def pack_agent_plugins(skills, version, out_dir):
    """Qwen Code / TRAE 轻量版：根 plugin.json + skills/。"""
    manifest = read_json(PLUGIN / "plugin.json")
    if manifest.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        raise ValueError("根 plugin.json 的 $schema 不是 Agent Plugins 1.0.0")
    if not AGENT_PLUGIN_NAME_RE.fullmatch(str(manifest.get("name", ""))):
        raise ValueError("根 plugin.json 的 name 不符合 Agent Plugins 命名规则")
    allowed = {"$schema", "name", "version", "description", "author",
               "homepage", "repository", "license", "keywords", "extensions"}
    extra = set(manifest) - allowed
    if extra:
        raise ValueError(f"根 plugin.json 含规范外顶层字段：{sorted(extra)}")

    entries = base_entries(skills)
    entries["plugin.json"] = (PLUGIN / "plugin.json").read_bytes()
    entries["ai.workbuddy/assets/icon.svg"] = (PLUGIN / "ai.workbuddy/assets/icon.svg").read_bytes()
    target = out_dir / "agent-plugins" / f"BidMaster-AgentPlugins-v{version}.zip"
    write_zip(target, entries)
    print(f"  ✓ agent-plugins  {len(entries):3} 文件  {target.stat().st_size:>7} 字节  {target.name}")
    return target


def pack_kimi(skills, version, out_dir):
    manifest = read_json(PLUGIN / "kimi.plugin.json")
    if not re.fullmatch(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*(@[A-Za-z0-9_-]+)?", str(manifest.get("name", ""))):
        raise ValueError("kimi.plugin.json 的 name 不符合 Kimi 命名规则")
    if manifest.get("skills") != "./skills/":
        raise ValueError("kimi.plugin.json 的 skills 应为 ./skills/")

    entries = base_entries(skills)
    entries["kimi.plugin.json"] = (PLUGIN / "kimi.plugin.json").read_bytes()
    target = out_dir / "kimi" / f"BidMaster-Kimi-v{version}.zip"
    write_zip(target, entries)
    print(f"  ✓ kimi           {len(entries):3} 文件  {target.stat().st_size:>7} 字节  {target.name}")
    return target


def pack_minimax(skills, version, out_dir):
    manifest = read_json(PLUGIN / ".minimax-plugin" / "plugin.json")
    if manifest.get("schemaVersion") != 1:
        raise ValueError("MiniMax 清单 schemaVersion 应为 1")
    if not re.fullmatch(r"[a-z][a-z0-9._-]{0,79}", str(manifest.get("name", ""))):
        raise ValueError("MiniMax 清单 name 不合规")
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", ""))):
        raise ValueError("MiniMax 清单 version 不是 SemVer")
    for field in ("displayName", "description", "author"):
        if not str(manifest.get(field, "")).strip():
            raise ValueError(f"MiniMax 清单缺少 {field}")
    if not 0 <= len(manifest.get("exampleQueries", [])) <= 3:
        raise ValueError("MiniMax exampleQueries 需 0–3 条")
    icon = manifest.get("icon", "")
    if not icon or Path(icon).suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise ValueError("MiniMax 图标必须是 png/jpg/jpeg/webp")
    if not (PLUGIN / icon).is_file():
        raise ValueError(f"MiniMax 图标文件不存在：{icon}")
    for key in ("apps", "mcpServers", "skills"):
        if not isinstance(manifest.get(key), list):
            raise ValueError(f"MiniMax 清单 {key} 必须是数组")
    for rel in manifest["skills"]:
        if not (PLUGIN / rel).is_file():
            raise ValueError(f"MiniMax 清单引用了不存在的技能文件：{rel}")
    declared = {Path(r).parent.name for r in manifest["skills"]}
    if declared != set(skills):
        raise ValueError(f"MiniMax 清单未覆盖全部技能：{sorted(set(skills) - declared)}")

    # MiniMax 要求 ZIP 根直接含 .minimax-plugin/plugin.json，且路径只用 ASCII。
    entries = base_entries(skills)
    entries[".minimax-plugin/plugin.json"] = (PLUGIN / ".minimax-plugin" / "plugin.json").read_bytes()
    entries[icon] = (PLUGIN / icon).read_bytes()
    for name in entries:
        if not name.isascii():
            raise ValueError(f"MiniMax 包内路径含非 ASCII 字符：{name}")
    target = out_dir / "minimax" / f"BidMaster-MiniMax-v{version}.zip"
    write_zip(target, entries)
    print(f"  ✓ minimax        {len(entries):3} 文件  {target.stat().st_size:>7} 字节  {target.name}")
    return target


def pack_zcode(skills, version, out_dir):
    manifest = read_json(PLUGIN / ".zcode-plugin" / "plugin.json")
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,127}", str(manifest.get("name", ""))):
        raise ValueError("ZCode 清单 name 不合规")

    entries = base_entries(skills)
    entries[".zcode-plugin/plugin.json"] = (PLUGIN / ".zcode-plugin" / "plugin.json").read_bytes()
    target = out_dir / "zcode" / f"BidMaster-ZCode-v{version}.zip"
    write_zip(target, entries)
    print(f"  ✓ zcode          {len(entries):3} 文件  {target.stat().st_size:>7} 字节  {target.name}")
    return target


def pack_arkclaw(skills, version, out_dir):
    """火山方舟 ArkClaw / 豆包生态：一个技能一个 ZIP，单顶层目录，目录内直接放 SKILL.md。"""
    targets = []
    for skill, files in skills.items():
        if len(skill) > 64:
            raise ValueError(f"技能名超过 64 字符：{skill}")
        if "agentkit" in skill:
            raise ValueError(f"技能名含平台保留字段：{skill}")
        entries = {}
        for rel in files:
            inner = rel.split("/", 1)[1]  # 去掉 skills/ 下的技能目录前缀
            entries[f"{skill}/{inner}"] = (SKILLS / rel).read_bytes()
        roots = {name.split("/")[0] for name in entries}
        if roots != {skill}:
            raise ValueError(f"{skill} 包出现多个顶层目录：{sorted(roots)}")
        if f"{skill}/SKILL.md" not in entries:
            raise ValueError(f"{skill} 包缺少顶层 SKILL.md")
        if sum(1 for n in entries if n.endswith("/SKILL.md")) != 1:
            raise ValueError(f"{skill} 包内 SKILL.md 数量不为 1")
        target = out_dir / "arkclaw" / f"{skill}-v{version}.zip"
        write_zip(target, entries)
        targets.append(target)
    total = sum(t.stat().st_size for t in targets)
    print(f"  ✓ arkclaw        {len(targets):3} 个包  {total:>7} 字节  每个技能一个 ZIP")
    return targets


def pack_dsh(skills, version, out_dir):
    """DeepSeek Harness：纯技能目录，解压到 $DSH_HOME/skills/ 即生效。

    包内只有 7 个技能目录加一份 LICENSE，不放 README——dsh 会把技能根目录下的扁平 .md
    当成技能扫描，缺 frontmatter 会刷警告；LICENSE 没有 .md 扩展名，不会被扫描。
    """
    entries = {"LICENSE": (REPO / "LICENSE").read_bytes()}
    for skill, files in skills.items():
        for rel in files:
            inner = rel.split("/", 1)[1]
            entries[f"{skill}/{inner}"] = (SKILLS / rel).read_bytes()
    if any(name.count("/") == 0 and name.endswith(".md") for name in entries):
        raise ValueError("dsh 包内不应出现技能根目录下的散落 .md 文件")
    target = out_dir / "dsh" / f"BidMaster-DSH-Skills-v{version}.zip"
    write_zip(target, entries)
    print(f"  ✓ dsh            {len(entries):3} 文件  {target.stat().st_size:>7} 字节  {target.name}")
    return target


def main() -> int:
    version = str(read_json(PLUGIN / ".codebuddy-plugin" / "plugin.json").get("version", "0.0.0"))
    out_dir = REPO.parent / f"BidMaster-PlatformPacks-v{version}"

    skills = skill_files()
    check_common(skills)
    check_versions(version)

    print(f"标书助手 BidMaster v{version} · 多平台打包")
    print(f"技能（{len(skills)}）: {', '.join(skills)}")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    pack_agent_plugins(skills, version, out_dir)
    pack_kimi(skills, version, out_dir)
    pack_minimax(skills, version, out_dir)
    pack_zcode(skills, version, out_dir)
    pack_arkclaw(skills, version, out_dir)
    pack_dsh(skills, version, out_dir)

    print(f"\n输出目录：{out_dir}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"✗ 打包失败：{exc}")
        sys.exit(1)
