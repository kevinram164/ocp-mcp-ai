# 02 — Cài đặt Ollama trên homelab

## Ollama là gì?

**Ollama** là runtime chạy LLM (Large Language Model) trên máy local. Nó:

- Tải và cache model (từ thư viện ollama.com)
- Expose REST API tại port `11434`
- Tối ưu inference CPU/GPU

Bạn **không cần** hiểu sâu về transformer — chỉ cần biết Ollama = "server AI chạy ở nhà".

## Cài trên Linux homelab (khuyến nghị)

```bash
curl -fsSL https://ollama.com/install.sh | sh

# Kiểm tra service
systemctl status ollama

# Tải model phù hợp RAM/CPU (7B quantized ~ 4–5 GB RAM)
ollama pull qwen2.5:7b
ollama pull llama3.2:3b

# Thử nhanh
ollama run qwen2.5:7b "Xin chào, giới thiệu ngắn về bạn"
```

## Cấu hình cho homelab của bạn

### Chạy trên CPU (khuyến nghị)

GPU Quadro 2000 VRAM quá nhỏ cho LLM lớn. Với 22 core và ~145 GB RAM trống, CPU inference ổn định hơn.

```bash
# /etc/systemd/system/ollama.service.d/override.conf
[Service]
Environment="OLLAMA_NUM_PARALLEL=2"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_HOST=0.0.0.0:11434"
```

```bash
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

`OLLAMA_HOST=0.0.0.0` cho phép máy Windows (Cursor) gọi qua mạng LAN.

### Firewall

Mở port 11434 chỉ cho subnet LAN (không expose ra internet):

```bash
# firewalld example
sudo firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="192.168.0.0/16" port port="11434" protocol="tcp" accept'
sudo firewall-cmd --reload
```

## Kiểm tra từ máy Windows

```powershell
# Thay IP_LAB bằng IP thật của server
curl http://IP_LAB:11434/api/tags

# Hoặc
$env:OLLAMA_HOST = "http://IP_LAB:11434"
ollama list   # nếu đã cài Ollama CLI trên Windows
```

Response mẫu:

```json
{
  "models": [
    { "name": "qwen2.5:7b", "size": 4683087332, ... }
  ]
}
```

## API Ollama (MCP server sẽ gọi các endpoint này)

| Endpoint | Method | Mục đích |
|----------|--------|----------|
| `/api/tags` | GET | Liệt kê model |
| `/api/chat` | POST | Chat (multi-turn) |
| `/api/generate` | POST | Generate một lần |
| `/api/show` | POST | Thông tin model |

Ví dụ chat:

```bash
curl http://IP_LAB:11434/api/chat -d '{
  "model": "qwen2.5:7b",
  "messages": [{"role": "user", "content": "Hello"}],
  "stream": false
}'
```

## Model gợi ý theo tài nguyên

| Model | RAM ước tính | Tốc độ (CPU 22C) | Ghi chú |
|-------|--------------|------------------|---------|
| `llama3.2:3b` | ~2 GB | Nhanh | Học MCP, test flow |
| `qwen2.5:7b` | ~5 GB | Vừa | Cân bằng chất lượng |
| `mistral:7b-instruct-q4_K_M` | ~5 GB | Vừa | Tiếng Anh tốt |
| `qwen2.5:14b` | ~9 GB | Chậm hơn | Chất lượng cao hơn |

## Cài Ollama trên Windows (tùy chọn)

Nếu muốn test local trước khi dùng homelab:

1. Tải từ https://ollama.com/download
2. `ollama pull qwen2.5:7b`
3. MCP server dùng `OLLAMA_HOST=http://127.0.0.1:11434`

## Troubleshooting

| Triệu chứng | Nguyên nhân | Cách xử lý |
|-------------|-------------|------------|
| Connection refused | Ollama chưa chạy / bind localhost | Set `OLLAMA_HOST=0.0.0.0:11434` |
| Rất chậm | Model quá lớn / nhiều model loaded | Dùng 7B, set `OLLAMA_MAX_LOADED_MODELS=1` |
| OOM | RAM không đủ | Chọn model nhỏ hơn hoặc quant thấp hơn |

---

Tiếp theo: [03-cursor-ket-noi-mcp.md](03-cursor-ket-noi-mcp.md)
