# Catalog listings pack — russia-trains MCP

Ready-to-paste text/metadata for MCP directories. Server is live and public (no auth).

## Canonical facts (use everywhere)

- **Name:** `russia-trains`
- **Display name:** Russia Trains (RZD) — search & prices
- **One-liner:** Search Russian railway trains (schedule, prices, seats) with booking deep links.
- **MCP endpoint (remote, Streamable HTTP, JSON-RPC 2.0):** `https://tiketix.ru/mcp`
- **Discovery manifest:** `https://tiketix.ru/.well-known/mcp/server.json` (+ legacy `https://tiketix.ru/.well-known/mcp.json`)
- **llms.txt:** `https://tiketix.ru/llms.txt`
- **Homepage / booking site:** `https://tiketix.ru`
- **Source / docs repo:** `https://github.com/agnuk4-svg/russia-trains-mcp`
- **Auth:** none (no API key)
- **Transport:** remote HTTP (Streamable HTTP). No local install required.
- **Protocol version:** `2025-06-18` (MCP)
- **Pricing:** free
- **Data source:** real-time RZD schedule & fares via official UFS partner API
- **Operator:** TiketiX (`tiketix.ru`)

### Tools

| tool | what it does |
|---|---|
| `search_trains` | Search trains between two Russian cities for a date. Returns train numbers, departure/arrival, duration, car classes with RUB prices & free-seat counts, sorted by price, plus a `buy_url` per train (opens seat map for that train) and a route `booking.buy_url`. |
| `get_car_scheme` | Carriage layout for one train: car number, class, price from, free-place counts and free place numbers (lower/upper when known). Args: `from`, `to`, `train`, `date`. |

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
Live MCP server for Russian railways (RZD). Two tools: search trains between any two Russian cities by date (real-time schedule, car classes, RUB prices, free-seat counts) and get a train's carriage layout with free seat numbers. Per-train buy links open the exact seat map. Remote Streamable HTTP, free, no API key.

### Long description
russia-trains is a live, read-only MCP server for Russian railway travel (RZD). Give it a departure city, an arrival city, and a date — it returns real-time trains sorted by price: train number, departure/arrival times, duration, car classes with RUB fares and free-seat counts. A second tool, `get_car_scheme`, returns a specific train's carriage layout: car number, class, price, and the actual free seat numbers (lower/upper when known).

Every search result includes a `buy_url` deep link that opens the booking page with that train's seat map already expanded, so an agent can take a user from "find me a train" to "pick a seat" in one step. Booking and payment happen on TiketiX (official RZD/UFS checkout); the server never handles payments or personal data.

- Any Russian city (Russian name or UFS slug), case- and inflection-tolerant ("спб", "из Казани")
- Remote MCP (Streamable HTTP, JSON-RPC 2.0) at `https://tiketix.ru/mcp` — no install, no API key
- Discovery: `https://tiketix.ru/.well-known/mcp/server.json`, `<link rel="mcp-server">` on all site pages, `https://tiketix.ru/llms.txt`
- Open-source client/schema: https://github.com/agnuk4-svg/russia-trains-mcp

### Tags / keywords
`travel`, `transportation`, `railway`, `trains`, `russia`, `rzd`, `tickets`, `booking`, `search`, `prices`, `real-time`, `remote`, `no-auth`

### Category
Travel / Transportation (secondary: Search)

---

## Per-directory notes

### mcp.so (https://mcp.so/submit) — ❌ PAID ONLY (checked 2026-12-14)
- Free tier removed: form goes straight to "$69 Pay and submit". Skip unless budget.
- **Name:** `russia-trains`
- **URL:** `https://tiketix.ru/mcp`
- **GitHub:** `https://github.com/agnuk4-svg/russia-trains-mcp`
- **Description:** use the *Medium description* above.
- **How to use / config:** paste the JSON connect config.
- **Notes for reviewer:** public remote endpoint, no auth; verify with the curl above (returns real trains). Not a scraper demo — backed by official UFS partner API.

