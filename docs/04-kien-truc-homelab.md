# 04 — Kiến trúc homelab: OCP + Ollama + MCP

## Ba lớp triển khai

```
Lớp 1 — Bare metal (đơn giản nhất, bắt đầu ở đây)
  Ollama cài trực tiếp trên node Linux
  MCP server chạy trên PC Windows (Cursor)

Lớp 2 — OCP workload (học Kubernetes)
  Ollama chạy trong Pod + PVC lưu model
  MCP server vẫn trên PC, gọi Ollama qua Route/NodePort

Lớp 3 — Full stack trên OCP (nâng cao, sau này)
  Cả MCP server deploy lên OCP
  Cursor kết nối MCP qua HTTP thay vì stdio
```

Repo này hỗ trợ **Lớp 1** (docs + MCP server) và **Lớp 2** (manifest `openshift/`).

## Tài nguyên homelab

```
Server vật lý (256 GB RAM, 2 TB SSD)
├── OCP Cluster          → 111 GB RAM, 700 GB disk
│   ├── Control plane
│   ├── Worker nodes
│   └── ...
└── Còn trống            → ~145 GB RAM, ~1.3 TB disk
    ├── Option A: Ollama bare metal (khuyến nghị ban đầu)
    └── Option B: Ollama Pod trên OCP (học deploy)
```

### Nên chạy Ollama ở đâu?

| | Bare metal | Trong OCP Pod |
|--|------------|---------------|
| Setup | Nhanh (`install.sh`) | Cần PVC, quota, networking |
| Hiệu năng | Trực tiếp CPU/RAM | Thêm overhead container |
| Học OCP | Ít | Nhiều (PV, Deployment, Route…) |
| Khuyến nghị | **Bước đầu** | **Bước 2** sau khi hiểu MCP |

## Deploy Ollama lên OCP

Xem chi tiết: [openshift/README.md](../openshift/README.md)

Tóm tắt:

```bash
oc apply -f openshift/01-namespace.yaml
oc apply -f openshift/02-pvc.yaml
oc apply -f openshift/03-deployment.yaml
oc apply -f openshift/04-service.yaml
oc apply -f openshift/05-route.yaml

# Pull model vào pod
oc exec -n ai-lab deploy/ollama -- ollama pull qwen2.5:7b
```

Sau deploy, cập nhật `OLLAMA_HOST` trong Cursor MCP config:

```
OLLAMA_HOST=http://ollama-ai-lab.apps.<cluster-domain>
```

(hoặc NodePort nếu không dùng Route)

## Lưu ý GPU trên OCP

Quadro 2000 VRAM rất nhỏ. Manifest trong repo **không** request GPU — chạy CPU.

Nếu sau này nâng GPU (ví dụ RTX 3060 12GB), cần:

- NVIDIA GPU Operator trên OCP
- `resources.limits.nvidia.com/gpu: "1"` trong Deployment
- Device plugin trên node có GPU

## Bảo mật

| Rủi ro | Giảm thiểu |
|--------|------------|
| Ollama API không auth | Chỉ expose trong LAN hoặc qua Route + OAuth |
| MCP server chạy local | stdio — không mở port ra ngoài |
| Model cache lớn | PVC với quota, monitor disk |

**Không** expose port 11434 ra internet công cộng.

## Mở rộng sau khi học xong

1. **MCP server cho OCP** — tool `oc_get_pods`, `oc_logs` (gọi `oc` CLI)
2. **RAG** — thêm vector DB + tool search tài liệu nội bộ
3. **GitOps** — Argo CD deploy manifest từ repo này
4. **Monitoring** — Prometheus scrape Ollama metrics (nếu bật)

## Tóm tắt hành trình học

```
Tuần 1: Đọc docs 01–03, cài Ollama bare metal, kết nối Cursor
Tuần 2: Chạy MCP server, thử các tools, hiểu luồng tools/call
Tuần 3: Deploy Ollama lên OCP, trỏ MCP tới Route
Tuần 4: Tự viết thêm 1 tool MCP (ví dụ: check pod status)
```

---

Quay lại: [README.md](../README.md)
