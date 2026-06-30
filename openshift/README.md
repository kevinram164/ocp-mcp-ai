# Deploy Ollama lên OpenShift

Manifest deploy Ollama vào namespace `ai-lab` với PVC lưu model cache.

## Yêu cầu

- Cluster OCP đang chạy, `oc` CLI đã login
- StorageClass hỗ trợ ReadWriteOnce (mặc định thường có)
- Node worker đủ RAM (~8–32 GB cho pod Ollama)

## Deploy

```bash
oc apply -f openshift/01-namespace.yaml
oc apply -f openshift/02-pvc.yaml
oc apply -f openshift/03-deployment.yaml
oc apply -f openshift/04-service.yaml
oc apply -f openshift/05-route.yaml

# Chờ pod ready
oc get pods -n ai-lab -w
```

## Pull model vào pod

```bash
# Lần đầu pull có thể mất vài phút
oc exec -n ai-lab deploy/ollama -- ollama pull qwen2.5:7b

# Kiểm tra
oc exec -n ai-lab deploy/ollama -- ollama list
```

## Lấy URL Ollama

```bash
oc get route ollama -n ai-lab -o jsonpath='{.spec.host}{"\n"}'
```

Cập nhật `OLLAMA_HOST` trong Cursor MCP config:

```
OLLAMA_HOST=http://<route-host>
```

## Điều chỉnh tài nguyên

Sửa `openshift/03-deployment.yaml`:

| Tham số | Mặc định | Gợi ý homelab |
|---------|----------|---------------|
| `memory limits` | 32Gi | Tăng nếu chạy model 13B+ |
| `cpu limits` | 16 | Tối đa ~22 core node |
| PVC size | 50Gi | Tăng nếu nhiều model |

## Gỡ bỏ

```bash
oc delete namespace ai-lab
```

## Lưu ý bảo mật

Route mặc định **không có authentication**. Chỉ dùng trong lab nội bộ. Không expose ra internet.

Để bảo vệ tốt hơn, dùng NetworkPolicy hoặc Route với OAuth proxy.

## So sánh với bare metal

| | Bare metal | OCP Pod |
|--|------------|---------|
| Thời gian setup | ~5 phút | ~15 phút |
| Học OCP | Không | Có (PVC, Deploy, Route) |
| Hiệu năng | Cao nhất | Gần tương đương |

Khuyến nghị: học MCP trên bare metal trước, sau đó deploy lên OCP để luyện Kubernetes.
