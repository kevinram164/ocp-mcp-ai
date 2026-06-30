# 01 — MCP là gì?

## Vấn đề MCP giải quyết

Khi bạn chat với AI (Cursor, Claude, ChatGPT), model chỉ biết những gì có trong **context** (prompt + lịch sử chat). Nó **không tự** gọi database, API, hay chạy lệnh trừ khi có cơ chế kết nối.

Trước MCP, mỗi app tự làm integration riêng → lặp code, không chuẩn hóa.

**MCP (Model Context Protocol)** là chuẩn mở do Anthropic đề xuất, giúp AI client kết nối với **dữ liệu và công cụ bên ngoài** theo một giao thức thống nhất.

## Ba khái niệm cốt lõi

```
┌──────────────┐         MCP          ┌──────────────┐
│  MCP Host    │ ◄──────────────────► │  MCP Server  │
│  (Cursor)    │   JSON-RPC qua       │  (repo này)  │
│              │   stdio hoặc HTTP    │              │
└──────────────┘                      └──────┬───────┘
                                             │
                                             ▼
                                      Ollama, DB, API...
```

| Thành phần | Là gì? | Ví dụ |
|------------|--------|-------|
| **Host** | App AI chứa model, quyết định khi nào gọi tool | Cursor IDE |
| **Client** | Thành phần trong Host, duy trì kết nối MCP | MCP panel trong Cursor |
| **Server** | Expose **tools**, **resources**, **prompts** | `mcp-server/ollama_mcp/server.py` |

### Tools (công cụ)

Hàm mà AI **có thể gọi** khi cần. Ví dụ trong repo:

- `chat_with_ollama` — gửi câu hỏi tới Ollama
- `list_ollama_models` — liệt kê model đã tải

AI đọc **mô tả** tool (docstring) và quyết định có gọi hay không.

### Resources (tài nguyên)

Dữ liệu chỉ đọc, có URI. Ví dụ: `ollama://models` — danh sách model dạng text.

### Prompts (mẫu prompt)

Template prompt tái sử dụng. Ít dùng hơn tools trong thực tế.

## MCP khác REST API thế nào?

| | REST API thông thường | MCP |
|--|----------------------|-----|
| **Ai gọi?** | Developer viết code gọi | AI agent **tự chọn** gọi tool |
| **Khám phá** | Đọc OpenAPI/Swagger | Host **tự list** tools + schema |
| **Giao thức** | HTTP GET/POST tùy ý | JSON-RPC chuẩn (tools/list, tools/call…) |
| **Transport** | HTTP | **stdio** (local) hoặc **HTTP/SSE** (remote) |
| **Mục đích** | Tích hợp app ↔ app | Tích hợp **AI** ↔ thế giới bên ngoài |

**Ví dụ cụ thể:**

- REST: Bạn viết `fetch('http://ollama:11434/api/chat', {...})` trong app.
- MCP: Bạn định nghĩa tool `chat_with_ollama`. Cursor thấy tool đó và **tự gọi** khi user hỏi "hỏi Ollama xem model nào đang chạy".

## Luồng hoạt động (đơn giản)

1. Cursor khởi động MCP server (chạy process Python qua `stdio`)
2. Host gửi `tools/list` → Server trả danh sách tools + mô tả
3. User hỏi: *"Liệt kê model Ollama trên lab"*
4. AI quyết định gọi `list_ollama_models`
5. Host gửi `tools/call` → Server gọi Ollama API → trả kết quả
6. AI đọc kết quả và trả lời user

## Transport: stdio vs HTTP

| Transport | Khi nào dùng | Trong repo |
|-----------|--------------|------------|
| **stdio** | MCP server chạy **cùng máy** với Cursor | Mặc định — `mcp.run(transport="stdio")` |
| **streamable-http** | Server chạy trên homelab/OCP, Cursor kết nối qua mạng | Triển khai sau khi đã quen stdio |

Homelab của bạn: Cursor trên Windows PC, Ollama trên server lab → MCP server trên PC gọi Ollama qua HTTP (`OLLAMA_HOST=http://IP-LAB:11434`).

## Tóm tắt một câu

> **MCP = ổ cắm chuẩn** để AI client cắm vào tools bên ngoài, thay vì mỗi app tự chế dây riêng.

---

Tiếp theo: [02-ollama-huong-dan.md](02-ollama-huong-dan.md)
