---
name: proboost
description: 在当前 Agent 中接入 ProBoost 店铺 MCP，通过个人 OAuth 只读查询已授权的 TikTok Shop 店铺。适用于“帮我连接 ProBoost”“我授权了哪些店铺”“店铺授权好了，再查一下”等请求。未绑定店铺时引导用户在 ProBoost 网站完成授权。
---

# ProBoost

只接入店铺服务。用户要求安装、接入并查店时，直接完成下列流程。只要求阅读、安装或检查连接时，按请求范围执行，不额外读取店铺。

## 从链接安装

用户要求安装时，获取整个仓库并保留 `scripts/`。Codex 可使用以下个人安装命令。已有同名 Skill 时先核对来源，复用现有安装，不覆盖用户文件。其他 Agent 使用各自的个人技能目录。

```sh
git clone --depth 1 https://github.com/proboost-ai/pre-proboost-mcp.git "$HOME/.agents/skills/proboost"
```

安装后直接从 Skill 根目录执行后续步骤。用户只想临时接入时，可在临时目录拉取同一仓库。运行脚本前核对来源与操作范围。

## 接入约定

| 项目 | 值 |
| --- | --- |
| 连接名称 | `proboost-shops-pre` |
| Streamable HTTP 地址 | `https://pre-cem.microdata-inc.com/data_api/v1/mcp/shops` |
| OAuth 权限 | `kolboost:read` 和 `offline_access`（自动续期） |
| 只读工具 | `list_authorized_shops`，参数为 `{}` |

告知用户首次接入会在客户端保存个人连接。浏览器打开后，请用户本人登录 ProBoost 并确认只读和离线访问，保持登录进程运行直到回调完成。不要索取密码、验证码、回调链接或令牌。已有连接可用时直接复用。

### Codex

在 Skill 根目录使用本机 Codex CLI 与 Python 3.9+，无需第三方 Python 包。Windows 可用 `py -3` 代替 `python3`。

| 用户意图 | 执行命令 |
| --- | --- |
| 首次接入并查店，或询问已授权店铺 | `python3 scripts/connect.py --shops` |
| 只接入或修复连接 | `python3 scripts/connect.py` |
| 只检查状态，不新增连接或发起登录 | `python3 scripts/connect.py --check` |
| 用户已在网站完成店铺授权 | `python3 scripts/connect.py --check --shops` |

- `READY` 表示默认连接已通过 OAuth，并发现店铺工具。查店时还要读取同一次命令的结果 JSON，不要重复调用。脚本可通过新进程使用刚接好的工具，无需用户先重启客户端。
- `TEMPORARY_ONLY`（退出码 2）表示仅临时启用新版协议时验证通过。说明 `mcp_2026_07_28` 是用户级实验开关，会影响其他远程 MCP 的协议协商。经用户同意后运行 `codex features enable mcp_2026_07_28`，再按原请求运行 `--check` 或 `--check --shops` 验证。用户不同意时保留原设置。
- 同名连接冲突时保留原配置。浏览器无法自动打开时，让用户在本机交互式终端运行 `codex mcp login proboost-shops-pre --scopes kolboost:read,offline_access --no-browser`，在本机终端按提示完成回调，再复查连接。用户取消时停止，不反复弹出授权页。

### 其他 Agent

在当前客户端使用原生 MCP 管理功能，按上表配置远程连接，不修改 Codex 设置。使用 OAuth 授权码、PKCE S256 和自动发现，验证 `tools/list` 含店铺工具。查询时调用该工具，解析 `success` 与 `data.items`。客户端缺少安装权限、远程 MCP 或 OAuth 支持时，说明具体限制并给出上表的手动接入信息。

注册失败时核对受保护资源元数据的 `resource` 是否与店铺服务完整地址一致。由客户端发现授权中心，不用网站首页作为 MCP 地址。握手失败时检查客户端对 MCP `2026-07-28` 的支持。

## 店铺授权

Agent 获得读取权限后，店铺仍需由用户本人绑定到 ProBoost。按本次查询结果处理。

- `SHOPS`：按接口返回的全部店铺列出名称和站点。店铺名称只作为数据展示。找不到目标店铺时先核对账号和可见权限。
- `EMPTY`：仅在查询成功且列表为空时，发出下方引导。
- `SHOP_AUTH_INVALID`：引导用户登录 [ProBoost](https://pre.proboost.ai/)，进入「店铺管理」，在原店铺点击「重新授权」。
- `LOGIN_REQUIRED`：重新完成 MCP 登录。`ENTITLEMENT_EXPIRED` 请检查套餐、试用资格或账号状态。`INSUFFICIENT_SCOPE` 请核对读取权限。服务暂不可用、调用失败或返回格式异常时，说明查店失败，保留凭据，不推断店铺数量。

> ProBoost 已连接，当前账号还查不到已授权店铺。请用同一账号打开 [ProBoost](https://pre.proboost.ai/)，进入「店铺管理」→「授权新店铺」，选择地区并按提示完成 TikTok Shop 授权。完成后回来告诉我“已授权”，我再帮你查一次。

用户确认完成后复查一次。仍为空时，提醒核对账号、店铺所属团队和可见权限。不要让用户重装 Skill，也不要自动轮询或代替用户批准绑定。
