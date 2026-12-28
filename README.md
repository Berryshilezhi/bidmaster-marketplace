# 标书助手市场（bidmaster-marketplace）

这是「标书助手 · BidMaster」插件的**市场仓库**：仓库根目录带 `.codebuddy-plugin/marketplace.json`，插件本体在 `plugins/bidmaster/`。把仓库推到 Git 后，别的电脑可以把它当作插件市场添加并安装；也可以直接拷贝到本机本地市场。

插件本身说明见 [`plugins/bidmaster/README.md`](plugins/bidmaster/README.md)。

## 目录结构

```
bidmaster-marketplace/
├── .codebuddy-plugin/marketplace.json   市场清单（必需，仓库根目录）
├── plugins/bidmaster/                   插件本体
│   ├── .codebuddy-plugin/plugin.json    插件清单（name / version）
│   ├── skills/                          5 个技能
│   ├── assets/workbench.html            离线单页工作台
│   └── ai.workbuddy/assets/icon.svg     图标
└── tools/install_local.py               拷贝到本机本地市场的安装脚本
```

## 在别的电脑上使用

### 方式一：当作 Git 市场添加（推荐，多机/多人）

1. 把本仓库推到 Git（GitHub / GitLab / Gitee / 内网 Git 均可，私有仓库需对方有访问权限）。
2. 对方在 WorkBuddy 的插件页面点 **+**，添加市场，填仓库地址（Git URL 或 GitHub 仓库地址）。
3. 在该市场里找到「标书助手 / BidMaster」，安装并启用；必要时完全退出再打开 WorkBuddy。

官方文档（WorkBuddy 插件市场）说明市场来源支持 **GitHub 仓库、Git URL、本地路径、HTTP URL**。如果桌面端添加 Git 市场失败，直接用方式二。

### 方式二：拷贝到本机本地市场（最稳，不依赖联网）

```bash
python tools/install_local.py            # 默认装到 ~/.workbuddy
python tools/install_local.py --dry-run  # 先看会做什么
python tools/install_local.py --force    # 本机已装过旧版本时覆盖（会先备份原目录）
```

脚本做两件事：把 `plugins/bidmaster` 复制到 `<配置目录>/plugins/marketplaces/workbuddy-plugins-local/bidmaster/`，并确保该本地市场的 `marketplace.json` 里有 `bidmaster` 条目（写入前自动备份）。它**不会**改动应用的已安装/启用记录——装完仍需在插件页面里安装/启用。

手动等价三步：

1. 复制 `plugins/bidmaster/` → `~/.workbuddy/plugins/marketplaces/workbuddy-plugins-local/bidmaster/`
   （Windows：`C:\Users\<用户名>\.workbuddy\plugins\marketplaces\workbuddy-plugins-local\`）
2. 确认 `workbuddy-plugins-local/.codebuddy-plugin/marketplace.json` 的 `plugins` 里有 `{"name":"bidmaster","source":"./bidmaster","version":"1.0.0"}`
3. 重启 WorkBuddy，在插件页面安装/启用「标书助手」

### 方式三：直接把插件目录发给同事

把 `plugins/bidmaster/` 打包发给对方，对方按方式二的手动三步放置即可。插件纯本地、无连接器、无授权，不含任何密钥。

## 更新流程

1. 修改 `plugins/bidmaster/` 里的内容。
2. **提升 `plugins/bidmaster/.codebuddy-plugin/plugin.json` 的 `version`**（修复升修订号、新增组件升次版本号、破坏性变更升主版本号），并同步本文件里该插件的 `version`。版本号不变，更新不会生效。
3. 提交并推送；对方更新市场 / 重新安装后生效。

## 注意事项

- 插件安装后会被复制到应用缓存目录，因此**包内不能引用插件目录之外的路径**（本插件全部自包含）。
- 不要把任何密钥、令牌、证书写进仓库；本插件无连接器，不需要凭据。
- `assets/workbench.html` 是纯本地页面，数据保存在使用者自己浏览器的 localStorage，不会随仓库同步。

## 常见问题

- **技能不显示**：清掉 `~/.workbuddy/plugins/cache` 后重启 WorkBuddy，再重新安装。
- **市场加载失败**：确认仓库根目录有 `.codebuddy-plugin/marketplace.json`，且对方能访问该仓库。
- **安装报"路径未找到"**：检查 `marketplace.json` 里 `source` 的相对路径是否正确（`./plugins/bidmaster`）。
