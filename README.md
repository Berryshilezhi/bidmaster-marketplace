# 标书助手 · BidMaster（bidmaster-marketplace）

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

给做标书的人用的一站式投标辅助工具包：解析招标文件、生成响应清单、起草标书目录与正文、排查废标风险、沉淀企业资料，并附带一个离线单页工作台。

**v2.0.0 起一套技能多端通用**：同一份 `SKILL.md` 技能包，既能作为 WorkBuddy 插件安装，也能直接装进 dsh（DeepSeek Harness）、Qwen Code、MiniMax Code、Claude Code、Codex CLI、Cursor、Gemini CLI 等支持 Agent Skills 的工具。

## 支持的平台

| 平台 | 安装位置 | 安装方式 |
|---|---|---|
| **WorkBuddy** | 插件市场 `workbuddy-plugins-local` | `python tools/install.py --target workbuddy`（或添加本仓库为 Git 市场） |
| **dsh**（DeepSeek Harness） | `~/.dsh/skills/` | `python tools/install.py --target dsh` |
| **Qwen Code** | `~/.qwen/skills/`（也读 `~/.agents/skills/`） | `python tools/install.py --target qwen` |
| **MiniMax Code** | `~/.agents/skills/`（也读 `~/.claude/skills/`、`~/.codex/skills/`） | `python tools/install.py --target minimax` |
| **Claude Code** | `~/.claude/skills/` | `python tools/install.py --target claude` |
| **Codex CLI** | `~/.agents/skills/` | `python tools/install.py --target codex` |
| **Cursor** | `~/.cursor/skills/`（或项目 `.agents/skills/`） | `python tools/install.py --target cursor` |
| **Gemini CLI** | `~/.gemini/skills/`（或 `~/.agents/skills/`） | `python tools/install.py --target gemini` |
| 任意 Agent Skills 宿主 | `~/.agents/skills/` 或项目 `.agents/skills/` | `python tools/install.py --target agents` |

## 一条命令装全部

```bash
git clone https://github.com/Berryshilezhi/bidmaster-marketplace.git
cd bidmaster-marketplace

python tools/install.py --list          # 看支持的平台和安装位置
python tools/install.py                 # 自动检测本机已装的工具并安装
python tools/install.py --target all    # 全部平台都装一份
python tools/install.py --target dsh,qwen,minimax
python tools/install.py --target workbuddy
python tools/install.py --target qwen --scope project --project-dir D:/my-bid   # 装进项目 .agents/skills/
python tools/install.py --target all --uninstall   # 卸载（只删这 6 个技能）
```

脚本只用 Python 标准库；改动任何文件前自动备份。`--dry-run` 可先预览。

## 手动安装（不用脚本）

**WorkBuddy**：把 `plugins/bidmaster/` 复制到
`~/.workbuddy/plugins/marketplaces/workbuddy-plugins-local/bidmaster/`，并确认该目录下 `.codebuddy-plugin/marketplace.json` 的 `plugins` 里有 `{"name":"bidmaster","source":"./bidmaster","version":"2.0.0"}`；重启 WorkBuddy 后在插件页面安装/启用。

**其他工具**：把 `skills/` 里的 6 个文件夹复制到对应目录即可：

| 工具 | 复制到 |
|---|---|
| dsh | `~/.dsh/skills/` |
| Qwen Code | `~/.qwen/skills/` |
| MiniMax Code / Codex / 通用 | `~/.agents/skills/` |
| Claude Code | `~/.claude/skills/` |
| Cursor | `~/.cursor/skills/` 或项目 `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` 或 `~/.agents/skills/` |
| 项目内共享（多工具通用） | `<项目>/.agents/skills/` |

## 6 个技能

| 技能 | 作用 | 触发示例 |
|---|---|---|
| `bidmaster` | 总入口：判断阶段并路由到专项技能 | "帮我做标书"、"投标从哪开始" |
| `tender-analysis` | 招标文件解析：解析卡 + 逐条响应清单 + 待澄清问题 + 倒排时间表 | "看看这份招标文件"、"提取评分标准和废标条款" |
| `bid-drafting` | 标书目录与正文起草：目录映射评分点、篇幅规划、投标语体、章节骨架 | "生成标书目录"、"写技术方案"、"写偏离表" |
| `bid-compliance-check` | 五层合规质检：否决项、报价算术、评分覆盖、形式一致性、表述风险 | "检查有没有废标风险"、"提交前审一遍" |
| `company-profile` | 企业资料库：证照/业绩/人员/模板台账与到期预警 | "建资质库"、"哪些证书快到期" |
| `bidmaster-workbench` | 离线单页工作台：清单跟踪、废标自查、模板速查、导入导出 | "打开工作台"、"把清单导出来" |

