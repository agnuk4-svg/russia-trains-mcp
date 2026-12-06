# Catalog listings pack — russia-trains MCP

Ready-to-paste text/metadata for MCP directories. Server is live and public (no auth).

## Canonical facts (use everywhere)

- **Name:** `russia-trains`
- **Display name:** Russia Trains (RZD) — search & prices
- **One-liner:** Search Russian railway trains (schedule, prices, seats) with booking deep links.
- **MCP endpoint (remote, Streamable HTTP, JSON-RPC 2.0):** `https://tiketix.ru/mcp`
- **Discovery manifest:** `https://tiketix.ru/.well-known/mcp.json`
- **Homepage / booking site:** `https://tiketix.ru`
- **Source / docs repo:** `https://github.com/agnuk4-svg/russia-trains-mcp`
- **Auth:** none (no API key)
- **Transport:** remote HTTP (Streamable HTTP). No local install required.
- **Protocol version:** `2025-06-18` (MCP)
- **Pricing:** free
- **Data source:** real-time RZD schedule & fares via official UFS partner API
- **Operator:** TiketiX (`tiketix.ru`)

### Tool

| tool | what it does |
|---|---|
| `search_trains` | Search trains between two Russian cities for a date. Returns train numbers, departure/arrival, duration, car classes with RUB prices & free-seat counts, sorted by price, plus a `buy_url` per train (opens seat map for that train) and a route `booking.buy_url`. |

**Input:** `from` (string, required), `to` (string, required), `date` (`YYYY-MM-DD`, optional, defaults to tomorrow). City names: Russian or slug, case/inflection tolerant (`спб`, `из Казани`).

### Connect config (JSON)

```json
{
  "mcpServers": {
    "russia-trains": { "url": "https://tiketix.ru/mcp" }
  }
}
```

### Verification command

```bash
curl -s -X POST https://tiketix.ru/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_trains","arguments":{"from":"санкт-петербург","to":"сочи","date":"2026-12-21"}}}'
```

---

## Copy blocks

### Short description (≤140 chars)
Search Russian railway (RZD) trains: schedule, prices, free seats, car schemes + booking deep links. Any city. Remote MCP, no auth.

### Medium description (catalog card)
Live MCP server for Russian railways (RZD). Search trains between any two Russian cities by date and get real-time schedule, car classes, RUB prices, free-seat counts, and a per-train buy link that opens the exact train's seat map. Remote Streamable HTTP, free, no API key.

### Long description
russia-trains is a live, read-only MCP server for Russian railway travel (RZD). Give it a departure city, an arrival city, and a date — it returns real-time trains sorted by price: train number, departure/arrival times, duration, car classes with RUB fares and free-seat counts.

Every result includes a `buy_url` deep link that opens the booking page with that train's seat map already expanded, so an agent can take a user from "find me a train" to "pick a seat" in one step. Booking and payment happen on TiketiX (official RZD/UFS checkout); the server never handles payments or personal data.

- Any Russian city (Russian name or UFS slug), case- and inflection-tolerant ("спб", "из Казани")
- Remote MCP (Streamable HTTP, JSON-RPC 2.0) at `https://tiketix.ru/mcp` — no install, no API key
- Discovery: `https://tiketix.ru/.well-known/mcp.json`
- Open-source client/schema: https://github.com/agnuk4-svg/russia-trains-mcp

### Tags / keywords
`travel`, `transportation`, `railway`, `trains`, `russia`, `rzd`, `tickets`, `booking`, `search`, `prices`, `real-time`, `remote`, `no-auth`

### Category
Travel / Transportation (secondary: Search)

---

## Per-directory notes

### mcp.so (https://mcp.so/submit)
- **Type:** MCP Server (remote/hosted)
- **Name:** `russia-trains`
- **URL:** `https://tiketix.ru/mcp`
- **GitHub:** `https://github.com/agnuk4-svg/russia-trains-mcp`
- **Description:** use the *Medium description* above.
- **How to use / config:** paste the JSON connect config.
- **Notes for reviewer:** public remote endpoint, no auth; verify with the curl above (returns real trains). Not a scraper demo — backed by official UFS partner API.

### Smithery (https://smithery.ai)
- Smithery indexes MCP servers; remote HTTP servers are listed by their endpoint. Submit via their "Add server" / publish flow (GitHub-linked).
- **Name:** `russia-trains`
- **Remote URL:** `https://tiketix.ru/mcp`
- **Description:** medium description.
- **Repo:** `https://github.com/agnuk4-svg/russia-trains-mcp` (contains `schema.json` + working `client_test.py`).
- **Config needed from user:** none.
- If Smithery asks for a local/server package config: this is a *hosted remote* server (no npx/docker package) — list it as a remote URL endpoint.

### PulseMCP (https://www.pulsemcp.com/submit)
- **Status (checked 2026-12-06): new server submissions and listing changes are PAUSED** while they rework ingestion. Re-submit when the banner is lifted.
- When open, use: name `russia-trains (TiketiX)`, URL `https://tiketix.ru/mcp`, repo `https://github.com/agnuk4-svg/russia-trains-mcp`, category Travel/Transportation, short description, and the curl verification.

### Official MCP Registry (bonus, worth doing)
- Repo: https://github.com/modelcontextprotocol/registry (community registry / `mcp-publisher`).
- Good fit because the server is public, remote, no-auth. Use the same name/description/endpoint; point `repository` at the GitHub repo.

### GitHub repo "About" (set on github.com)
- **Description:** Live MCP server for Russian railway (RZD) train search — schedule, prices, seats + booking deep links. Remote, no auth.
- **Website:** `https://tiketix.ru/mcp`
- **Topics:** `mcp`, `mcp-server`, `model-context-protocol`, `railway`, `rzd`, `russia`, `travel`, `tickets`, `trains`, `json-rpc`

---

## Suggested submission note (short, for "notes to reviewer" fields)

> Public, read-only remote MCP server (Streamable HTTP, no auth, no user data collected). Tool `search_trains` returns real-time Russian railway trains with prices/free seats and a per-train booking deep link. Backed by the official UFS partner API; booking/payment happens on TiketiX. Verifiable with: `curl -s -X POST https://tiketix.ru/mcp -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_trains","arguments":{"from":"москва","to":"казань"}}}'`


**Tools:** `search_trains` (schedule/prices/seats + buy links), `get_car_scheme` (wagon layout / free place numbers).
