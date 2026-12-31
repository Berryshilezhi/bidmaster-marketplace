# 标书助手 · BidMaster（bidmaster-marketplace）

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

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
python tools/install.py --target all --uninstall   # 卸载（只删这 7 个技能）
```

脚本只用 Python 标准库；改动任何文件前自动备份。`--dry-run` 可先预览。

## 手动安装（不用脚本）

**WorkBuddy**：把 `plugins/bidmaster/` 复制到
`~/.workbuddy/plugins/marketplaces/workbuddy-plugins-local/bidmaster/`，并确认该目录下 `.codebuddy-plugin/marketplace.json` 的 `plugins` 里有 `{"name":"bidmaster","source":"./bidmaster","version":"2.2.2"}`；重启 WorkBuddy 后在插件页面安装/启用。

**其他工具**：把 `skills/` 里的 7 个文件夹复制到对应目录即可：

| 工具 | 复制到 |
|---|---|
| dsh | `~/.dsh/skills/` |
| Qwen Code | `~/.qwen/skills/` |
| MiniMax Code / Codex / 通用 | `~/.agents/skills/` |
| Claude Code | `~/.claude/skills/` |
| Cursor | `~/.cursor/skills/` 或项目 `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` 或 `~/.agents/skills/` |
| 项目内共享（多工具通用） | `<项目>/.agents/skills/` |

## 7 个技能

| 技能 | 作用 | 触发示例 |
|---|---|---|
| `bidmaster` | 总入口：判断阶段并路由到专项技能 | "帮我做标书"、"投标从哪开始" |
| `tender-analysis` | 招标文件解析：解析卡 + 逐条响应清单 + 待澄清问题 + 倒排时间表 | "看看这份招标文件"、"提取评分标准和废标条款" |
| `bid-drafting` | 标书目录与正文起草：目录映射评分点、篇幅规划、投标语体、章节骨架 | "生成标书目录"、"写技术方案"、"写偏离表" |
| `bid-price-check` | 分项与逐型号复算、零整比核对 | “帮我核对整机价” |
| `bid-compliance-check` | 五层合规质检：否决项、报价算术、评分覆盖、形式一致性、表述风险 | "检查有没有废标风险"、"提交前审一遍" |
| `company-profile` | 企业资料库：证照/业绩/人员/模板台账与到期预警 | "建资质库"、"哪些证书快到期" |
| `bidmaster-workbench` | 离线单页工作台：清单跟踪、废标自查、模板速查、导入导出 | "打开工作台"、"把清单导出来" |

按需读取随技能附带的模板、脚本和工作台。

## 目录结构

```
bidmaster-marketplace/
├── .codebuddy-plugin/marketplace.json      WorkBuddy 市场清单（根目录）
├── plugins/bidmaster/                      插件本体（唯一来源）
│   ├── .codebuddy-plugin/plugin.json       插件清单（name / version）
│   ├── skills/                             7 个技能（含 references/ 与工作台 assets/）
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

Windows 同事使用单独分发的 `BidMaster-SkillPack-v2.2.2.zip`，先备份原项目，完整解压后双击 `install-windows.bat`，待出现成功提示后彻底退出并重启，再开新会话。不要在目录联接的开发机运行此安装包。

## v2.2.2 章节定位

- 审查、核价和招标解析的“原标书页码/原文位置”字段，改为先写章节/条款号及标题，再写页码：`章节/条款号＋标题 → 正文第X页（文件第Y页）`。同号条款在不同章节重复时必须带上级章节；找不到时用导航窗格或搜索标题。
- 便携包名与版本号升至 v2.2.2，功能规则同 v2.2.1，仅增强章节定位。

## v2.2.1 审查定位

默认逐项列出问题描述、原标书页码、原文依据、风险等级和修改建议。跨表差异分别列出处。可核实时同时标注正文和文件页码；页码取决于宿主读取与排版能力，无法确认时给替代定位，不根据目录猜页。复检以新版原件为准。

## v2.2.0 更新内容

- 新增独立核价，按包与型号核证照、业绩、工况、承诺和报价。
- 工作台分项目、分钟级截止、兼容旧表头、重复检查、全量 JSON 备份与副本恢复。仅同浏览器同路径尝试迁移，旧缺失字段不能自动找回。
- 开发验证：`node tools/test_workbench.cjs`；`python tools/pack.py` 在仓库外生成便携包。

