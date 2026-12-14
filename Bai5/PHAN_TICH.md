# Phân tích và thiết kế: hàng đợi thanh toán MoMo

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **Menu chính** | Lựa chọn `choice` (`str`, bỏ khoảng trắng hai đầu) | Điều hướng đến chức năng `1`–`5` tương ứng | Nhập ngoài `1`–`5` (ví dụ `x`, `0`, rỗng): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (không thoát chương trình) |
| **1. Xem hàng đợi** | Không cần nhập thêm | Liệt kê từng yêu cầu theo thứ tự FIFO: `<mã> \| <sđt> \| <số tiền>`, kết thúc bằng `Đang chờ: <n> yêu cầu` | Hàng đợi rỗng: không in dòng yêu cầu nào, chỉ in `Đang chờ: 0 yêu cầu` |
| **2. Gửi yêu cầu** | `phone_text` (`str`): SĐT 10 chữ số bắt đầu bằng `0`; `amount_text` (`str`): số tiền nguyên từ `1.000` đến `50.000.000` | Cấp mã `YCxxxxx` tăng dần, thêm vào cuối `deque`, in: `Đã nhận <mã>: <số tiền>.` | SĐT sai định dạng (thiếu/thừa chữ số, không bắt đầu bằng `0`, có ký tự không phải chữ số, rỗng): `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Số tiền không phải số nguyên hoặc ngoài `[1.000, 50.000.000]` (ví dụ `999`, `50000001`, `1.5`, `-1000`, rỗng): `Lỗi: Số tiền phải là số nguyên từ 1.000 đến 50.000.000`. Không thêm vào hàng đợi và không làm tăng số mã đã cấp. |
| **3. Xử lý yêu cầu** | `k_text` (`str`): số nguyên dương `k` | Lấy tối đa `k` yêu cầu từ đầu hàng bằng `popleft()` theo đúng thứ tự gửi (FIFO). Với mỗi yêu cầu in: `Đã xử lý <mã>: <số tiền>`. Nếu `k` lớn hơn số yêu cầu hiện có thì xử lý hết toàn bộ hàng đợi. Mã đã xử lý không dùng lại. | `k` không phải số nguyên dương (`0`, `-2`, `abc`, rỗng): `Lỗi: Số yêu cầu phải là số nguyên dương`. Hàng đợi rỗng: `Lỗi: Không có yêu cầu đang chờ`. |
| **4. Đo ba cách cài hàng đợi** | Không cần nhập thêm (dùng cố định `SIZES = (20000, 40000, 80000)`) | In bảng thời gian (ms) lấy hết `n` phần tử của `list.pop(0)`, `LinkedQueue.dequeue()`, `deque.popleft()` và dòng báo cáo byte `sys.getsizeof` của `list`, `deque` với `80.000` phần tử | Bẫy đo sai phần: dựng sẵn cả 3 hàng đợi **ngoài** khối tính giờ, chỉ đo riêng vòng lặp lấy hết để kết quả phản ánh đúng thao tác xóa đầu hàng. Bẫy bộ nhớ theo máy: đo trực tiếp bằng `sys.getsizeof` trên máy đang chạy, không hard-code số liệu mẫu. |
| **5. Thoát** | Chọn `5` | In `MoMo cảm ơn bạn!` và kết thúc vòng lặp chương trình | Nếu luồng nhập kết thúc đột ngột (`EOFError`): thoát vòng lặp an toàn, không văng traceback. |

## 2. Luồng chương trình

Chương trình tách riêng tầng nghiệp vụ (`thanh_toan.py`, không gọi `input()`/`print()`) và tầng giao diện dòng lệnh (`main.py`).

```text
BẮT ĐẦU
    queue ← make_queue()          // Khởi tạo hàng đợi mẫu 4 yêu cầu (YC00001..YC00004)
    LẶP VÔ HẠN:
        Gọi show_menu()
        Đọc choice từ người dùng (nếu EOFError → THOÁT vòng lặp)
        NẾU choice == "1":
            Với mỗi (mã, sđt, số_tiền) trong queue.requests:
                In "<mã> | <sđt> | <money(số_tiền)>"
            In "Đang chờ: <len(queue.requests)> yêu cầu"
        NGƯỢC LẠI NẾU choice == "2":
            Đọc phone_text, amount_text
            THỬ:
                (mã, _, số_tiền) ← submit(queue, phone_text, amount_text)
                In "Đã nhận <mã>: <money(số_tiền)>."
            BẮT ValueError thành err:
                In "Lỗi: <err>"
        NGƯỢC LẠI NẾU choice == "3":
            Đọc k_text
            THỬ:
                processed ← process(queue, k_text)
                Với mỗi (mã, _, số_tiền) trong processed:
                    In "Đã xử lý <mã>: <money(số_tiền)>"
            BẮT ValueError thành err:
                In "Lỗi: <err>"
        NGƯỢC LẠI NẾU choice == "4":
            In tiêu đề bảng đo
            Với mỗi (n, list_ms, linked_ms, deque_ms) trong bench_drain(SIZES):
                In "<n> | <list_ms:.1f> | <linked_ms:.1f> | <deque_ms:.1f>"
            (list_bytes, deque_bytes) ← memory_report(SIZES[-1])
            In "<SIZES[-1]> phần tử: list <list_bytes> byte, deque <deque_bytes> byte"
        NGƯỢC LẠI NẾU choice == "5":
            In "MoMo cảm ơn bạn!"
            THOÁT vòng lặp
        NGƯỢC LẠI:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
