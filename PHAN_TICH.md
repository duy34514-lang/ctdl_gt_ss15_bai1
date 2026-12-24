# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
| --- | --- | --- | --- |
| `add_code(code, max_uses)` | `code`: `str`, `max_uses`: `int` | `"Đã thêm mã <MÃ> (<max_uses> lượt)"` (sau chuẩn hóa `strip().upper()`) | Mã đã tồn tại (kể cả khác hoa/thường hoặc dư khoảng trắng như `" xanh50"`) → `"Mã đã tồn tại: <MÃ>"`; `max_uses` $\le 0$, không phải `int` hoặc là `bool` → `"Số lượt không hợp lệ: <max_uses>"` |
| `use(customer, code)` | `customer`: `str`, `code`: `str` | Trừ `1` lượt, ghi `(customer, code)` vào `_used`; trả `"Áp dụng <MÃ> cho <KHÁCH> (còn <còn_lại> lượt)"` | Mã chưa có → `"Mã không tồn tại: <MÃ>"`; khách đã dùng mã này (kể cả khi mã đã hết lượt) → `"<KHÁCH> đã dùng mã <MÃ>"`; mã còn `0` lượt → `"Mã <MÃ> đã hết lượt"` (không trừ lượt khi lỗi) |
| `remaining(code)` | `code`: `str` | Số lượt còn lại (`int >= 0`) sau chuẩn hóa mã | Mã không tồn tại → `-1` |

## 2. Chạy tay use của kịch bản

Trước chuỗi lệnh `use`, đã thực hiện `add_code("XANH50", 2)` nên `_remaining = {"XANH50": 2}`, `_used = set()`:

| Lệnh | Lượt còn lại XANH50 | Các cặp (khách, mã) đã dùng | Thông báo |
| --- | --- | --- | --- |
| `use("KH001", "XANH50")` | `2 → 1` | `{("KH001", "XANH50")}` | `"Áp dụng XANH50 cho KH001 (còn 1 lượt)"` |
| `use("kh001", " xanh50")` | `1` (không đổi) | `{("KH001", "XANH50")}` | `"KH001 đã dùng mã XANH50"` |
| `use("KH002", "XANH50")` | `1 → 0` | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `"Áp dụng XANH50 cho KH002 (còn 0 lượt)"` |
| `use("KH003", "XANH50")` | `0` (không đổi) | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `"Mã XANH50 đã hết lượt"` |
| `use("KH003", "TET2026")` | `0` (không đổi) | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `"Mã không tồn tại: TET2026"` |

## 3. Thiết kế dữ liệu, khóa tuple

`PromoBook` lưu hai cấu trúc bảng băm:
- `self._remaining: dict[str, int]` — ánh xạ `mã_chuẩn_hóa -> số_lượt_còn_lại`, phục vụ kiểm tra mã tồn tại, kiểm tra/giảm số lượt và hàm `remaining()`.
- `self._used: set[tuple[str, str]]` — lưu các cặp `(khách_chuẩn_hóa, mã_chuẩn_hóa)` đã áp dụng thành công.

**Vì sao dùng khóa `tuple` `(customer, code)` thay vì nối chuỗi hay `list`:**
- `tuple` gồm hai `str` là **bất biến (immutable) và băm được (hashable)** nên dùng trực tiếp làm phần tử của `set` (khác `list` không băm được).
- Không xảy ra nhập nhằng ranh giới như nối chuỗi không phân tách (ví dụ `"KH1" + "A2"` trùng `"KH1A" + "2"`).
- Một khách có thể dùng nhiều mã khác nhau (`("KH1", "A")` và `"("KH1", "B")"`) mà không bị chặn nhầm.

## 4. Thứ tự kiểm tra