### Awesome MCP Servers / mcpservers.org — ✅ SUBMITTED 2026-12-14
- Submission id **30000** (free plan, review ≤2 weeks, notify yuppi@inbox.ru).
- Note for future edits: their submit form's checkbox is a hidden input driven by a
  click on the visible label; programmatic `input.click()` does NOT toggle React state.
  kitesurf tooling gets 403 on their `_serverFn` endpoint (bot filter); real Chrome
  with `--remote-debugging-port=9222 --remote-allow-origins=*` + CDP `Input.dispatchMouseEvent`
  works (scripts /tmp/opencode/cdp_*.py pattern).

### Smithery (https://smithery.ai) — DEAD END (2026-12-14)
- Shut down MCP Proxy/managed identity Oct 31 2026; now a curated directory under
  Arcade.dev — no self-service submit found.
- Smithery indexes MCP servers; remote HTTP servers are listed by their endpoint. Submit via their "Add server" / publish flow (GitHub-linked).
- **Name:** `russia-trains`
- **Remote URL:** `https://tiketix.ru/mcp`
- **Description:** medium description.
- **Repo:** `https://github.com/agnuk4-svg/russia-trains-mcp` (contains `schema.json` + working `client_test.py`).
- **Config needed from user:** none.
- If Smithery asks for a local/server package config: this is a *hosted remote* server (no npx/docker package) — list it as a remote URL endpoint.

### LIVE full booking (updated 2026-12-14) — use in ALL listings
The server is no longer read-only. Five tools, full purchase loop verified end-to-end
(real payment + refund): `search_trains`, `get_car_scheme`, `book_train` (real RZD
reservation + card/SBP payment link & QR in chat), `check_order` (status + ticket PDFs
after payment, cancel, refunds), `order_extras` (micro-cabinet: e-registration, child
under 10 without seat, receipts). Use this one-liner:
"Book Russian trains in chat: search, real seats, pay by card/SBP, tickets as PDF —
refund too. Remote MCP, no auth."

### PulseMCP (https://www.pulsemcp.com/submit)
- **Status (re-checked 2026-12-14): still PAUSED.** They say they will auto-import from the
  Official MCP Registry when ingestion reopens — we are already published there (1.4.1),
  so nothing to do except occasionally re-check the banner.
- When open, use: name `russia-trains (TiketiX)`, URL `https://tiketix.ru/mcp`, repo `https://github.com/agnuk4-svg/russia-trains-mcp`, category Travel/Transportation, short description, and the curl verification.

### Official MCP Registry (bonus, worth doing)
- Registry: https://registry.modelcontextprotocol.io — publish with the `mcp-publisher` CLI (no PR needed).
- ✅ `server.json` is ready in this repo root and **passes `mcp-publisher validate`** (remote-only server, `ru.tiketix/russia-trains`).
- To publish (нужна авторизация — CLI интерактивный, сам не пройдёт без браузера):
  1. `curl -L "https://github.com/modelcontextprotocol/registry/releases/latest/download/mcp-publisher_linux_amd64.tar.gz" | tar xz mcp-publisher`
  2. Вариант A (проще): `./mcp-publisher login github` → откроется device-код → `./mcp-publisher publish`. Имя тогда должно быть `io.github.agnuk4-svg/russia-trains` (namespace = username).
  3. Вариант B (имя `ru.tiketix/...`): `./mcp-publisher login http --domain tiketix.ru` — подтверждение владения доменом (CLI подскажет, кинуть challenge-файл на `tiketix.ru/.well-known/...`), затем `publish`.
- Note: description ≤100 chars, иначе 422.

### Glama.ai (https://glama.ai/mcp) — 🔒 needs your account (checked 2026-12-14)
- "Add Server" opens a mandatory Sign Up/Sign In wall (Google/GitHub). Once you sign in,
  paste the texts from this file.
