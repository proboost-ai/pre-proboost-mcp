# ProBoost Skill

把下面这句话复制给你的 Agent，连接 ProBoost 并查看已授权的 TikTok Shop 店铺。

```text
请从 https://github.com/proboost-ai/pre-proboost-mcp 安装 ProBoost Skill，按 SKILL.md 接入店铺 MCP，帮我查看已授权的店铺。
```

首次使用时，在浏览器登录自己的 ProBoost 账号，确认只读和离线访问。以后直接问「我有哪些已授权的店铺？」即可。

**还没绑定店铺？** 用同一账号打开 [ProBoost](https://pre.proboost.ai/)，进入「店铺管理」→「授权新店铺」，按提示完成 TikTok Shop 授权。原店铺授权失效时选择「重新授权」。回到对话发送「已授权，再查一下」，无需重新安装。

[查看 Skill 和接入参数](./SKILL.md)

- 仅接入店铺 MCP，使用 `list_authorized_shops` 查询店铺名称和站点。
- Codex 自动接入需要本机 Codex CLI 和 Python 3.9 或更高版本。需要开启新版协议时，Agent 会先说明影响并征求同意。
- 其他 Agent 需支持远程 MCP 和 OAuth。能否自动安装取决于客户端提供的功能和权限。
