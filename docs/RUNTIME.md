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

Các bước giao dịch có thể mở checkout thật. Trước mỗi bước, kiểm tra tài khoản, sản phẩm, giá hôm nay, giá gia hạn và ngày gia hạn trên Google Play. Dashboard yêu cầu xác nhận riêng cho từng bước. Sau một bước, kiểm tra gói đang hoạt động tại Google Play Subscriptions trước khi tiếp tục. Trạng thái `checkout_requested` chỉ có nghĩa là đã gửi yêu cầu.

## Kiểm chứng

CI chạy kiểm thử offline. Chưa kiểm chứng truy vấn và giao dịch bằng MuMu/Google Play thật trên Mac của bạn. Runtime ghi báo cáo trong `src/google_ai_runtime/`. Các thư mục báo cáo được loại khỏi Git. Đừng chia sẻ báo cáo chứa tài khoản hay token.

Runtime giữ mã nguồn và các tài sản Android từ bản ZIP để các đường dẫn nội bộ hoạt động. `main.py` chuyển tiếp tới adapter và dashboard bằng ADB đã chọn. Xem [ghi công upstream](THIRD_PARTY_NOTICES.md).
