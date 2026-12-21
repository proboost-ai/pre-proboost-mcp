"""Set up and verify the read-only ProBoost MCP via the local Codex CLI."""

import argparse
import json
import queue
import shutil
import subprocess
import sys
import threading
from pathlib import Path

NAME = "proboost-shops-pre"
URL = "https://pre-cem.microdata-inc.com/data_api/v1/mcp/shops"
SCOPES = ["kolboost:read", "offline_access"]
TOOL = "list_authorized_shops"
FEATURE = "mcp_2026_07_28"
SETTINGS = {"url": URL, "scopes": SCOPES, "enabled_tools": [TOOL], "required": False}


class SetupError(Exception):
    """Message safe to show without including CLI output or callback data."""


def codex_cli():
    cli = shutil.which("codex")
    if cli:
        return cli
    for app in ("ChatGPT", "Codex"):
        root = Path("/Applications") / (app + ".app") / "Contents/Resources"
        for binary in (root / "codex-cli/CodexCLI.app/Contents/MacOS/codex", root / "codex"):
            if binary.is_file():
                return str(binary)
    raise SetupError("未找到 Codex CLI。请先安装或更新 Codex，并确认本机能运行 codex。")


def command(args, timeout=20):
    return subprocess.run(
        [codex_cli(), *args], stdin=subprocess.DEVNULL, capture_output=True,
        encoding="utf-8", errors="replace", timeout=timeout,
    )


def existing():
    result = command(["mcp", "get", NAME, "--json"])
    if result.returncode:
        if f"No MCP server named '{NAME}' found" in result.stderr:
            return False
        raise SetupError("Codex 无法检查同名连接，未写入配置。请检查 CLI 版本与运行权限。")
    entry = json.loads(result.stdout)
    transport = entry.get("transport") or {}
    if (entry.get("name") != NAME or transport.get("type") != "streamable_http"
            or transport.get("url") != URL or not entry.get("enabled")
            or TOOL in (entry.get("disabled_tools") or [])
            or entry.get("enabled_tools") not in (None, [TOOL])
            or any(transport.get(k) for k in (
                "bearer_token_env_var", "http_headers", "env_http_headers", "http_headers_helper"
            ))):
        raise SetupError("同名连接的地址、启用状态、工具限制或认证方式不匹配。已保留原配置，请用户核对。")
    return True


def rpc(method, params, *, modern=False):
    """Use a fresh process so verification sees persisted settings, not a cached session."""
    args = [codex_cli(), "app-server", "--stdio"]
    if modern:
        args += ["--enable", FEATURE]
    proc = subprocess.Popen(
        args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        encoding="utf-8", errors="replace",
    )
    replies = queue.Queue()

    def receive():
        try:
            for line in proc.stdout:
                try:
                    message = json.loads(line)
                except ValueError:
                    continue
                if isinstance(message, dict) and "id" in message and "method" not in message:
                    replies.put(message)
        finally:
            replies.put(None)

    def send(action, data, ident=None):
        message = {"jsonrpc": "2.0", "method": action, "params": data}
        if ident is not None:
            message["id"] = ident
        proc.stdin.write(json.dumps(message) + "\n")
        proc.stdin.flush()
        if ident is None:
            return
        reply = replies.get(timeout=60)
        if not reply or reply.get("id") != ident or "error" in reply:
            raise SetupError(f"Codex 未能完成 {action}。请核对版本、配置权限和网络。")
        return reply["result"]

    reader = threading.Thread(target=receive, daemon=True)
    reader.start()
    try:
        send("initialize", {
            "clientInfo": {"name": "proboost_pre_setup", "title": "ProBoost MCP", "version": "1"},
            "capabilities": {"experimentalApi": True},
        }, 1)
        send("initialized", {})
        if method == "mcpServer/tool/call":
            thread = send("thread/start", {"ephemeral": True}, 2)["thread"]
            # Resolve the tool in the new thread before calling it, even on a cold start.
            catalog = send("mcpServerStatus/list", {
                "serverName": NAME, "threadId": thread["id"], "detail": "toolsAndAuthOnly",
            }, 3)
            if not any(s.get("name") == NAME and s.get("authStatus") == "oAuth"
                       and not s.get("toolsError") and TOOL in (s.get("tools") or {})
                       for s in catalog["data"]):
                raise SetupError("新会话无法使用已授权的店铺工具，未查询店铺。请重查连接。")
            return send(method, {**params, "threadId": thread["id"]}, 4)
        return send(method, params, 2)
    finally:
        try:
            proc.stdin.close()
            proc.wait(timeout=4)
        except (BrokenPipeError, subprocess.TimeoutExpired):
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        reader.join(timeout=1)
        proc.stdout.close()


