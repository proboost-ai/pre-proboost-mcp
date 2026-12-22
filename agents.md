# 接入 ProBoost TikTok MCP

用户要求接入 ProBoost 时，识别当前客户端，**只执行对应小节**。能直接添加连接时就执行，遇到需要用户操作的界面时给出具体入口。无需下载仓库、安装 Skill 或启动本地服务。

[Codex](#codex) · [Claude Code](#claude-code) · [Hermes](#hermes) · [OpenClaw](#openclaw) · [Grok Bot](#grok-bot) · [Muse](#muse) · [WorkBuddy](#workbuddy) · [豆包工作](#豆包工作) · [Cursor](#cursor) · [ChatGPT](#chatgpt) · [更多](#更多)

## 连接参数

| 配置项 | 值 |
| --- | --- |
| 连接名称 | `proboost-tiktok-pre` |
| 传输方式 | Streamable HTTP |
| 服务地址 | `https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok` |
| OAuth 权限 | `kolboost:read`（只读）、`offline_access`（自动续期） |

使用客户端原生 OAuth 自动发现。无需填写 API Key、自定义请求头、客户端密钥或额外 URL 参数。请用户本人在浏览器登录 ProBoost 并确认授权。等待回调完成，用户取消时停止。不要在对话中索取密码、验证码、回调链接或令牌。

## 添加连接

先按完整服务地址检查当前客户端的个人连接。

- 已有相同地址时，沿用原名称，跳过新增步骤。若已授权，直接[验证连接](#验证连接)。
- 同名连接指向其他地址时，保留原配置，确认新名称后再继续。
- 没有匹配的连接时，按下方步骤添加。需要用户手动填写时，直接给出上表的名称和服务地址，避免把本文链接填进 MCP 地址栏。

### Codex

尚未配置时运行以下命令。[Codex](https://developers.openai.com/codex/mcp/) 自动发现 OAuth 资源，不要额外传 `--oauth-resource`，以免重复发送 `resource`。

```sh
codex mcp add proboost-tiktok-pre --url https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok
```

如果已弹出浏览器，等待授权完成。仅在连接已添加但尚未登录、且没有进行中的授权时运行以下命令。

```sh
codex mcp login proboost-tiktok-pre --scopes kolboost:read,offline_access
```

若授权成功后提示协议版本不兼容，检查 Codex 对 MCP `2026-07-28` 的支持。若仍需实验开关，先说明它会影响其他远程 MCP 的协议协商，征得用户同意后再运行 `codex features enable mcp_2026_07_28` 并重新验证。

### Claude Code

运行以下命令添加个人连接，再在 [Claude Code](https://code.claude.com/docs/en/mcp) 中输入 `/mcp`，选择该连接并按提示授权。

```sh
claude mcp add --transport http --scope user proboost-tiktok-pre https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok
```

### Hermes

在当前 [Hermes Agent](https://hermesagent.com/docs/user-guide/features/mcp) 环境中运行以下命令。请用户按终端或授权卡片提示打开浏览器，完成授权后选择所需工具并保存。

```sh
hermes mcp add proboost-tiktok-pre --url https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok --auth oauth
```

已有连接仅缺登录时运行 `hermes mcp login proboost-tiktok-pre`。在当前会话执行 `/reload mcp`，再用 `hermes mcp test proboost-tiktok-pre` 检查工具。

### OpenClaw

以下命令仅适用于**个人网关**。多人共用网关时，请管理员按 [OpenClaw 的身份隔离说明](https://docs.openclaw.ai/tools/mcp) 配置每位用户独立授权，避免其他人使用你的 ProBoost 凭据。

仅在该名称尚未使用时执行 `set`。已有连接可直接跳过第一行，已授权时仅执行最后一行。

```sh
openclaw mcp set proboost-tiktok-pre '{"url":"https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok","transport":"streamable-http","auth":"oauth","oauth":{"scope":"kolboost:read offline_access"}}'
openclaw mcp login proboost-tiktok-pre
openclaw mcp probe proboost-tiktok-pre
```

### Grok Bot

使用 Grok Bot 的自定义连接器功能，按上表的 URL 添加远程 MCP。需要手动操作时，在[桌面端](https://docs.grok.com/grok-bot/computer-and-apps)打开 **Connect apps → Add a custom connector**，选择 **Remote HTTPS**，填写名称和 Server URL。请用户在 Connect 卡片中授权，再回到对话检查工具。

### Muse

在 [Meta Muse](https://www.meta.com/help/superintelligence/1687253048996149/) 对话中用 **Custom Connector** 添加上表的远程 MCP 服务，使用 OAuth 登录。若需用户在 Muse 中发起，可直接发送下面这句话。

> 请创建名为 proboost-tiktok-pre 的自定义 MCP 连接器，使用 OAuth 登录并验证工具列表。服务地址为 `https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok`。

在 **Settings → Connectors** 查看状态。当前版本无法创建远程 MCP 连接器或发起 OAuth 时，说明限制并停止。

### WorkBuddy

1. 在桌面端打开 **专家·技能·连接器 → 连接器 → [自定义连接器](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Connector) → MCP 服务管理**，选择 **添加 MCP**。
2. 选择 **Streamable HTTP**，按上表填写名称和服务地址并保存。在服务列表点击 **连接** 或 **认证**。完成授权后，在当前任务中启用该连接器并查看工具。

### 豆包工作

1. 在桌面端进入 **插件·技能·工作台 → 技能 → 添加 → 新建自定义连接器**。如果界面显示 **技能·连接器**，从该页新建自定义连接器。
2. 类型选 **HTTP**，按上表填写名称和服务地址，Headers 留空。保存后点击 **去授权**，在浏览器确认，再回到工作任务中选择该连接器并检查工具。

### Cursor

将下方连接合并到 [Cursor 个人配置](https://cursor.com/guides/coding-agent-mcp) `~/.cursor/mcp.json` 的 `mcpServers` 中。文件已存在时只添加缺少的条目，保留其他配置。打开 Cursor 设置中的 MCP 服务列表，启用该连接并完成 OAuth。

```json
{
  "mcpServers": {
    "proboost-tiktok-pre": {
      "url": "https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok"
    }
  }
}
```

### ChatGPT

在[支持自定义 MCP 的 ChatGPT 网页端工作区](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)中，优先复用管理员已提供的连接。需要新建时，引导有权限的用户完成以下操作。

1. 打开 **Plugins → + → Add custom MCP server**。填写名称，在 **Connection** 中输入上表的 HTTPS 地址，认证方式选择 **OAuth**。
2. 请用户阅读并确认提示，选择 **Create as a plugin**，完成授权并查看扫描出的工具。无创建权限时联系工作区管理员。无需将连接发布给整个工作区。

### 更多

其他 Agent 在 **MCP 服务** 或 **连接器** 中添加远程服务，按上表填写名称和 URL，选择 Streamable HTTP 与 OAuth。仅支持本地命令或静态密钥的客户端无法按本指南直连，请说明缺少的能力。

## 验证连接

1. 刷新这条连接的工具列表（`tools/list` 或客户端工具面板）。检查授权状态，并确认能看到 `tk_` 工具，例如 `tk_get_categories` 或 `tk_get_shop_performance`。部分客户端会在工具名前加上服务名。
2. 授权有效且工具可见时，报告连接名称、实际可见的工具数量或示例。验证无需店铺 ID，也不调用业务工具。
3. 如果只保存了配置、仍待授权或看不到工具，说明停在哪一步和下一步操作。客户端不展示工具列表时，明确说明工具发现尚未验证。
