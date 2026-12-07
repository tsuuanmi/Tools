# Chạy trên macOS và Linux

Dùng Python 3.10 trở lên. Launcher chạy với `sh` có sẵn trên cả hai hệ điều hành và giữ đường dẫn báo cáo tương đối theo thư mục hiện tại. Có thể đặt `PYTHON` trỏ đến một Python khác.

## Kiểm tra kết nối Android

Cài [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools) cho hệ điều hành của bạn. Thêm thư mục chứa `adb` vào `PATH` hoặc truyền đường dẫn đầy đủ. Kết nối thiết bị của bạn, bật USB debugging và xác nhận yêu cầu cấp quyền trên thiết bị.

```sh
./scripts/run.sh devices
./scripts/run.sh devices --adb /path/to/platform-tools/adb
```

Lệnh đếm số kết nối online, unauthorized, offline và các trạng thái khác. Kết quả chỉ chứa số lượng. Nó dựa trên `adb devices`, có thể khởi động ADB server cục bộ khi cần.

## Đọc báo cáo cục bộ

```sh
./scripts/run.sh offers docs/sample-offers.json --sku g1.example
```

Tệp tối đa 1 MiB. Đầu vào là mảng các mục JSON theo [mẫu giả lập](sample-offers.json) hoặc báo cáo SKU có mảng `items`. Lặp lại `--sku` để chọn tối đa 10 product ID. Kết quả giữ các trường SKU, base plan, offer ID và điều khoản giá hợp lệ. Giá dùng đơn vị micros, trong đó 1.000.000 micros tương đương một đơn vị tiền tệ. Lệnh phân tích dữ liệu đã có. Trạng thái tài khoản, điều kiện hưởng ưu đãi và kích hoạt gói luôn là chưa xác minh.

## Kiểm thử

```sh
sh -n scripts/run.sh
python3 -m unittest discover -s tests
```

Kiểm thử dùng báo cáo tổng hợp và ADB giả lập. Xem [ghi công upstream](THIRD_PARTY_NOTICES.md).