KẾT THÚC
```

## 3. Thời gian

| Cách | Lấy một phần tử (Big-O) | Lấy hết n phần tử (Big-O) | Giải thích ngắn gọn |
|---|---|---|---|
| `list.pop(0)` | $O(n)$ | $O(n^2)$ | `list` lưu trữ mảng liền kề; xóa phần tử đầu phải dịch trái toàn bộ $n - 1$ phần tử còn lại. |
| `LinkedQueue` (`dequeue`) | $O(1)$ | $O(n)$ | Chỉ dời con trỏ `head = head.next` và giảm `_size`, không dịch phần tử. |
| `deque.popleft` | $O(1)$ | $O(n)$ | Cài đặt bằng danh sách liên kết các khối mảng cố định (block) viết bằng C trong CPython; xóa đầu chỉ cập nhật chỉ số/con trỏ khối. |

**Phiên bản Python, máy đo:** Python 3.11.3 (64-bit, AMD64), Windows 10/11 (`Windows-10-10.0.26300-SP0`), CPU `AMD64 Family 25 Model 117 Stepping 2, AuthenticAMD`.

| n | `list.pop(0)` (ms) | `LinkedQueue` (ms) | `deque` (ms) |
|---|---|---|---|
| 20.000 | 36.7 | 4.5 | 0.8 |
| 40.000 | 147.2 | 8.5 | 1.8 |
| 80.000 | 547.7 | 16.8 | 3.6 |

**Nhận xét tốc độ tăng khi $n$ gấp đôi:**
- **`list.pop(0)`:** từ `20.000` lên `40.000` tăng **4,01 lần** (`147.2 / 36.7`); từ `40.000` lên `80.000` tăng **3,72 lần** (`547.7 / 147.2`), tổng từ `20.000` lên `80.000` (gấp 4 lần $n$) tăng **14,92 lần** — khớp với độ phức tạp bậc hai $O(n^2)$ ($n$ tăng 2 lần thì thời gian tăng xấp xỉ $2^2 = 4$ lần).
- **`LinkedQueue`:** từ `20.000` lên `40.000` tăng **1,89 lần** (`8.5 / 4.5`); từ `40.000` lên `80.000` tăng **1,98 lần** (`16.8 / 8.5`) — tăng tuyến tính $O(n)$ (gấp ~2 lần khi $n$ gấp đôi).
- **`deque.popleft`:** từ `20.000` lên `40.000` tăng **2,25 lần** (`1.8 / 0.8`); từ `40.000` lên `80.000` tăng **2,00 lần** (`3.6 / 1.8`) — tăng tuyến tính $O(n)$, đồng thời nhanh hơn `LinkedQueue` khoảng **4,7 lần** ở mức `80.000` phần tử (`3.6 ms` so với `16.8 ms`) và nhanh hơn `list.pop(0)` hơn **152 lần** (`3.6 ms` so với `547.7 ms`).

## 4. Bộ nhớ

Kết quả đo trực tiếp bằng `sys.getsizeof` cho cấu trúc chứa `80.000` số nguyên (không tính bản thân các đối tượng số nguyên):
- **`list` (80.000 phần tử):** `640.056 byte` ($\approx 625{,}05\text{ KB}$)
- **`deque` (80.000 phần tử):** `660.760 byte` ($\approx 645{,}27\text{ KB}$)

**So sánh bộ nhớ giữa `list` và `deque`:**
- `deque` tốn nhiều hơn `list` **20.704 byte** ($\approx 20{,}2\text{ KB}$, tương đương chỉ **+3,23%**). Lý do là `deque` chia bộ nhớ thành các khối cố định (thường 64 phần tử/khối trong CPython) liên kết hai chiều với nhau, nên có thêm chi phí nhỏ cho con trỏ liên kết giữa các khối và phần dư ở khối đầu/cuối.
- Đổi lại với mức chênh lệch bộ nhớ rất nhỏ (~3%), `deque` loại bỏ hoàn toàn tình trạng nghẽn $O(n^2)$ khi xóa đầu hàng đợi.

**So sánh `LinkedQueue` tự cài với `collections.deque`:**
- **Tốc độ:** Cả hai đều đạt $O(1)$ cho `enqueue`/`append` và `dequeue`/`popleft` ($O(n)$ khi lấy hết), nhưng `deque` nhanh hơn thực tế khoảng **4–5 lần** vì được cài trực tiếp bằng C trong thư viện chuẩn CPython và tận dụng tốt bộ nhớ đệm CPU (cache locality) nhờ gom nhiều phần tử vào từng khối mảng, trong khi `LinkedQueue` phải chạy bytecode Python ở mỗi lời gọi và nhảy con trỏ rời rạc qua từng `Node`.
- **Bộ nhớ:** `LinkedQueue` tốn bộ nhớ lớn hơn rất nhiều so với `deque` vì mỗi phần tử phải cấp phát thêm một đối tượng `Node` Python riêng (bao gồm header đối tượng, `__dict__` hoặc các tham chiếu `value`, `next`), kéo theo áp lực cho bộ thu gom rác (GC). Ngược lại, `deque` chỉ lưu các con trỏ phần tử gọn trong các khối C nên rất tiết kiệm bộ nhớ (~8,26 byte/phần tử ở mức 80.000 phần tử).
- **Công sức bảo trì:** `LinkedQueue` phải tự viết, tự kiểm thử các biên (hàng rỗng, 1 phần tử, `head`/`tail` đồng bộ), tự bổ sung tính năng (`len`, duyệt `for`, giới hạn kích thước, an toàn đa luồng). Trong khi đó `collections.deque` thuộc thư viện chuẩn Python, đã được kiểm chứng rộng rãi, hỗ trợ sẵn `len()`, lặp trực tiếp, `maxlen`, và các thao tác `append`/`popleft` an toàn nguyên tử (thread-safe) ở mức C.

## 5. Kết luận

Với hệ thống hàng đợi yêu cầu thanh toán của **MoMo** (có hàng chục nghìn yêu cầu vào giờ cao điểm ăn trưa hoặc ngày sale):
1. **Loại bỏ `list.pop(0)`:** Độ phức tạp $O(n^2)$ khiến thời gian xử lý phình to rất nhanh (`547.7 ms` cho `80.000` phần tử và sẽ tăng gấp 4 mỗi khi lượng yêu cầu tăng gấp đôi), gây nghẽn cổ chai ở giờ cao điểm.
2. **Không dùng `LinkedQueue` tự cài cho sản phẩm thật:** Dù đã đạt $O(1)$ mỗi thao tác, `LinkedQueue` chậm hơn `deque` ~4,7 lần, tốn bộ nhớ gấp nhiều lần do chi phí từng `Node`, và tăng chi phí phát triển/bảo trì.
3. **Chọn `collections.deque` cho hệ thống MoMo:** Đạt $O(1)$ ổn định cho cả thêm cuối (`append`) và lấy đầu (`popleft`), tốc độ thực tế vượt trội (`3.6 ms` cho `80.000` phần tử), chi phí bộ nhớ chỉ hơn `list` ~3,23% (`660.760 byte`), tích hợp sẵn trong thư viện chuẩn và dễ bảo trì lâu dài.