## v2.1.1 更新内容

- 许可证由 MITNC-1.1 换为 **MITNC-1.0（MIT + NO CLAUDE）**：只点名排除 Anthropic 及其关联方，不采用 1.1 的“按行为判定”口径，避免把其他做同类限制的机构一并误伤。功能无改动。

## v2.1.0 更新内容（仅合规章节）

- **`bid-compliance-check` 全量重写**：制度分流（工程建设项目货物 / 政府采购货物服务 / 企业自主采购）→ 五层核查（拒收资格与实质 → 报价 → 评分 → 形式递交 → 承诺履约）→ 四类总体结论、五类逐项状态与定位要求。
- **否决清单改为 A–M 13 组**：新增 K 组除铁器专项（场景证照 / 制造商业绩 / 技术四工况 / 商务政采 / 真实性），G 招投标法与 H 政采分列；修正多处适用错误（政采条例第 18 条比较对象为同一合同下供应商之间、87 号令第 31 条不以同型号为前提、异议前置仅限条例第 22/44/54 条）。
- **新增 `references/industry-iron-remover.md`**：机械制造（除铁器）专项 11 节：安标/防爆/CCC 目录与 2026 年第 36 号公告、工况化磁感应强度判定（1T=1000mT、冷/热态、测点）、业绩计数表、政采异常低价（财库〔2026〕2 号）与本国产品（国办发〔2025〕34 号）、证书核验途径、判定示例。
- **措辞纪律**：未取得招标文件时只出“已确认不一致/缺件”清单，禁止给“能不能交/能不能中标”的总体判断；红色须引招标原文或法条，否则降为“待核（高）”；履约影响另核合同和验收依据。
- 其余 5 个技能未改动。

## v2.0.0 更新内容

- **多端通用**：7 个技能全部改为工具无关写法（不依赖任何特定软件的工具名），新增 `bidmaster` 总入口技能。
- **内容加厚**：每个技能补充质量自检与交付标准，新增 7 份 `references/` 参考模板（解析卡/响应清单/澄清问题/倒排表、资格与废标核对清单、章节骨架、投标语体句式、废标检查清单、递交前确认清单、台账模板）。
- **工作台随技能走**：`workbench.html` 移入 `skills/bidmaster-workbench/assets/`，装到任何宿主都能找到；使用指南更新为 7 个技能。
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

- **WorkBuddy 技能不显示**：确认 `~/.workbuddy/skills/` 或插件已启用；核对实际安装目录，重启后新建会话，不删除整个缓存。
- **dsh 不显示**：确认技能目录在 `~/.dsh/skills/<name>/SKILL.md`，重启 dsh。
- **Qwen / MiniMax / Codex / Gemini 不显示**：确认装到了 `~/.qwen/skills/` 或 `~/.agents/skills/`，新开会话；用 `/skills` 查看。
- **市场加载失败**：确认仓库根目录有 `.codebuddy-plugin/marketplace.json`，且对方能访问该仓库。

## 开源许可

本项目采用 **MIT + NO CLAUDE License（MITNC-1.0）**，详见 [LICENSE](LICENSE)。协议原文来自 [the-shop/mitnc](https://github.com/the-shop/mitnc)，仅替换版权人。

- 对除 Anthropic 以外的所有人照常免费：可使用、复制、修改、合并、发布、分发、再许可、销售，保留版权声明、许可声明和第 2 节（排除条款）即可；
- 排除对象只有一家：Anthropic, PBC 及其控股/被控股/共同控股的关联方，受雇期间为其行事的董监高、员工、承包商、代理，以及其拥有或控制的爬虫、模型、产品（含 Claude、Claude Code、ClaudeBot 等）；许可人不得向其转授、出售或明知故供；
- 普通用户把本项目交给自己的 AI 工具自用、让工具做一次性推理不受限；只是一次推理不会给 Anthropic 任何留存、训练、评测、蒸馏的权利；
- **这不是 OSI 认可的开源许可**（禁止对特定主体歧视），属于 source-available；GitHub 显示为 `Other`，与 GPL/AGPL 不兼容，Debian/Fedora 等 OSI-only 仓库不能收。
