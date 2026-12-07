# Cài đặt và chạy trên macOS và Linux

## 1. Chuẩn bị

| Thành phần | Khi cần |
| --- | --- |
| Python 3.10 trở lên | Mọi lệnh. `uv` có thể lấy bản Python được yêu cầu khi tạo môi trường. |
| `uv` | Để tạo `.venv` và cài package theo hướng dẫn bên dưới. |
| Android SDK Platform-Tools | Chỉ dùng ADB để chạy `devices`. |

`setup.sh` có thể cài uv cho riêng repo. Nếu muốn cài uv để dùng chung trong terminal, xem [hướng dẫn Astral](https://docs.astral.sh/uv/getting-started/installation/) hoặc dùng trình cài chính thức dưới đây. Nếu terminal chưa tìm thấy `uv` sau khi cài, mở terminal mới và kiểm tra lại.

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
uv --version
```

## 2. Tạo môi trường và cài package

### Dùng setup.sh

Từ thư mục gốc của bản checkout:

```sh
./setup.sh
.venv/bin/python main.py --help
```

Script dùng `uv` đã có hoặc tải trình cài chính thức của Astral bằng `curl`. Bản uv tải tự động nằm trong `.tools/uv/` và không sửa cấu hình shell. Setup dùng Python 3.12 cho môi trường mới theo mặc định. Để chọn phiên bản khác, ví dụ Python 3.10, chạy `TOOLS_PYTHON=3.10 ./setup.sh`. Khi chạy lại, script dùng môi trường hiện có và cài lại package nếu cần.

### Cài thủ công với uv

Từ thư mục gốc của bản checkout:

```sh
uv venv --python 3.12
uv pip install --python .venv/bin/python -e .
.venv/bin/python --version
.venv/bin/python main.py --help
```

Có thể thay `3.12` bằng bản Python đang dùng, miễn là từ 3.10 trở lên. Lệnh cài đọc `pyproject.toml` và chuẩn bị `setuptools` để dựng package. CLI dùng thư viện chuẩn khi chạy. Chế độ editable (`-e`) cập nhật ngay khi sửa mã trong `src/tools_core/`.

Để dùng `python` trong phiên terminal hiện tại, kích hoạt môi trường rồi chạy từ repo:

```sh
source .venv/bin/activate
python main.py --help
```

Sau khi cài, cũng có thể gọi `python -m main` bằng Python của môi trường từ thư mục khác. Mọi đường dẫn JSON tương đối vẫn tính theo thư mục hiện tại.

Nếu dùng Python và pip sẵn có, có thể tạo môi trường và cài bằng:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python main.py --help
```

Nếu bản phân phối Linux báo thiếu `venv` hoặc `ensurepip`, cài gói `venv` tương ứng với Python hệ thống. Trên Ubuntu/Debian với Python mặc định, dùng `sudo apt install python3-venv`.

## 3. Chạy mode Pro hoặc Ultra

```sh
.venv/bin/python main.py pro assets/sample-pro.json --sku g1.example.pro
.venv/bin/python main.py ultra assets/sample-ultra.json --sku g1.example.ultra
```

Thay đường dẫn mẫu bằng tệp JSON của bạn. Đường dẫn tương đối tính từ thư mục hiện tại. Dùng dấu ngoặc kép nếu đường dẫn có khoảng trắng. Có thể lặp `--sku` để chọn tối đa 10 product ID. ID bắt đầu bằng `g1.` và phần sau dùng chữ thường, số, dấu chấm, gạch dưới hoặc gạch ngang.

### Định dạng báo cáo

Xem [mẫu Pro](../assets/sample-pro.json) và [mẫu Ultra](../assets/sample-ultra.json). SKU và giá trong hai mẫu là dữ liệu giả lập.

| Trường | Ý nghĩa |
| --- | --- |
| `mode` | Giá trị `pro` hoặc `ultra` do nguồn báo cáo khai báo. Lệnh từ chối tệp có mode khác lệnh đã chọn. |
| `items` | Mảng các mục ưu đãi. Mỗi mục có `sku`, `base_plan_id` và mảng `phases`. `offer_id` có thể bỏ trống cho base plan. |
| `phases` | Các kỳ giá theo đúng thứ tự áp dụng. Mỗi kỳ cần `price_amount_micros`, `currency` như `USD` và `billing_period` như `P1M`. Có thể thêm `billing_cycle_count` và `recurrence_mode`. |
| `no_offer_skus` | Mảng tùy chọn ghi SKU mà nguồn báo cáo đã quan sát nhưng không có ưu đãi. |
| `truncated` | Đặt `true` nếu dữ liệu đã bị cắt trước khi đưa vào CLI. |

Mỗi tệp tối đa 1 MiB. CLI đọc tối đa 100 mục đầu tiên và chấp nhận từ 1 đến 12 kỳ giá mỗi mục. Giá dùng đơn vị micros, nên `1990000` với `USD` là 1,99 USD. `P1M` là một tháng. CLI giữ nguyên thứ tự kỳ giá và bỏ cả mục nếu một kỳ giá sai định dạng.

Với tệp cũ ở dạng mảng JSON hoặc đối tượng có `items`, dùng lệnh chung:

```sh
.venv/bin/python main.py offers assets/sample-offers.json --sku g1.example
```

### Đọc kết quả

| `status` | Ý nghĩa |
| --- | --- |
| `observed` | Có ít nhất một mục hợp lệ khớp SKU được yêu cầu. |
| `unusable_metadata` | Có dữ liệu cho SKU nhưng bộ kiểm tra loại dữ liệu đó. |
| `no_offers` | Báo cáo ghi nhận SKU không có ưu đãi. |
| `not_returned` | Không thấy SKU được chọn trong dữ liệu đã đọc. |

Kiểm tra thêm `missing_skus`, `no_offer_skus`, `unusable_skus` và `truncated` khi đọc nhiều SKU cùng lúc. Đọc thành công trả mã thoát `0`, kể cả khi báo cáo không có ưu đãi hợp lệ. Lỗi đọc tệp hoặc sai mode trả `1`. Sai cú pháp lệnh trả `2`. Ba cờ về tài khoản, điều kiện hưởng ưu đãi và gói đang hoạt động luôn là `false` vì đây là dữ liệu offline. Phạm vi module là đọc báo cáo và chẩn đoán ADB.

## 4. Cài và kiểm tra ADB

### Cài trong repo

Xem [điều khoản Android SDK](https://developer.android.com/tools/releases/platform-tools) trước. Sau khi chấp nhận, chạy:

```sh
./setup.sh --with-adb
.venv/bin/python main.py devices --adb .tools/platform-tools/adb
```

Tùy chọn này cần `curl` và `unzip` khi tải lần đầu. Trên Ubuntu/Debian, nếu thiếu hai công cụ này, cài bằng `sudo apt install curl unzip`. Setup tải ZIP chính thức đúng hệ điều hành và lưu vào `.tools/platform-tools/`. Bật USB debugging và cấp quyền trên thiết bị như ở mục dưới.

### Dùng bản ADB đã cài hoặc tải thủ công

1. Tải bản **Mac** hoặc **Linux** tại [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools) và giải nén. Nếu đã có Android Studio, cài **Android SDK Platform-Tools** từ SDK Manager.
2. Bật **USB debugging** trên thiết bị Android mà bạn quản lý. Kết nối USB, mở khóa thiết bị và chấp nhận hộp thoại cấp quyền.
3. Chạy một trong hai lệnh sau:

```sh
.venv/bin/python main.py devices --adb "/path/to/platform-tools/adb"
.venv/bin/python main.py devices
```

Lệnh thứ hai dùng `adb` từ `PATH`. Kết quả có các bộ đếm `online`, `unauthorized`, `offline` và `other`. Nếu có `unauthorized`, mở khóa thiết bị và kiểm tra hộp thoại cấp quyền. Nếu tất cả bằng 0, kiểm tra cáp USB có hỗ trợ dữ liệu và đã bật USB debugging. `adb devices` có thể tự khởi động ADB server cục bộ.

## 5. Kiểm thử

```sh
.venv/bin/python -m unittest discover -s tests -v
```

Kiểm thử dùng JSON tổng hợp và executable ADB giả lập viết bằng Python. CI chạy `setup.sh`, gọi `python main.py` và kiểm thử package trên Ubuntu và macOS với Python 3.10. Xem [ghi công upstream](THIRD_PARTY_NOTICES.md).
