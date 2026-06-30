# ocp-mcp-ai

Repo học tập kết hợp **Ollama** (chạy LLM local) và **MCP** (Model Context Protocol) trên homelab OpenShift.

## Bạn đang học gì?

| Khái niệm | Vai trò | Ví dụ trong repo |
|-----------|---------|------------------|
| **Ollama** | Chạy model AI trên máy bạn | Server LLM tại `http://lab:11434` |
| **MCP** | Chuẩn giao tiếp để AI client gọi **tools** bên ngoài | MCP server trong `mcp-server/` |
| **Cursor** | AI client — đọc code, chat, gọi MCP tools | Cấu hình trong `config/mcp.json.example` |
| **OCP** | Nơi deploy Ollama/MCP như workload container | Manifest trong `openshift/` |

## Kiến trúc tổng quan

![Kiến trúc homelab — OCP + Ollama + MCP](docs/assets/homelab-architecture.png)

*Cursor (PC) → MCP Server (stdio) → Ollama trên homelab (HTTP). Ollama có thể chạy bare metal (Lớp 1) hoặc trong Pod OCP (Lớp 2). Chi tiết: [docs/04-kien-truc-homelab.md](docs/04-kien-truc-homelab.md).*

## Cấu trúc repo

```
docs/           → Giải thích concept (đọc theo thứ tự 01 → 04)
mcp-server/     → MCP server mẫu gọi Ollama API
openshift/      → Manifest deploy Ollama lên OCP
config/         → File cấu hình MCP mẫu cho Cursor
```

## Lộ trình học (khuyến nghị)

1. **[docs/01-mcp-la-gi.md](docs/01-mcp-la-gi.md)** — Hiểu MCP là gì, khác REST thế nào
2. **[docs/02-ollama-huong-dan.md](docs/02-ollama-huong-dan.md)** — Cài Ollama trên homelab
3. **[docs/03-cursor-ket-noi-mcp.md](docs/03-cursor-ket-noi-mcp.md)** — Kết nối Cursor ↔ MCP ↔ Ollama
4. **[docs/04-kien-truc-homelab.md](docs/04-kien-truc-homelab.md)** — Triển khai lên OCP
5. Thử MCP server: xem [mcp-server/README.md](mcp-server/README.md)
6. Deploy OCP: xem [openshift/README.md](openshift/README.md)

## Homelab của bạn

| Tài nguyên | Giá trị | Ghi chú |
|------------|---------|---------|
| CPU | Xeon E5-2966v4 (22C/44T) | Tốt cho inference CPU |
| RAM trống | ~145 GB | Đủ chạy model 7B–13B |
| Disk trống | ~1.3 TB | Lưu nhiều model |
| GPU | Quadro 2000 (~1–5 GB VRAM) | Hạn chế; ưu tiên CPU |

**Model gợi ý:** `qwen2.5:7b`, `llama3.2:3b`, `mistral:7b-instruct-q4_K_M`

## Quick start (5 phút)

```bash
# 1. Cài Ollama trên homelab (xem docs/02)
ollama pull qwen2.5:7b

# 2. Cài MCP server
cd mcp-server
pip install -r requirements.txt

# 3. Copy cấu hình Cursor
# Windows: %USERPROFILE%\.cursor\mcp.json
# Chỉnh OLLAMA_HOST trỏ tới IP homelab

# 4. Restart Cursor → Settings → MCP → bật server "ollama"
```

## License

MIT — xem [LICENSE](LICENSE).
