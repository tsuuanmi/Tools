# Tools

Tiện ích dòng lệnh cho macOS và Linux để kiểm tra kết nối ADB và đọc báo cáo ưu đãi Google One cục bộ.

Cần Python 3.10 trở lên. Lệnh `devices` cần Android SDK Platform-Tools. Lệnh `offers` chỉ cần Python và tệp JSON cục bộ.

```sh
./scripts/run.sh --help
./scripts/run.sh devices
./scripts/run.sh offers docs/sample-offers.json --sku g1.example
```

- `src/` chứa CLI, chẩn đoán ADB và bộ lọc báo cáo.
- `scripts/` chứa launcher dùng chung cho hai hệ điều hành.
- `docs/` chứa [hướng dẫn chạy](docs/USAGE.md), báo cáo mẫu và ghi công upstream.
