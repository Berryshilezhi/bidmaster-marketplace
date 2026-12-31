# 标书助手 · BidMaster

给做标书的人用的一站式投标辅助插件：解析招标文件、生成响应清单、起草标书目录与正文、排查废标风险、沉淀企业资料，并附带一个离线单页工作台。

**v2.0.0 起同一套技能可跨工具使用**：作为 WorkBuddy 插件安装时是完整插件；把 `skills/` 复制到 dsh（`~/.dsh/skills/`）、Qwen Code（`~/.qwen/skills/`）、MiniMax Code（`~/.agents/skills/`）等宿主也能直接用。

## 包含的组件

| 类型 | 名称 | 作用 |
|---|---|---|
| 技能 | `bidmaster` | 总入口：判断阶段并路由到专项技能 |
| 技能 | `tender-analysis` | 招标文件解析与响应核对 |
| 技能 | `bid-drafting` | 标书目录与正文起草 |
| 技能 | `bid-price-check` | 分项、成套、跨表及零整比核对 |
| 技能 | `bid-compliance-check` | 合规质检与废标排查（五层核查） |
| 技能 | `company-profile` | 企业资料与模板复用 |
| 技能 | `bidmaster-workbench` | 离线工作台使用指南与联动 |
| 资源 | `skills/bidmaster-workbench/assets/workbench.html` | 离线单页工作台（使用指南 / 响应清单 / 废标自查 / 模板速查） |

**无连接器、无命令行工具、无需任何授权**，装好即可用。离线工作台不发起网络请求。AI 对话和文件处理取决于宿主及配置，敏感资料先按公司要求脱敏。

## 快速开始

1. 在 WorkBuddy 的插件管理里启用「标书助手」（已注册到本地市场 `workbuddy-plugins-local`）。
2. 直接用大白话提需求，例如：
   - “帮我做标书”（自动进入总入口 `bidmaster`）
   - “帮我看看这份招标文件，提取评分标准和废标条款”
   - “按评分标准生成标书目录”
   - “检查这份标书有没有废标风险”
   - “建一个公司资质库”
3. 打开工作台：双击 `skills/bidmaster-workbench/assets/workbench.html`（纯本地页面，数据保存在浏览器 localStorage）。

推荐流程：解析招标文件 → 核准入和证照 → 分包跟踪 → 起草 → 逐型号核价 → 成稿质检 → 递交前自查。

## 目录结构

```
bidmaster/
├── .codebuddy-plugin/plugin.json              插件清单
├── skills/                                    7 个技能（每个含 SKILL.md，按需附带 references/ 或 assets/）
│   ├── bidmaster/
│   ├── tender-analysis/references/
│   ├── bid-price-check/scripts/
│   ├── bid-drafting/references/
│   ├── bid-compliance-check/references/
│   ├── company-profile/references/
│   └── bidmaster-workbench/assets/workbench.html
├── ai.workbuddy/assets/icon.svg               图标（可替换）
└── README.md
```

## 跨工具使用

| 工具 | 技能目录 |
|---|---|
| WorkBuddy（全局） | `~/.workbuddy/skills/<技能名>/`（或作为插件安装） |
| dsh（DeepSeek Harness） | `~/.dsh/skills/<技能名>/` |
| Qwen Code | `~/.qwen/skills/<技能名>/`（也读 `~/.agents/skills/`） |
| MiniMax Code / Codex CLI | `~/.agents/skills/<技能名>/` |
| Claude Code | `~/.claude/skills/<技能名>/` |
| Cursor | `~/.cursor/skills/<技能名>/` |
| Gemini CLI | `~/.gemini/skills/<技能名>/`（或 `~/.agents/skills/`） |

仓库根目录 `tools/install.py --target <平台>` 可一键安装；技能正文全部为工具无关写法，不依赖特定宿主的工具名。

## 数据与安全

- 工作台不发起任何网络请求；清单与自查记录只存在本机浏览器，清除浏览器数据会丢失，重要内容请导出备份。
- 资质、业绩、证书编号、报价等敏感信息以原件为准，插件不会推测或补全。
- 插件不代为提交投标、不代发任何文件；对外动作一律由你确认后执行。

## 后续升级空间

当前版本按“纯本地、免授权”设计，已为接入外部系统预留扩展位：

- **接招标/采购平台**：新增 `mcp.json`（服务运行配置）+ `plugin.json` 中 `connectors[]`（展示与授权），如需 API Key 再加 `ai.workbuddy/token-schema.json`。
- **接内部资料库/CRM**：同上，用 `token` 授权方式由用户填写密钥，包内不写任何凭据。
- **规则与模板沉淀**：各技能的 `references/` 与工作台模板可随时按行业扩充。
- 修改插件后需提升 `version`（修复升修订号、新增组件升次版本号、破坏性变更升主版本号）并重新注册才会生效。

## 免责声明

插件提供解析、起草与核查辅助，最终以招标文件、答疑补遗及现行法律法规为准；关键信息（金额、日期、资质、签章）请人工复核。

## 许可

MITNC-1.0（MIT + NO CLAUDE，仅排除 Anthropic，source-available，非 OSI 开源），详见 [LICENSE](LICENSE)。
