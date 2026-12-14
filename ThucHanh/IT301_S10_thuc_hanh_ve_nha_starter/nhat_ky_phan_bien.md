# Nhật ký giữ – sửa – loại bỏ (Phần C, Mức AI: AI-2)

Họ tên: ...............................  Mã sinh viên: ...............

Quyết định: **giữ** (đúng ở mọi trường hợp, giữ nguyên), **sửa** (giữ cách làm của AI, thêm hoặc thay vài dòng), **loại bỏ** (bỏ cách làm của AI, viết lại).
Bằng chứng: tên test `test_em_` em viết hoặc số đo thời gian em tự đo, kết quả với bản của AI và với bản em đã sửa.

| Hàm | Trường hợp em thử | Test hoặc số đo | Kết quả với bản AI | Quyết định | Dòng gây lỗi và cách sửa | Kết quả sau khi sửa |
|---|---|---|---|---|---|---|
| `note` | Ghi nhiều dòng liên tiếp và ghi khi nhật ký đã đầy (`log_size=3`, ghi 4 dòng), kiểm tra thứ tự `list(room.log)` | `test_em_note_order_and_full_log` | **FAILED** (`AssertionError`): `list(room.log)` bị đảo ngược (`['SU_CO HV2002', 'SU_CO HV2001']`); khi đầy lại đẩy mất dòng mới ở bên phải thay vì dòng cũ ở bên trái | **sửa** | Dòng 10: `room.log.appendleft(text)` sai quy ước của `ExamRoom` (cũ ở trái, mới ở phải). Đổi thành `room.log.append(text)` | **PASSED** (`list(room.log)` đúng thứ tự cũ → mới và tự bỏ dòng cũ nhất khi đầy) |
| `peek_next` | Hàng chờ rỗng (`room.waiting` không có thí sinh) | `test_em_peek_next_empty` | **FAILED** (`IndexError: deque index out of range`) thay vì trả về `None` | **sửa** | Dòng 15: `return room.waiting[0]` không kiểm tra hàng rỗng. Thêm `if not room.waiting: return None` trước khi truy cập `room.waiting[0]` | **PASSED** (trả về `None` khi hàng chờ rỗng, vẫn giữ nguyên phần tử đầu khi không rỗng) |
| `move_all_to_backup` | Hàng chờ rỗng và hàng chờ rất dài (`n = 25 000, 50 000, 100 000`) | `test_em_move_all_to_backup_empty` và `do_thoi_gian.py` | Test hàng rỗng **PASSED**, nhưng thời gian tăng gần 4 lần khi `n` tăng gấp đôi (`53.69 ms` → `201.87 ms` → `830.09 ms`), độ phức tạp $O(n^2)$ | **loại bỏ** | Dòng 23–26: ép sang `list` rồi lặp `queue.pop(0)` tốn $O(n)$ mỗi bước, tổng $O(n^2)$. Bỏ vòng lặp `pop(0)`, viết lại thành `moved = list(room.waiting); room.waiting.clear(); return moved` ($O(n)$) | **PASSED**; thời gian giảm còn `0.37 ms` → `0.82 ms` → `1.38 ms`, tỉ lệ ~2x khi `n` tăng gấp đôi ($O(n)$) |
| `waiting_position` | Hàng chờ rỗng, đầu hàng, cuối hàng, không tồn tại | `test_waiting_position`, `test_em_waiting_position_empty` | **PASSED** ở mọi trường hợp, không làm thay đổi `room.waiting`, độ phức tạp $O(n)$ là hợp lý | **giữ** | Không có lỗi, giữ nguyên toàn bộ hàm | **PASSED** |

Bảng số đo `move_all_to_backup` (chép từ máy em; cách đo theo `do_thoi_gian.py` của lab Session 10):

| n | Bản AI (ms) | Tỉ lệ | Bản đã sửa (ms) | Tỉ lệ |
|---|---|---|---|---|
| 25 000 | 53.69 | - | 0.37 | - |
| 50 000 | 201.87 | 3.76x | 0.82 | 2.22x |
| 100 000 | 830.09 | 4.11x | 1.38 | 1.67x |

Kết quả cuối cùng của `python -m pytest -q test_ai_phong_thi.py`: `8 passed in 0.03s`

Vì sao 4 test AI viết sẵn đều xanh mà module vẫn sai? Trả lời trong 1-2 câu:

Các test do AI viết chỉ kiểm tra trường hợp bình thường với dữ liệu rất nhỏ (3 phần tử), không thử trường hợp biên (hàng chờ rỗng, nhật ký đầy) và không kiểm tra thứ tự phần tử trong `room.log` (chỉ kiểm tra toán tử `in`). Vì vậy lỗi `IndexError` khi rỗng, lỗi sai chiều ghi `appendleft` và lỗi hiệu năng $O(n^2)$ của `list.pop(0)` đều bị bỏ sót.

Nếu em dùng AI trong phần này, ghi lại câu lệnh đã gửi và chỗ em không đồng ý với câu trả lời:

- Câu lệnh: Kiểm tra 4 hàm trong `ai_phong_thi.py` so với quy ước của lớp `ExamRoom` trong `phong_thi.py` và các lỗi thường gặp về `deque`/hiệu năng.
- Chỗ không đồng ý và bằng chứng: Không đồng ý với lời giải thích của AI rằng `note` dùng `appendleft` "để dòng mới nhất luôn ở vị trí 0 cho tiện", vì `ExamRoom.log` quy ước cũ ở trái, mới ở phải; dùng `appendleft` làm `test_em_note_order_and_full_log` đỏ và đẩy mất dòng mới khi nhật ký đầy.
