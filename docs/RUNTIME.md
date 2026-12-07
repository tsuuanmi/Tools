# Sử dụng MuMu với Pro và Ultra

Mã trong `src/google_ai_runtime/` lấy từ ZIP `google-ai-main`. Nó gồm giao diện Textual, adapter macOS/Linux, truy vấn ưu đãi, hook Frida và luồng checkout. ZIP `Google_AI_Ultra_三步法` là biến thể Ultra cũ hơn. Tên gói và giá thực tế phụ thuộc Google Play trên thiết bị.

## Sau khi ADB đã nhận MuMu

Bạn đã kết nối `127.0.0.1:5555` và nhận `online: 1`. Từ thư mục gốc của repo:

```sh
./setup.sh --with-runtime
.venv/bin/python main.py check-offers --adb .tools/platform-tools/adb
.venv/bin/python main.py dashboard --adb .tools/platform-tools/adb
```

Nếu chưa có ADB, xem [hướng dẫn cài đặt](USAGE.md). Mở Google One và Google Play trong MuMu, chọn tài khoản của bạn, rồi chọn **Check Device & Offers** trong dashboard. Ở tab **Pro**, chọn **Check Pro offers** để xem các kỳ giá. Ở tab **Ultra**, xem danh sách ưu đãi trước khi chọn bước tiếp theo.

### Play Store chỉ hiển thị logo rồi bước kiểm tra dừng

Chạy lệnh chẩn đoán sau từ thư mục gốc của repo. Nó chỉ kiểm tra Android đã khởi động xong, gói Play Store đã cài và tiến trình Play Store có đang chạy. Kết quả không chứa địa chỉ thiết bị hay tài khoản.

```sh
.venv/bin/python main.py play-store --adb .tools/platform-tools/adb
```

- Nếu `android_boot_completed` là `false`, chờ MuMu khởi động xong rồi kiểm tra lại.
- Nếu `play_store_installed` là `false`, kiểm tra máy ảo có Google Play Store. Đừng tiếp tục bước đọc ưu đãi cho đến khi Play Store có thể mở được.
- Nếu `play_store_installed` là `true` và `play_store_process_running` là `false`, mở Play Store thủ công trong MuMu. Nếu vẫn chỉ hiện logo, khởi động lại máy ảo, mở Play Store và chờ tới màn hình chính trước khi chạy lại `check-offers`.
- Nếu tiến trình đang chạy mà màn hình vẫn đứng ở logo, bước kiểm tra có thể thất bại do ứng dụng chưa vào được màn hình chính. Chẩn đoán này không kết luận tài khoản hay BillingClient đã sẵn sàng.

Khi có nhiều kết nối ADB, thêm `--serial 127.0.0.1:26624` và thay địa chỉ bằng serial từ `adb devices` của lần chạy hiện tại. Cổng MuMu có thể đổi khi mở phiên khác.

Các bước giao dịch có thể mở checkout thật. Trước mỗi bước, kiểm tra tài khoản, sản phẩm, giá hôm nay, giá gia hạn và ngày gia hạn trên Google Play. Dashboard yêu cầu xác nhận riêng cho từng bước. Sau một bước, kiểm tra gói đang hoạt động tại Google Play Subscriptions trước khi tiếp tục. Trạng thái `checkout_requested` chỉ có nghĩa là đã gửi yêu cầu.

## Kiểm chứng

CI chạy kiểm thử offline. Chưa kiểm chứng truy vấn và giao dịch bằng MuMu/Google Play thật trên Mac của bạn. Runtime ghi báo cáo trong `src/google_ai_runtime/`. Các thư mục báo cáo được loại khỏi Git. Đừng chia sẻ báo cáo chứa tài khoản hay token.

Runtime giữ mã nguồn và các tài sản Android từ bản ZIP để các đường dẫn nội bộ hoạt động. `main.py` chuyển tiếp tới adapter và dashboard bằng ADB đã chọn. Xem [ghi công upstream](THIRD_PARTY_NOTICES.md).
