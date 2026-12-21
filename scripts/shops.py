"""Project the shop list onto the fields needed by the ProBoost skill."""

import json

SITE = "https://pre.proboost.ai/"
ERRORS = {
    "BIZ_SHOP_AUTH_INVALID": "SHOP_AUTH_INVALID",
    "BIZ_OAUTH_UNAUTHORIZED": "LOGIN_REQUIRED",
    "BIZ_OAUTH_ENTITLEMENT_EXPIRED": "ENTITLEMENT_EXPIRED",
    "BIZ_OAUTH_INSUFFICIENT_SCOPE": "INSUFFICIENT_SCOPE",
    "SYS_AUTH_UNAVAILABLE": "UNAVAILABLE",
}


def payload(result):
    if isinstance(result.get("structuredContent"), dict):
        return result["structuredContent"]
    texts = [block.get("text") for block in result.get("content", [])
             if isinstance(block, dict) and block.get("type") == "text"]
    if len(texts) == 1 and isinstance(texts[0], str):
        try:
            value = json.loads(texts[0])
        except ValueError:
            return {}
        if isinstance(value, dict):
            return value
    return {}


def summarize(result):
    body = payload(result)
    code = str(body.get("code", ""))
    if code == "BIZ_SHOP_AUTH_INVALID":
        return {"status": "SHOP_AUTH_INVALID", "website": SITE}
    if code in ERRORS:
        return {"status": ERRORS[code]}
    if result.get("isError") or body.get("success") is not True:
        return {"status": "QUERY_FAILED"}
    data = body.get("data")
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, list):
        return {"status": "UNKNOWN_RESPONSE"}
    if not items:
        return {"status": "EMPTY", "website": SITE}
    shops = []
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("shopName"), str):
            return {"status": "UNKNOWN_RESPONSE"}
        name = item["shopName"].strip()
        if not name:
            return {"status": "UNKNOWN_RESPONSE"}
        country = item.get("country")
        shops.append({"name": name, "country": country if isinstance(country, str) else ""})
    return {"status": "SHOPS", "shops": shops}
