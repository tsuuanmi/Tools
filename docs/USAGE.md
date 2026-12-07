# Chạy trên macOS và Linux

Dùng Python 3.10 trở lên. Launcher chạy với `sh` có sẵn trên cả hai hệ điều hành và giữ đường dẫn báo cáo tương đối theo thư mục hiện tại. Có thể đặt `PYTHON` trỏ đến một Python khác.

## Kiểm tra kết nối Android

Cài [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools) cho hệ điều hành của bạn. Thêm thư mục chứa `adb` vào `PATH` hoặc truyền đường dẫn đầy đủ. Kết nối thiết bị của bạn, bật USB debugging và xác nhận yêu cầu cấp quyền trên thiết bị.

```sh
./scripts/run.sh devices
./scripts/run.sh devices --adb /path/to/platform-tools/adb
```

Lệnh đếm số kết nối online, unauthorized, offline và các trạng thái khác. Kết quả chỉ chứa số lượng. Nó dựa trên `adb devices`, có thể khởi động ADB server cục bộ khi cần.

## Đọc báo cáo Pro hoặc Ultra

```sh
./scripts/run.sh pro docs/sample-pro.json --sku g1.example.pro
./scripts/run.sh ultra docs/sample-ultra.json --sku g1.example.ultra
```

Mỗi báo cáo có trường `mode` và mảng `items`. CLI báo lỗi nếu `mode` của tệp khác lệnh đã chọn. Trường này do nguồn báo cáo khai báo. Nó dùng để kiểm tra người dùng đã chọn đúng loại báo cáo. Các SKU và giá trong hai tệp mẫu là dữ liệu giả lập.

Dùng `offers` cho tệp định dạng chung, gồm mảng JSON theo [mẫu](sample-offers.json) hoặc đối tượng có mảng `items`.

```sh
./scripts/run.sh offers docs/sample-offers.json --sku g1.example
```

Tệp tối đa 1 MiB. Lặp lại `--sku` để chọn tối đa 10 product ID. Giá dùng đơn vị micros, trong đó 1.000.000 micros tương đương một đơn vị tiền tệ.

## Phạm vi port và refactor

| Phần | Trạng thái |
| --- | --- |
| Kiểm tra kết nối ADB | Dùng chung launcher macOS/Linux và trả số lượng theo trạng thái |
| Đọc báo cáo Pro và Ultra | Dùng chung bộ lọc SKU, base plan, offer ID và các kỳ giá, giữ thứ tự kỳ giá và bỏ mục có kỳ giá lỗi |
| Xác minh tài khoản, điều kiện hưởng ưu đãi và kích hoạt | Kết quả offline luôn ghi các trạng thái này là chưa xác minh |
| Truy vấn Google Play trực tiếp, hook Billing, ghép ưu đãi Pro và đổi gói Ultra qua checkout | Ngoài phạm vi chuyển đổi |

## Kiểm thử

```sh
sh -n scripts/run.sh
python3 -m unittest discover -s tests
```

Kiểm thử dùng báo cáo tổng hợp và ADB giả lập. Xem [ghi công upstream](THIRD_PARTY_NOTICES.md).
