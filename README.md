# Tools

Module Python cho macOS và Linux để đọc báo cáo Google AI **Pro** và **Ultra** cục bộ, đồng thời kiểm tra kết nối ADB.

## Cài nhanh với uv

Từ thư mục gốc của repo, cài [uv](https://docs.astral.sh/uv/getting-started/installation/) rồi chạy:

```sh
uv venv --python 3.12
uv pip install --python .venv/bin/python -e .
.venv/bin/python -m tools_cli --help
```

CLI hỗ trợ Python 3.10 trở lên và dùng thư viện chuẩn. Riêng lệnh `devices` cần ADB từ Android SDK Platform-Tools.

## Chạy thử

```sh
.venv/bin/python -m tools_cli pro assets/sample-pro.json --sku g1.example.pro
.venv/bin/python -m tools_cli ultra assets/sample-ultra.json --sku g1.example.ultra
.venv/bin/python -m tools_cli offers assets/sample-offers.json --sku g1.example
.venv/bin/python -m tools_cli devices
```

| Lệnh | Đầu vào |
| --- | --- |
| `pro` | Báo cáo JSON có `"mode": "pro"` |
| `ultra` | Báo cáo JSON có `"mode": "ultra"` |
| `offers` | Báo cáo JSON định dạng chung |
| `devices` | Kết nối ADB cục bộ |

Mã Python nằm trong `src/tools_cli/`, JSON giả lập nằm trong `assets/` và kiểm thử nằm trong `tests/`. Xem [hướng dẫn cài đặt và vận hành](docs/USAGE.md) để biết cách cài ADB, định dạng JSON và cách đọc kết quả.