每个技能都自带 `references/` 参考模板，按需读取，不占上下文。

## 目录结构

```
bidmaster-marketplace/
├── .codebuddy-plugin/marketplace.json      WorkBuddy 市场清单（根目录）
├── plugins/bidmaster/                      插件本体（唯一来源）
│   ├── .codebuddy-plugin/plugin.json       插件清单（name / version）
│   ├── skills/                             6 个技能（含 references/ 与工作台 assets/）
│   ├── ai.workbuddy/assets/icon.svg        图标
│   └── README.md
├── skills/                                 根目录镜像（由 tools/sync_skills.py 生成，勿手改）
├── tools/
│   ├── install.py                          多平台安装器（WorkBuddy / dsh / qwen / minimax / claude / codex / cursor / gemini）
│   ├── sync_skills.py                      插件技能 → 根目录 skills/ 同步
│   └── install_local.py                    旧版：只注册到 WorkBuddy 本地市场
└── README.md
```

## 在别的电脑上使用（WorkBuddy 便携包）

不想克隆仓库时，可直接用 U 盘里的技能包 `BidMaster-SkillPack-v2.0.0.zip`：解压后双击 `双击安装-Windows.bat`（或运行 `python install.py`）把 6 个技能装进 `~/.workbuddy/skills/`；也可以把解压出来的文件夹直接作为 WorkBuddy 工作区打开（自带 `.workbuddy/skills/`）。

## v2.0.0 更新内容

- **多端通用**：6 个技能全部改为工具无关写法（不依赖任何特定软件的工具名），新增 `bidmaster` 总入口技能。
- **内容加厚**：每个技能补充质量自检与交付标准，新增 7 份 `references/` 参考模板（解析卡/响应清单/澄清问题/倒排表、资格与废标核对清单、章节骨架、投标语体句式、废标检查清单、递交前确认清单、台账模板）。
- **工作台随技能走**：`workbench.html` 移入 `skills/bidmaster-workbench/assets/`，装到任何宿主都能找到；使用指南更新为 6 个技能。
- **多平台安装器**：`tools/install.py` 一条命令装到 WorkBuddy / dsh / Qwen Code / MiniMax Code / Claude Code / Codex / Cursor / Gemini CLI；支持项目级 `.agents/skills/` 与卸载。
- **根目录 `skills/` 镜像**：方便 `npx skills add`、`qwen skills install`、`gemini skills install` 等直接发现。

## 更新流程

1. 只改 `plugins/bidmaster/` 里的内容（唯一来源）。
2. **提升 `plugins/bidmaster/.codebuddy-plugin/plugin.json` 的 `version`**，并同步 `.codebuddy-plugin/marketplace.json` 里的 `version`。
3. 运行 `python tools/sync_skills.py` 同步根目录 `skills/`。
4. 提交并推送；对方更新市场 / 重新运行 `tools/install.py` 后生效。

## 注意事项

- 插件安装后会被复制到缓存目录，包内不能引用插件目录之外的路径（本插件全部自包含）。
- 不要把任何密钥、令牌、证书写进仓库；本插件无连接器、无命令行工具、不需要凭据。
- 工作台是纯本地页面，数据保存在使用者自己浏览器的 localStorage，不会随仓库同步。

## 常见问题

- **WorkBuddy 技能不显示**：确认 `~/.workbuddy/skills/` 或插件已启用；清掉 `~/.workbuddy/plugins/cache` 后重启再试。
- **dsh 不显示**：确认技能目录在 `~/.dsh/skills/<name>/SKILL.md`，重启 dsh。
- **Qwen / MiniMax / Codex / Gemini 不显示**：确认装到了 `~/.qwen/skills/` 或 `~/.agents/skills/`，新开会话；用 `/skills` 查看。
- **市场加载失败**：确认仓库根目录有 `.codebuddy-plugin/marketplace.json`，且对方能访问该仓库。

## 开源许可

本项目采用 **MIT License**，详见 [LICENSE](LICENSE)。可自由使用、修改、分发和商用，保留版权与许可声明即可。
