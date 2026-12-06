#!/usr/bin/env python3
"""Minimal russia-trains MCP client: initialize -> tools/list -> tools/call.

No MCP SDK required. Works on stock Python 3.

Usage:
    python3 client_test.py
    python3 client_test.py "санкт-петербург" "сочи" 2026-12-21
    python3 client_test.py --from "санкт-петербург" --to "сочи" --date 2026-12-21
    python3 client_test.py --from спб --to сочи --json
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

URL = "https://tiketix.ru/mcp"
PROTOCOL = "2025-06-18"


class MCPError(RuntimeError):
    pass


def rpc(url: str, method: str, params=None, rid: int = 1, timeout: int = 30):
    body = {"jsonrpc": "2.0", "id": rid, "method": method}
    if params is not None:
        body["params"] = params
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "russia-trains-client-test/1.1",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        raise MCPError(f"HTTP {e.code} {e.reason}: {detail[:300]}") from e
    except urllib.error.URLError as e:
        raise MCPError(f"network error: {e.reason}") from e
    try:
        msg = json.loads(raw.decode("utf-8"))
    except Exception as e:
        raise MCPError(f"not JSON: {raw[:200]!r}") from e
    if "error" in msg:
        err = msg["error"] or {}
        raise MCPError(f"RPC {err.get('code')}: {err.get('message')}")
    return msg.get("result")


def parse_args(argv: list[str]):
    # Support both: positional [from to date] and --from/--to/--date flags.
    p = argparse.ArgumentParser(
        prog="client_test.py",
        description="Search Russian trains via the russia-trains MCP server.",
    )
    p.add_argument("pos_from", nargs="?", help="departure city (positional)")
    p.add_argument("pos_to", nargs="?", help="arrival city (positional)")
    p.add_argument("pos_date", nargs="?", help="date YYYY-MM-DD (positional)")
    p.add_argument("--from", dest="frm", help="departure city (Russian or slug)")
    p.add_argument("--to", dest="to", help="arrival city (Russian or slug)")
    p.add_argument("--date", dest="date", help="travel date YYYY-MM-DD (default: tomorrow on server)")
    p.add_argument("--url", default=URL, help=f"MCP endpoint (default: {URL})")
    p.add_argument("--json", action="store_true", help="print raw structured result as JSON")
    p.add_argument("--limit", type=int, default=10, help="max trains to print (default: 10)")
    a = p.parse_args(argv)

    frm = a.frm or a.pos_from or "казань"
    to = a.to or a.pos_to or "москва"
    date = a.date or a.pos_date
    return a.url, frm, to, date, a.json, max(1, a.limit)


def main(argv: list[str]) -> int:
    url, frm, to, date, as_json, limit = parse_args(argv)

    init = rpc(url, "initialize", {
        "protocolVersion": PROTOCOL,
        "capabilities": {},
        "clientInfo": {"name": "russia-trains-client-test", "version": "1.1"},
    }, rid=1)
    info = (init or {}).get("serverInfo") or {}
    print(f"server: {info.get('name','?')} {info.get('version','?')} | protocol: {(init or {}).get('protocolVersion','?')}")

    tools = (rpc(url, "tools/list", {}, rid=2) or {}).get("tools") or []
    names = [t.get("name") for t in tools]
    print(f"tools: {names}")
    if "search_trains" not in names:
        raise MCPError("search_trains tool not advertised by server")

    args = {"from": frm, "to": to}
    if date:
        args["date"] = date
    res = rpc(url, "tools/call", {"name": "search_trains", "arguments": args}, rid=3) or {}

    if res.get("isError"):
        # Server-side tool error: surface the text payload.
        texts = [c.get("text", "") for c in (res.get("content") or []) if c.get("type") == "text"]
        msg = "\n".join(t for t in texts if t).strip() or "tool returned isError"
        raise MCPError(msg)

    sc = res.get("structuredContent") or {}
    if as_json:
        print(json.dumps(sc, ensure_ascii=False, indent=2))
        return 0

    route = sc.get("route") or {}
    route_label = f"{route.get('from', frm)} → {route.get('to', to)}"
    when = route.get("date") or date or "tomorrow"
    total = sc.get("total_found")
    print(f"route: {route_label} | date: {when} | found: {total}")

    trains = sc.get("trains") or []
    if not trains:
        print("no trains returned")
    for t in trains[:limit]:
        price = t.get("price_from_rub")
        price_s = f"from {price} ₽" if price is not None else "price n/a"
        print(f"  {t.get('train','?'):>6}  {t.get('departure','?')}→{t.get('arrival','?')}  {t.get('duration','?'):>14}  {price_s}")
        buy = t.get("buy_url")
        if buy:
            print(f"         {buy}")

    booking = (sc.get("booking") or {}).get("buy_url")
    if booking:
        print(f"booking: {booking}")
    note = (sc.get("booking") or {}).get("note")
    if note:
        print(f"note: {note}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except MCPError as e:
        print(f"error: {e}", file=sys.stderr)
        raise SystemExit(2)
    except KeyboardInterrupt:
        raise SystemExit(130)
