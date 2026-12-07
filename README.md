# russia-trains — MCP server for Russian railway tickets

**Live remote MCP server** that lets AI agents search Russian trains: schedule, prices, car classes, free-seat counts — with booking links back to [TiketiX](https://tiketix.ru).

- **MCP endpoint:** `https://tiketix.ru/mcp` (Streamable HTTP, JSON-RPC, no auth, no API key)
- **Discovery manifest:** `https://tiketix.ru/.well-known/mcp/server.json` (MCP server-discovery spec) and `https://tiketix.ru/.well-known/mcp.json` (legacy form)
- **HTML hint:** every page on tiketix.ru carries `<link rel="mcp-server" href="https://tiketix.ru/.well-known/mcp/server.json">`
- **Data:** real-time RZD schedule & tariffs via the official UFS partner API

## Tools

1. `search_trains` — расписание/цены/свободные места + `buy_url`
2. `get_car_scheme` — схема вагонов одного поезда (номера свободных/нижних мест)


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

Any Russian railway city is supported. Pass a Russian name (case/inflection tolerant: «из Казани», «в Сочи», «спб») or a UFS city slug (`moskva`, `sankt-peterburg`).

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

This server is a **search front-end**. The agent finds trains and shows
`buy_url` to the user; booking and payment happen on the TiketiX website
through the official RZD/UFS checkout. The agent never needs payment
credentials, and the user keeps full control of the purchase.

## Limits & etiquette

- 20 requests/min per IP (`429` + `Retry-After` when exceeded)
- train results are cached 90 s server-side
- please send a real `clientInfo.name` in `initialize` so we can debug together

## Files in this repo

- `client_test.py` — stdlib-only smoke/client script (positional args or `--from/--to/--date/--json`)
- `schema.json` — JSON Schema for the `search_trains` input/output
- `LICENSE` — MIT (code/examples in this repo)

## License

Client examples and schemas in this repo: MIT.
The hosted service is operated by TiketiX; terms of use apply to `tiketix.ru`.
