# Tools

Module Python cho macOS và Linux để đọc báo cáo Google AI **Pro** và **Ultra** cục bộ, đồng thời kiểm tra kết nối ADB.

## Cài nhanh

Từ thư mục gốc của repo:

```sh
./setup.sh
.venv/bin/python main.py --help
```

Setup dùng `uv` để tạo `.venv` và cài package. CLI hỗ trợ Python 3.10 trở lên và dùng thư viện chuẩn. Riêng lệnh `devices` cần ADB. Nếu muốn cài ADB trong repo, xem [điều khoản Android SDK](https://developer.android.com/tools/releases/platform-tools), rồi chạy `./setup.sh --with-adb` sau khi chấp nhận.

## Chạy thử

```sh
.venv/bin/python main.py pro assets/sample-pro.json --sku g1.example.pro
.venv/bin/python main.py ultra assets/sample-ultra.json --sku g1.example.ultra
.venv/bin/python main.py offers assets/sample-offers.json --sku g1.example
.venv/bin/python main.py devices
```

| Lệnh | Đầu vào |
| --- | --- |
| `pro` | Báo cáo JSON có `"mode": "pro"` |
| `ultra` | Báo cáo JSON có `"mode": "ultra"` |
| `offers` | Báo cáo JSON định dạng chung |
| `devices` | Kết nối ADB cục bộ |

`main.py` là điểm chạy ở thư mục gốc. Logic dùng chung nằm trong `src/tools_core/`, JSON giả lập nằm trong `assets/` và kiểm thử nằm trong `tests/`. Xem [hướng dẫn cài đặt và vận hành](docs/USAGE.md) để biết cách cài ADB, định dạng JSON và cách đọc kết quả.

## Kiểm tra trên MuMu

Sau khi kết nối MuMu qua ADB, cài phần runtime và mở dashboard với các tab Pro và Ultra:

```sh
./setup.sh --with-runtime
.venv/bin/python main.py check-offers --adb .tools/platform-tools/adb
.venv/bin/python main.py dashboard --adb .tools/platform-tools/adb
```

Các bước checkout trong dashboard có thể phát sinh phí. Xem [hướng dẫn MuMu và phạm vi kiểm chứng](docs/RUNTIME.md) trước khi chạy với tài khoản thật.

Nếu Play Store đứng ở màn hình logo, dùng `python main.py play-store --adb .tools/platform-tools/adb` để kiểm tra trạng thái khởi động và tiến trình. Xem cách đọc kết quả trong [hướng dẫn MuMu](docs/RUNTIME.md).
