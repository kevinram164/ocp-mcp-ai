# MCP Server — Ollama

MCP server Python expose Ollama API thành **tools** cho Cursor.

## Cài đặt

```powershell
cd mcp-server
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Test thủ công

Đảm bảo Ollama đang chạy:

```powershell
$env:OLLAMA_HOST = "http://IP_LAB:11434"
python -c "
import httpx
r = httpx.get('$env:OLLAMA_HOST/api/tags')
print(r.json())
"
```

## Tools

| Tool | Input | Output |
|------|-------|--------|
| `list_ollama_models` | — | Danh sách model |
| `chat_with_ollama` | `prompt`, `model?` | Câu trả lời text |
| `get_ollama_model_info` | `model?` | Chi tiết model |

## Biến môi trường

| Biến | Mặc định | Mô tả |
|------|----------|-------|
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | URL Ollama API |
| `OLLAMA_MODEL` | `qwen2.5:7b` | Model mặc định |

## Kết nối Cursor

Xem [docs/03-cursor-ket-noi-mcp.md](../docs/03-cursor-ket-noi-mcp.md) và file [config/mcp.json.example](../config/mcp.json.example).