Trong `use(customer, code)`, thứ tự kiểm tra bắt buộc là:
1. Chuẩn hóa `customer` và `code` bằng `normalize()`.
2. Kiểm tra `code not in self._remaining` → báo `"Mã không tồn tại: <MÃ>"`.
3. Kiểm tra `(customer, code) in self._used` → báo `"<KHÁCH> đã dùng mã <MÃ>"`.
4. Kiểm tra `self._remaining[code] == 0` → báo `"Mã <MÃ> đã hết lượt"`.
5. Khi cả 3 điều kiện đều hợp lệ mới trừ `self._remaining[code] -= 1` và thêm `(customer, code)` vào `self._used`.

**Vì sao (3) phải đứng trước (4):** Nếu khách đã dùng mã cuối cùng khiến `remaining` về `0` rồi dùng lại mã đó (như `test_khach_da_dung_bao_truoc_het_luot`), hệ thống phải báo đúng nguyên nhân cá nhân (`"KH1 đã dùng mã A"`) thay vì `"Mã A đã hết lượt"`.

## 5. Chi phí nếu dùng list

Nếu lưu lịch sử `(customer, code)` trong `list` thay vì `set` (và/hoặc danh sách mã trong `list` thay vì `dict`):
- Mỗi lần gọi `use()`, phép kiểm tra `(customer, code) in used_list` phải duyệt tuyến tính qua tối đa $U$ cặp đã lưu ($O(U)$).
- Với kịch bản `test_100000_luot` (`60.000` lượt thành công, `100.000` lần kiểm tra), tổng số phép so sánh có thể đạt hàng tỷ ($\approx O(N \cdot U) \approx O(n^2)$), dễ vượt xa giới hạn `2 giây` trong test.
- Dùng `dict` và `set` (bảng băm) giúp tra cứu trung bình $O(1)$ nên toàn bộ `100.000` lượt hoàn thành trong chưa tới `0.5 giây`.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
| --- | --- | --- |
| `add_code`: `"XANH50", 2`; `" xanh50", 9`; `"SANBAY", 0` | Thêm thành công, báo trùng mã chuẩn hóa, báo số lượt không hợp lệ; `remaining("SANBAY") == -1` | `test_them_ma` PASSED |
| `use`: `KH001` dùng `XANH50`, sau đó `kh001 ` dùng `xanh50` | Lần 2 bị chặn, vẫn còn `4` lượt | `test_moi_khach_mot_lan` PASSED |
| `use`: mã còn `1` lượt, khách thứ 2 dùng | `"Mã XANH50 đã hết lượt"`, còn `0` lượt | `test_het_luot` PASSED |
| `use`: mã `C` không có; `KH1` dùng `A` và `B` | Báo không tồn tại `C`; áp dụng được cả `A` và `B` | `test_ma_khong_ton_tai_va_khach_dung_nhieu_ma` PASSED |
| `use`: `A` có `1` lượt, `KH1` dùng 2 lần | Lần 2 báo `"KH1 đã dùng mã A"` trước `"hết lượt"` | `test_khach_da_dung_bao_truoc_het_luot` PASSED |
| `100.000` lượt dùng mã `TET` (`60.000` lượt) | Xong trong `< 2s`, còn `0` lượt, đúng `60.000` lượt áp dụng, lượt cuối `"KH019999 đã dùng mã TET"` | `test_100000_luot` PASSED (cả 6 test `pytest` chạy trong `0.44s`) |
| Kịch bản `__main__` (`python luot_dung_ma.py`) | In đủ 8 dòng thông báo và `Còn lại: 0 -1` | Khớp hoàn toàn |

## 7. Độ phức tạp

Gọi $M$ là số mã khuyến mãi đã thêm và $U$ là số cặp `(customer, code)` đã dùng thành công:

| Hàm | Thời gian | Bộ nhớ phụ |
| --- | --- | --- |
| `add_code(code, max_uses)` | $O(1)$ trung bình | $O(1)$ cho mỗi lần gọi (tổng `dict`: $O(M)$) |
| `use(customer, code)` | $O(1)$ trung bình | $O(1)$ cho mỗi lần gọi (tổng `set`: $O(U)$) |
| `remaining(code)` | $O(1)$ trung bình | $O(1)$ |