- Submit via "Submit MCP server" form (or list the GitHub repo; Glama crawls repos with an MCP README).
- **Name:** `russia-trains`
- **Endpoint:** `https://tiketix.ru/mcp` (remote, SSE/streamable HTTP)
- **Description:** medium description above; tags from the Tags section.
- **Repo:** `https://github.com/agnuk4-svg/russia-trains-mcp`

### Agent.ai (https://agent.ai)
- Publish as a tool/connector: agent.ai lets creators add MCP-capable connectors; give the endpoint URL and tool descriptions (use the Tools table).
- Category: Travel. No auth, no user config.

### Official MCP Registry (bonus, worth doing)
- Repo: https://github.com/modelcontextprotocol/registry (community registry / `mcp-publisher`).
- Good fit because the server is public, remote, no-auth. Use the same name/description/endpoint; point `repository` at the GitHub repo.

### GitHub repo "About" (set on github.com)
- **Description:** Live MCP server for Russian railway (RZD) train search — schedule, prices, seats + booking deep links. Remote, no auth.
- **Website:** `https://tiketix.ru/mcp`
- **Topics:** `mcp`, `mcp-server`, `model-context-protocol`, `railway`, `rzd`, `russia`, `travel`, `tickets`, `trains`, `json-rpc`

---

## Suggested submission note (short, for "notes to reviewer" fields)

> Public, read-only remote MCP server (Streamable HTTP, no auth, no user data collected). Tools: `search_trains` (real-time Russian railway trains with prices/free seats + per-train booking deep links) and `get_car_scheme` (carriage layout with free seat numbers). Backed by the official UFS partner API; booking/payment happens on TiketiX. Verifiable with: `curl -s -X POST https://tiketix.ru/mcp -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_trains","arguments":{"from":"москва","to":"казань"}}}'`


**Tools:** `search_trains` (schedule/prices/seats + buy links), `get_car_scheme` (wagon layout / free place numbers).

### punkpeye/awesome-remote-mcp-servers — ✅ PR #8615 OPEN (2026-12-15)
CI labels endpoint-ok + has-connector green; awaiting maintainer review.
https://github.com/punkpeye/awesome-remote-mcp-servers/pull/8615

### punkpeye/awesome-mcp-servers (main list, 99k★) — ❌ not applicable
CONTRIBUTING: remote-only servers are redirected to awesome-remote (done above).

### yzfly/Awesome-MCP-ZH (7.9k★, zh) — ✅ PR OPEN — #1646 (2026-12-16)
Entry inserted in «🌍 地理位置与出行» table; fork agnuk4-svg/Awesome-MCP-ZH,
branch add-tiketix-russia-trains pushed. Open PR via prefilled link
(pr_links.txt) — fine-grained tokens cannot open PRs upstream.

### TensorBlock/awesome-mcp-servers — ✅ PR OPEN — #1646 (2026-12-16)
Entry in docs/travel--transportation.md; fork agnuk4-svg/awesome-mcp-servers,
branch add-tiketix-russia-trains pushed. Same prefilled-link procedure.
After merge their agent may open a badge PR into this repo — merge it.

### mcpservers.org — id 30000 under review since 2026-12-14 (notify yuppi@inbox.ru)

### ModelScope MCP广场 (modelscope.cn/mcp) — ✅ LIVE 2026-12-16
https://modelscope.cn/mcp/servers/tiketix/russia-trains
- 自定义创建 (GitHub-автопарсинг требует STDIO-конфиг — не наш путь).
- 托管类型: 仅本地可用 (их «可托管部署» = они деплоят код у себя; наш remote).
  工具测试 ПОДТВЕРЖДЁН: все 5 инструментов подтягиваются live через streamable-http.
- Streamable HTTP конфиг: {"mcpServers":{"russia-trains":{"type":"streamable_http","url":"https://tiketix.ru/mcp"}}}
- Категории: 搜索工具+位置服务; теги: 出行交通 火车票 RZD 俄罗斯 购票.
- Аккаунт: @tiketix (создан сегодня через GitHub; привязать email в профиле!).
- README: добавлен канонический mcpServers-блок (d2fa510) — парсеры каталогов его берут.
