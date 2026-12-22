# 接入 ProBoost TikTok MCP

当用户要求接入 ProBoost 时，请在当前 Agent 中添加以下远程 MCP 服务，协助用户完成 OAuth 授权，然后验证工具列表。无需下载仓库、安装 Skill 或启动本地服务。

| 配置项 | 值 |
| --- | --- |
| 连接名称 | `proboost-tiktok-pre` |
| 传输方式 | Streamable HTTP |
| 服务地址 | `https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok` |
| OAuth 权限 | `kolboost:read`（只读）、`offline_access`（自动续期） |

## 1. 在当前 Agent 中添加连接

先按完整服务地址检查已有连接。相同地址直接复用，后续操作沿用已有名称。已登录时直接验证工具列表。同名连接指向其他地址时，保留原配置并请用户确认新名称。只执行当前客户端对应的步骤。

### Codex

尚未配置时运行以下命令。Codex 自动发现 OAuth 资源，不要额外传 `--oauth-resource`，以免重复发送 `resource`。

```sh
codex mcp add proboost-tiktok-pre --url https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok
```

如果已弹出浏览器，等待授权完成。仅在连接已添加但尚未登录、且没有进行中的授权时运行以下命令。

```sh
codex mcp login proboost-tiktok-pre --scopes kolboost:read,offline_access
```

### Claude Code

尚未配置时运行以下命令，再通过 `/mcp` 选择该连接并按提示授权。

```sh
claude mcp add --transport http --scope user proboost-tiktok-pre https://pre-cem.microdata-inc.com/data_api/v1/mcp/tiktok
```

### 其他 Agent

使用客户端的远程 MCP 管理功能，按上表添加个人连接并启用 OAuth 自动发现。如果无法代为添加，给用户提供服务地址和该客户端的手动设置步骤。

## 2. 完成授权并验证

1. 请用户在浏览器中登录自己的 ProBoost 账号并确认授权。等待浏览器回调，用户取消时停止。不要在对话中索取密码、验证码、回调链接或令牌。
2. 刷新该连接的工具列表（`tools/list`）。确认授权有效且能发现 `tk_` 开头的工具，例如 `tk_get_categories` 或 `tk_get_shop_performance`。安装验证无需店铺 ID，也不调用业务工具。
3. 向用户报告连接名称和实际发现的工具数量。仅保存了配置、仍待授权或尚未列出工具时，明确说明进度和下一步，不宣称已接通。

若授权成功后提示协议版本不兼容，检查客户端对 MCP `2026-07-28` 的支持。若 Codex 仍需实验开关，先说明它会影响其他远程 MCP 的协议协商，征得用户同意后再运行 `codex features enable mcp_2026_07_28` 并重新验证。
