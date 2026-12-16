# russia-trains — MCP server for Russian railway tickets
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-agnuk4-svg-russia-trains-mcp-389bd5e6/badge.svg)](https://www.tensorblock.co/mcp/servers/github-agnuk4-svg-russia-trains-mcp-389bd5e6)


**Live remote MCP server** that lets AI agents search Russian trains and **buy real tickets**: schedule, prices, car classes, free-seat counts, seat maps — booking and payment (card + SBP QR) end-to-end via [TiketiX](https://tiketix.ru) and the official RZD/UFS partner rails.

- **MCP endpoint:** `https://tiketix.ru/mcp` (Streamable HTTP, JSON-RPC, no auth, no API key)
- **Discovery manifest:** `https://tiketix.ru/.well-known/mcp/server.json` (MCP server-discovery spec) and `https://tiketix.ru/.well-known/mcp.json` (legacy form)
- **HTML hint:** every page on tiketix.ru carries `<link rel="mcp-server" href="https://tiketix.ru/.well-known/mcp/server.json">`
- **Data:** real-time RZD schedule & tariffs via the official UFS partner API
- **Official MCP Registry:** [`ru.tiketix/russia-trains`](https://registry.modelcontextprotocol.io/v0/servers?search=tiketix) (registry entry `1.4.1`, domain-verified)
- **Try it online:** open our [Glama connector](https://glama.ai/mcp/connectors/ru.tiketix/russia-trains) and hit **Inspect**, or paste `https://tiketix.ru/mcp` into [MCP Inspector](https://glama.ai/mcp/inspector) — no install, no auth

### Where to find us

| Directory | Status |
|---|---|
| Official MCP Registry (`registry.modelcontextprotocol.io`, feeds GitHub MCP Registry) | ✅ live, `ru.tiketix/russia-trains` |
| [Glama connector](https://glama.ai/mcp/connectors/ru.tiketix/russia-trains) | ✅ live & ownership-verified |
| [mcpservers.org](https://mcpservers.org) | submitted, under review |

### Try before you install

[![Russia Trains MCP connector](https://glama.ai/mcp/connectors/ru.tiketix/russia-trains/badges/score.svg)](https://glama.ai/mcp/connectors/ru.tiketix/russia-trains)

Open our [Glama connector listing](https://glama.ai/mcp/connectors/ru.tiketix/russia-trains) to browse all five tools, check the independent quality score and endpoint health, and **test the server online with [MCP Inspector](https://glama.ai/mcp/inspector)** — paste `https://tiketix.ru/mcp`, no install, no auth.

## Tools

1. `search_trains` — расписание/цены/свободные места + `buy_url`
2. `get_car_scheme` — схема вагонов одного поезда (номера свободных/нижних мест)
3. `book_train` — **реальное бронирование**: резервирует места, возвращает `order_id`, сумму, `payment_url` и QR СБП (ASCII) прямо в ответе
4. `check_order` — статус оплаты, маршрут, PDF-билеты после оплаты; `action=cancel` — отмена брони; `qr=true` — свежий QR СБП; `action=refund_info`/`refund` — возврат оплаченного билета
5. `order_extras` — микрокабинет: `info` (бланки + чеки PDF), `electronic_registration` on/off (посадка по паспорту), `baby_add`/`baby_cancel` (ребёнок до 5 лет без места, бесплатно)


### `search_trains`

| arg | type | required | description |
|-----|------|----------|-------------|
| `from` | string | yes | departure city — Russian name or UFS slug (`Москва` / `moskva`, «из Казани») |
| `to` | string | yes | arrival city — Russian name or UFS slug |
| `date` | string | no | `YYYY-MM-DD` — defaults to tomorrow on the server |

Returns trains sorted by price. Example response (`structuredContent`):

```json
{
  "route": {"from": "Санкт-Петербург", "to": "Сочи", "date": "2026-12-21"},
  "total_found": 2,
  "trains": [{
    "train": "099А",
    "departure": "16:31",
    "arrival": "20:21",
    "duration": "2 д 03 ч 50 м",
    "price_from_rub": 5049,
    "buy_url": "https://tiketix.ru/poezda/sankt-peterburg/sochi/?date=21.12.2026&utm_source=mcp&train=099%D0%90",
    "cars": [
      {"car_no": 0, "class": "2С", "price_rub": 5049, "free_seats": 49}
    ]
  }],
  "booking": {
    "buy_url": "https://tiketix.ru/poezda/sankt-peterburg/sochi/?date=21.12.2026&utm_source=mcp",
    "note": "Show buy_url to the user. Booking and payment are completed by the user on the TiketiX website."
  }
}
```

Each train's `buy_url` opens the booking page with **that train's seat map
already expanded** (`&train=` deep link) — one click from the answer to
choosing seats. The route-level `booking.buy_url` shows all trains.

Any station in the UFS network works — **14 900+ stations**, resolved natively. Pass a Russian name (case/inflection tolerant: «из Казани», «в Сочи», «спб»), an English transliteration (`Tolyatti`, `Ussuriysk`, `Khimki` — we use the same transliteration table as RZD/UFS), or a UFS slug (`moskva`, `sankt-peterburg`). Names are also accepted in German (Moskau), French (Moscou), Spanish/Portuguese (Moscova), Turkish (Moskova), Japanese (モスクワ), Chinese (莫斯科), Korean (모스크바). Stations without direct service get a clear error naming both endpoints.

### `book_train`

| arg | type | required | description |
|-----|------|----------|-------------|
| `from` / `to` | string | yes | cities, same as `search_trains` |
| `train` | string | yes | train number from `search_trains`, e.g. `057М` |
| `date` | string | no | `YYYY-MM-DD` |
| `car_number` | integer | yes | carriage from `get_car_scheme` |
| `place_numbers` | string[] | yes | seats to reserve, e.g. `["11","12"]` |
| `passengers` | object[] | yes | 1:1 with places: name, `gender`, `birthday`, `doc_type` (`rf_passport`), `doc_number`, optional `tariff` (`adult`/`child`/`baby`) |
| `contact` | object | yes | `{phone: "+7…", email}` |

Multi-passenger bookings work: pass several `place_numbers` + one passenger object per seat (children get `tariff: "child"` and the child fare). A `tariff: "baby"` infant travels **without a seat**: it is not billed in `book_train` — the response carries `infants_without_seat_note`, and after payment the agent adds the child for free via `order_extras action=baby_add` (possible until the train departs from the boarding station).

Returns a **real reservation**: `order_id`, `amount_rub`, `payment_url`, and the SBP payment QR as block-character ASCII art (`sbp_qr_ascii`, server-verified) plus the direct NSPK link (`sbp_url`). Show the payment link and QR to the user immediately — seats are held ~15 minutes.

Example `structuredContent` (abridged):

```json
{
  "order_id": "93875490",
  "amount_rub": 1646.9,
  "payment_url": "https://tiketix.ru/pay/?orderId=93875490&h=…",
  "sbp_url": "https://qr.nspk.ru/BD20107PJLCDVG018PIARL2J41BVL01M",
  "sbp_qr_ascii": "█▀▀▀▀▀█ ▄ ▀▀▄█   ▀██▄▀▄   █▀▀▀▀▀█\n…",
  "reservation_expires_note": "Seats are held briefly; pay promptly via payment_url."
}
```

### `check_order`

| arg | type | required | description |
|-----|------|----------|-------------|
| `order_id` | string | yes | from `book_train` |
| `last_name` | string | yes | last name of the first passenger |
| `action` | string | no | `status` (default), `cancel` (releases the hold — only on explicit user request), `refund_info` / `refund` (see Refund below) |
| `qr` | boolean | no | `status` only: register a fresh SBP payment and return `sbp_qr_ascii` + `sbp_url` |
| `document_number` | string | no | `refund_info`/`refund`: passport number of the passenger |
| `blank_ids` | array | no | `refund_info`/`refund`: specific tickets for a partial refund |
| `reservation_number` | string | no | `refund_info`/`refund`: booking number from the ticket (taken from journal automatically) |

Returns `paid: true/false`, status codes and `payment_url`. When `paid: true`, the response also contains `tickets` — route-receipt PDF links; the agent must present them to the user in chat.

## Refund (возврат оплаченного билета)

Two-step, mirrors the official UFS micro-cabinet flow (order access = booking number + last name, no password):

1. `check_order(action="refund_info", document_number="<passport>")` → shows whether the tariff is refundable and the exact amount. Non-refundable tariffs and document mismatch return an error here.
2. After the user explicitly confirms the amount, `check_order(action="refund", document_number="…")` executes the refund. Money goes back to the payment card per the bank's rules (usually 3–30 days); a confirmation email is sent by UFS.

## Payment

The payment page (`payment_url`) is the native RZD/UFS checkout: **bank card** (PayOnline cashier) and **SBP** — the FPS QR is rendered right on the page, and the same QR is returned in the `book_train` / `check_order` response as ASCII art so chat bots can display it inline. Card data never passes through this server; the agent never needs payment credentials.

## `order_extras`

Micro-cabinet actions for an existing order (access key = `order_id` + `last_name`, booking number taken from our journal automatically):

| arg | type | required | description |
|-----|------|----------|-------------|
| `order_id` | string | yes | from `book_train` |
| `last_name` | string | yes | last name of the first passenger |
| `action` | string | yes | `info`, `electronic_registration`, `baby_add`, `baby_cancel` |
| `enabled` | boolean | for electronic_registration | `true` — register, `false` — cancel e-registration |
| `blank_id` | any | no | ticket blank (from `info`); e-registration without it applies to all tickets |
| `baby` | object | for baby_add | `first_name`, `last_name`, `birthday` (YYYY-MM-DD), `gender` (M/F), `document_type` (2 = birth certificate), `document_number` |
| `transaction_id` | any | for baby_cancel | from `baby_add` response |

- **info** — ticket blanks with their e-registration state + finance receipt PDF links (purchase/service charge).
- **electronic_registration** — with it passengers board with a passport only, no paper ticket at the cashier. Deadline ≈ 24 h before departure.
- **baby_add / baby_cancel** — child under 5 travelling without a seat, free; can be added until the train departs from the boarding station.

## Quick test (no client needed)

```bash
curl -s -X POST https://tiketix.ru/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{
        "name":"search_trains",
        "arguments":{"from":"санкт-петербург","to":"сочи","date":"2026-12-21"}}}'
```

List tools:

```bash
curl -s -X POST https://tiketix.ru/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

## Local test client (no MCP SDK)

`client_test.py` runs the full MCP handshake (`initialize` → `tools/list` → `tools/call`) using only Python stdlib:

```bash
python3 client_test.py "санкт-петербург" "сочи" 2026-12-21
python3 client_test.py --from спб --to сочи --date 2026-12-21
python3 client_test.py --from москва --to казань --json          # raw structured JSON
python3 client_test.py --help
```

## Connect your agent

Standard server configuration (Streamable HTTP — works with ModelScope, Claude, ChatGPT and any MCP client):

```json
{
  "mcpServers": {
    "russia-trains": {
      "type": "streamable_http",
      "url": "https://tiketix.ru/mcp"
    }
  }
}
```

### Claude Desktop / any client with `mcpServers` config

```json
{
  "mcpServers": {
    "russia-trains": { "url": "https://tiketix.ru/mcp" }
  }
}
```

### OpenCode (`opencode.jsonc`)

```jsonc
{
  "mcp": {
    "russia-trains": {
      "type": "remote",
      "url": "https://tiketix.ru/mcp"
    }
  }
}
```

### Python (official `mcp` SDK)

```python
import asyncio
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

async def main():
    async with streamablehttp_client("https://tiketix.ru/mcp") as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            res = await s.call_tool(
                "search_trains",
                {"from": "спб", "to": "сочи", "date": "2026-12-21"},
            )
            print(res.structuredContent)

asyncio.run(main())
```

### LangChain / OpenAI function-calling

Use the tool definition from `tools/list` (or the schema in `schema.json`) as a function/tool spec. The server returns both human-readable `content` and machine-readable `structuredContent`.

## Booking model

The agent drives the whole funnel: `search_trains` → `get_car_scheme` (pick a
car and free seats) → confirm passenger details with the user → `book_train`
(real seat hold + payment link + SBP QR in the reply) → the user pays on the
TiketiX payment page (card or SBP) → `check_order` shows the status. The
payment itself is the official RZD/UFS checkout; the agent never handles card
data, and the user keeps full control of the purchase.

## Limits & etiquette

- 20 requests/min per IP (`429` + `Retry-After` when exceeded)
- train results are cached 90 s server-side
- please send a real `clientInfo.name` in `initialize` so we can debug together

## Files in this repo

- `client_test.py` — stdlib-only smoke/client script (positional args or `--from/--to/--date/--json`)
- `schema.json` — JSON Schema for all five tools (inputs + booking output)
- `server.json` — registry manifest (`npx @modelcontextprotocol/server-mcp-publisher`)
- `LICENSE` — MIT (code/examples in this repo)

## License

Client examples and schemas in this repo: MIT.
The hosted service is operated by TiketiX; terms of use apply to `tiketix.ru`.