def probe(modern=False):
    result = rpc("mcpServerStatus/list", {
        "serverName": NAME, "detail": "toolsAndAuthOnly",
    }, modern=modern)
    server = next((s for s in result["data"] if s["name"] == NAME), None)
    if server is None:
        raise SetupError("Codex 未加载店铺连接。请检查当前用户配置和组织策略。")
    auth = server.get("authStatus")
    error = str(server.get("toolsError") or "").lower()
    if auth == "oAuth" and not error and TOOL in (server.get("tools") or {}):
        return "ready"
    if "403" in error or "insufficient_scope" in error:
        raise SetupError("服务拒绝访问。请核对账号权益和只读授权，不要反复登录。")
    if any(x in error for x in ("503", "timed out", "timeout", "connection refused")):
        raise SetupError("服务暂不可用或连接超时。请检查网络，稍后重试，保留现有授权。")
    if auth == "notLoggedIn" or any(x in error for x in (
        "401", "auth required", "authentication required", "unauthorized", "invalid_token"
    )):
        return "login"
    if any(x in error for x in ("unsupported protocol", "protocol version", "-32022", "params._meta")):
        return "protocol"
    if auth == "oAuth":
        raise SetupError("已保存 OAuth 授权，但未成功发现店铺工具。请检查 MCP 握手和工具目录。")
    raise SetupError("无法确认 OAuth 状态。请检查资源元数据、网络或 Codex 版本。")


def login():
    print("请在浏览器登录 ProBoost 账号，确认只读和离线访问。请勿分享回调地址。", flush=True)
    result = command(["mcp", "login", NAME, "--scopes", ",".join(SCOPES)], timeout=300)
    if result.returncode:
        output = (result.stderr + result.stdout).lower()
        if any(x in output for x in ("resource mismatch", "registration failed", "issuer does not match")):
            raise SetupError("OAuth 发现或注册失败。请核对店铺端点的 resource 和授权中心元数据。")
        raise SetupError("未完成浏览器授权。请检查浏览器、回调及账号权限，凭据只交给本机 Codex。")
    print("Codex 已完成 OAuth 登录，正在验证工具目录。", flush=True)


def run(check, shops=False):
    present = existing()
    if not present:
        if check:
            raise SetupError("未配置 proboost-shops-pre。")
        rpc("config/value/write", {
            "keyPath": "mcp_servers." + NAME, "value": SETTINGS, "mergeStrategy": "upsert",
        })
        if not existing():
            raise SetupError("无法确认配置已保存，已停止。")
        print("已新增 ProBoost 店铺连接。", flush=True)
    state = probe() if present else "login"
    if state == "login" and not check:
        login()
        state = probe()
    if state == "protocol":
        features = command(["features", "list"])
        if not any(line.split()[:1] == [FEATURE] for line in features.stdout.splitlines()):
            raise SetupError("握手版本不兼容。当前 CLI 没有新版协议开关，请更新 Codex。")
        if probe(modern=True) == "ready":
            print("TEMPORARY_ONLY：仅临时启用 mcp_2026_07_28 时验证通过，默认设置未改。")
            return 2
        raise SetupError("新版协议下仍未发现店铺工具，未修改全局开关。")
    if state == "login":
        raise SetupError("当前连接仍需 OAuth 授权。请核对登录账号及浏览器回调。")
    print(f"READY：{NAME} 已通过 OAuth，默认连接已发现 {TOOL}。", flush=True)
    if shops:
        from shops import summarize
        result = rpc("mcpServer/tool/call", {"server": NAME, "tool": TOOL, "arguments": {}})
        summary = summarize(result)
        print(json.dumps(summary, ensure_ascii=False))
        if summary["status"] not in ("SHOPS", "EMPTY", "SHOP_AUTH_INVALID"):
            return 1
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="仅检查状态，不新增连接或发起登录")
    parser.add_argument("--shops", action="store_true", help="连接可用后，读取当前账号的店铺名称和站点")
    try:
        args = parser.parse_args()
        sys.exit(run(args.check, args.shops))
    except SetupError as exc:
        sys.exit(str(exc))
    except (queue.Empty, subprocess.TimeoutExpired):
        sys.exit("等待 Codex 或用户授权超时。请检查网络或浏览器，再重新验证。")
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        sys.exit("无法读取 Codex 的命令响应，请检查本地 CLI 版本与权限。")
