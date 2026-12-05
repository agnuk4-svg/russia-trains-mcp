#!/usr/bin/env python3
"""Минимальный клиент russia-trains MCP: полный цикл initialize → tools/call.

Проверка живого сервера без установки MCP-SDK:
    python3 client_test.py [город_откуда] [город_куда] [дата]
"""
import json
import sys
import urllib.request

URL = "https://tiketix.ru/mcp"


def rpc(method, params=None, rid=[0]):
    rid[0] += 1
    body = {"jsonrpc": "2.0", "id": rid[0], "method": method}
    if params is not None:
        body["params"] = params
    req = urllib.request.Request(
        URL, json.dumps(body).encode(),
        {"Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    frm = sys.argv[1] if len(sys.argv) > 1 else "казань"
    to = sys.argv[2] if len(sys.argv) > 2 else "москва"
    date = sys.argv[3] if len(sys.argv) > 3 else None

    init = rpc("initialize", {
        "protocolVersion": "2025-06-18", "capabilities": {},
        "clientInfo": {"name": "client-test", "version": "1.0"}})
    info = init["result"]["serverInfo"]
    print("server:", info["name"], info["version"],
          "| protocol:", init["result"]["protocolVersion"])

    tools = rpc("tools/list")["result"]["tools"]
    print("tools:", [t["name"] for t in tools])

    args = {"from": frm, "to": to}
    if date:
        args["date"] = date
    res = rpc("tools/call", {"name": "search_trains", "arguments": args})
    sc = res["result"].get("structuredContent") or {}
    print("route:", json.dumps(sc.get("route"), ensure_ascii=False),
          "| found:", sc.get("total_found"))
    for t in (sc.get("trains") or [])[:5]:
        print("  %(train)s  %(departure)s→%(arrival)s  %(duration)s  "
              "от %(price_from_rub)s ₽" % t)
    print("buy:", (sc.get("booking") or {}).get("buy_url"))


if __name__ == "__main__":
    main()
