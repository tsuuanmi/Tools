# Tools

CLI cho macOS và Linux để đọc báo cáo Google AI **Pro** và **Ultra** cục bộ, đồng thời kiểm tra kết nối ADB.

Cần Python 3.10 trở lên. Lệnh `devices` cần Android SDK Platform-Tools.

```sh
./scripts/run.sh pro docs/sample-pro.json --sku g1.example.pro
./scripts/run.sh ultra docs/sample-ultra.json --sku g1.example.ultra
./scripts/run.sh devices
```

| Lệnh | Đầu vào | Kết quả |
| --- | --- | --- |
| `pro` | Báo cáo JSON có `"mode": "pro"` | Điều khoản ưu đãi đã ghi nhận cho các SKU Pro được chọn |
| `ultra` | Báo cáo JSON có `"mode": "ultra"` | Điều khoản ưu đãi đã ghi nhận cho các SKU Ultra được chọn |
| `offers` | Báo cáo JSON theo định dạng chung | Điều khoản ưu đãi đã ghi nhận cho các SKU được chọn |
| `devices` | Kết nối ADB cục bộ | Số kết nối theo trạng thái |

- `src/` chứa CLI, chẩn đoán ADB và bộ lọc báo cáo dùng chung.
- `scripts/` chứa launcher cho hai hệ điều hành.
- `docs/` chứa [hướng dẫn chạy và phạm vi chuyển đổi](docs/USAGE.md), báo cáo mẫu và ghi công upstream.
