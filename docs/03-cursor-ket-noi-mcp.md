# 03 — Kết nối Cursor với MCP + Ollama

## Sơ đồ kết nối

```
Windows PC                          Homelab Server
┌─────────────────────┐            ┌─────────────────────┐
│ Cursor IDE          │            │ Ollama :11434       │
│   └─ MCP Client     │            │   (LLM inference)   │
│        │            │   HTTP     │                     │
│        ▼            │ ────────────────────────────────►│
│ MCP Server (Python) │  OLLAMA_HOST=http://IP_LAB:11434 │
│   stdio process     │            │                     │
└─────────────────────┘            └─────────────────────┘
```

Cursor **không** nói trực tiếp với Ollama. Luồng đúng:

**Cursor → MCP Server (tools) → Ollama API**

## Bước 1: Cài Python và dependencies

Trên máy Windows (nơi chạy Cursor):

```powershell
cd D:\OCP\ocp-mcp-ai\mcp-server
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Yêu cầu Python **3.10+**.

## Bước 2: Tạo file cấu hình MCP

Copy file mẫu:

```powershell
# Tạo thư mục nếu chưa có
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.cursor"

# Copy và chỉnh sửa
Copy-Item D:\OCP\ocp-mcp-ai\config\mcp.json.example "$env:USERPROFILE\.cursor\mcp.json"
```

Mở `%USERPROFILE%\.cursor\mcp.json` và chỉnh:

- `args`: đường dẫn tới `server.py` trên máy bạn
- `OLLAMA_HOST`: IP homelab (ví dụ `http://192.168.1.100:11434`)
- `OLLAMA_MODEL`: model mặc định (ví dụ `qwen2.5:7b`)

## Bước 3: Restart Cursor

1. Đóng hoàn toàn Cursor
2. Mở lại
3. Vào **Settings → MCP** (hoặc **Cursor Settings → Features → MCP**)
4. Server `ollama` phải hiện trạng thái **xanh / connected**

## Bước 4: Thử nghiệm

Trong Cursor chat, thử:

> "Dùng MCP tool list_ollama_models để xem model trên lab"

> "Hỏi Ollama model qwen2.5:7b: giải thích MCP là gì trong 3 câu"

AI sẽ gọi tools từ MCP server thay vì bịa kết quả.

## Các tools có sẵn

| Tool | Mô tả |
|------|-------|
| `list_ollama_models` | Liệt kê model đã pull trên Ollama |
| `chat_with_ollama` | Gửi prompt, nhận câu trả lời |
| `get_ollama_model_info` | Chi tiết một model |

## Debug khi lỗi

### MCP server không connect

```powershell
# Chạy thủ công để xem lỗi
cd D:\OCP\ocp-mcp-ai\mcp-server
.\.venv\Scripts\python.exe ollama_mcp\server.py
```

Nếu chạy tay không lỗi → vấn đề ở đường dẫn trong `mcp.json`.

### Ollama unreachable

```powershell
curl http://IP_LAB:11434/api/tags
```

Nếu fail → kiểm tra firewall homelab và `OLLAMA_HOST`.

### Tool được gọi nhưng timeout

Model 7B trên CPU có thể mất 30–120 giây cho câu trả lời dài. Thử prompt ngắn trước.

## MCP vs model của Cursor

| | Cursor built-in model | Ollama qua MCP |
|--|----------------------|----------------|
| Chạy ở đâu | Cloud (Claude/GPT…) | Homelab của bạn |
| Chi phí | Theo gói Cursor | Miễn phí (điện + HW) |
| Privacy | Gửi code lên cloud | Dữ liệu ở nhà |
| Khi nào dùng | Code assistant chính | Tool bổ sung, học MCP |

Bạn có thể dùng **cả hai**: Cursor AI cho coding, MCP tool gọi Ollama khi cần inference local.

---

Tiếp theo: [04-kien-truc-homelab.md](04-kien-truc-homelab.md)
