# Phân tích và thiết kế: kiểm tra voucher Lazada

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **Menu chính** | `choice` (`str`, kỳ vọng `"1"`–`"5"`) | Gọi chức năng tương ứng (1–4) hoặc thoát (5). | Nhập ngoài `1`–`5` (chữ, số âm, rỗng...): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (không dừng chương trình, hỏi lại). |
| **1. Xem lô voucher** | `sub_choice` (`str`: `"1"` hoặc `"2"`); nếu chọn `"2"` nhập thêm `k` (`str` chuyển thành `int > 0`). | • Chọn `1`: in danh sách đánh số `1..n` dạng `<stt>. <mã> \| <giá>k` và dòng `Tổng: <n> voucher, giá trị <tổng>k`.<br>• Chọn `2`: in tối đa `k` voucher gần nhất theo thứ tự **mới nhất trước** (`k > len(vouchers)` in toàn bộ lô từ cuối về đầu). | • Lô rỗng (`[]`): `Lô voucher đang trống.`<br>• `k` không phải số nguyên dương (`0`, `-2`, `"x"`, `"2.5"`, rỗng): `Lỗi: Số voucher phải là số nguyên dương`<br>• Menu phụ khác `1`, `2`: `Lựa chọn không hợp lệ.` |
| **2. Phát thêm voucher** | `code_text` (`str`: mã voucher, tự bỏ khoảng trắng và viết hoa); `value_text` (`str`: giá trị nghìn đồng). | Thêm `[code, value]` vào cuối lô (vẫn cho phép phát mã trùng) và in: `Đã phát <MÃ> trị giá <giá>k. Lô có <n> voucher.` | • Mã không đủ 8 ký tự chữ/số ASCII hoặc không bắt đầu bằng `LZ`: `Lỗi: Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ` (lô giữ nguyên).<br>• Giá trị không phải số nguyên hoặc khác `10, 20, 50, 100`: `Lỗi: Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)` (lô giữ nguyên). |
| **3. Kiểm tra mã trùng** | `sub_choice` (`str`: `"1"` chọn giải pháp 1, `"2"` chọn giải pháp 2). | In `Mã trùng: <mã_1> (<k_1> lần), <mã_2> (<k_2> lần), ...` xếp **tăng dần theo mã**; thứ tự lô gốc giữ nguyên. | • Lô rỗng, lô 1 voucher, hoặc không có mã trùng: `Không có mã trùng.`<br>• Mã phát nhiều lần (≥ 3 lần): chỉ liệt kê **1 lần duy nhất** kèm đúng tổng số lần xuất hiện.<br>• Menu phụ khác `1`, `2`: `Lựa chọn không hợp lệ.` |
| **4. Đo so sánh hai giải pháp** | Không cần nhập thêm (dùng sẵn `SIZES = (1000, 2000, 4000)` trên `make_big_vouchers(n)`). | In bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cho 3 mức `n`, từ dòng thứ 2 kèm hệ số tăng trưởng `(x...)` so với mức ngay trước. | Không làm thay đổi lô voucher đang quản lý; không phát sinh lỗi chia 0 khi tính tỉ lệ tăng trưởng. |
| **5. Thoát** | `choice = "5"` | In `Đã khóa lô voucher. Tạm biệt!` và kết thúc chương trình. | Nếu luồng nhập kết thúc sớm (`EOFError`), thoát vòng lặp an toàn không văng ngoại lệ. |

---

## 2. Luồng chương trình

Chương trình tách làm 2 tầng:
- **Tầng nghiệp vụ (`voucher.py`):** chỉ xử lý dữ liệu thuần túy, không gọi `input()`/`print()`, không dùng `dict`/`set`/`collections`, không làm thay đổi danh sách đầu vào khi tra cứu.
- **Tầng giao diện CLI (`main.py`):** hiển thị menu, đọc dữ liệu người dùng, bắt `ValueError` từ tầng nghiệp vụ và in thông báo đúng định dạng.

### Mã giả luồng chính (`main.py`)

```text
HÀM main():
    vouchers ← make_vouchers()   // khởi tạo bản sao 7 voucher mẫu
    LẶP VÔ HẠN:
        show_menu()
        ĐỌC choice (bỏ khoảng trắng hai đầu; nếu EOF thì THOÁT vòng lặp)

        NẾU choice == "1":
            view_menu(vouchers)
        NGƯỢC LẠI NẾU choice == "2":
            ĐỌC code_text, value_text
            THỬ:
                v ← issue(vouchers, code_text, value_text)
                IN "Đã phát <v[0]> trị giá <v[1]>k. Lô có <len(vouchers)> voucher."
            BẮT ValueError error:
                IN "Lỗi: " + error
        NGƯỢC LẠI NẾU choice == "3":
            duplicate_menu(vouchers)
        NGƯỢC LẠI NẾU choice == "4":
            benchmark_menu()
        NGƯỢC LẠI NẾU choice == "5":
            IN "Đã khóa lô voucher. Tạm biệt!"
            THOÁT vòng lặp
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 3. Hai giải pháp tìm mã trùng

Lô mẫu `SAMPLE_VOUCHERS` (7 phần tử):
`[("LZ8K2Q1A", 50), ("LZ3M9P0B", 20), ("LZ8K2Q1A", 50), ("LZ7T4R2C", 100), ("LZ3M9P0B", 20), ("LZ1X5W6D", 10), ("LZ8K2Q1A", 50)]`

Danh sách mã trích xuất (không sửa lô gốc):
`codes = ["LZ8K2Q1A", "LZ3M9P0B", "LZ8K2Q1A", "LZ7T4R2C", "LZ3M9P0B", "LZ1X5W6D", "LZ8K2Q1A"]`

### Giải pháp 1 — Dò tuyến tính toàn lô (`find_duplicates_v1`)

#### Ý tưởng
Tạo bản sao danh sách mã `codes` để không tác động tới lô gốc. Duyệt lần lượt từng vị trí `index` từ `0` đến `n - 1`:
- Kiểm tra xem `codes[index]` có phải lần xuất hiện đầu tiên hay không bằng cách tìm vị trí đầu tiên của nó trong `codes` (`codes.index(code) == index`). Nếu mã đã xuất hiện trước đó thì bỏ qua để tránh đếm và ghi trùng.
- Nếu là lần đầu gặp, dò toàn bộ `codes` để đếm tổng số lần xuất hiện `count = codes.count(code)`. Nếu `count >= 2`, thêm `(code, count)` vào danh sách kết quả `duplicates`.
- Cuối cùng sắp xếp `duplicates` tăng dần theo mã.

#### Minh họa trên lô mẫu (7 voucher)

| `index` | `code` | Vị trí đầu tiên `index(code)` | Có phải lần đầu? | `count(code)` | Hành động với `duplicates` |
|---|---|---|---|---|---|
| 0 | `LZ8K2Q1A` | 0 | Đúng | 3 | Thêm `("LZ8K2Q1A", 3)` |
| 1 | `LZ3M9P0B` | 1 | Đúng | 2 | Thêm `("LZ3M9P0B", 2)` |
| 2 | `LZ8K2Q1A` | 0 | Sai (`0 != 2`) | — | Bỏ qua (tránh ghi trùng) |
| 3 | `LZ7T4R2C` | 3 | Đúng | 1 | Không trùng (`1 < 2`) |
| 4 | `LZ3M9P0B` | 1 | Sai (`1 != 4`) | — | Bỏ qua |
| 5 | `LZ1X5W6D` | 5 | Đúng | 1 | Không trùng (`1 < 2`) |
| 6 | `LZ8K2Q1A` | 0 | Sai (`0 != 6`) | — | Bỏ qua |

Sau vòng lặp: `duplicates = [("LZ8K2Q1A", 3), ("LZ3M9P0B", 2)]` → sắp xếp tăng dần theo mã → `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]`.

#### Mã giả

```text
HÀM find_duplicates_v1(vouchers):
    codes ← danh sách chỉ gồm mã voucher từ vouchers
    duplicates ← []
    VỚI MỖI (index, code) trong enumerate(codes):
        NẾU vị_trí_đầu_tiên(codes, code) == index:
            count ← đếm_số_lần(codes, code)
            NẾU count >= 2:
                thêm (code, count) vào duplicates
    sắp_xếp_tăng_dần(duplicates)
    TRẢ VỀ duplicates
```

---

### Giải pháp 2 — Sắp xếp rồi gom nhóm kề nhau (`find_duplicates_v2`)

#### Ý tưởng
Thay vì dò lại toàn bộ lô cho từng mã (tốn $O(n^2)$), ta sao chép danh sách mã và sắp xếp tăng dần bằng `sorted()` (Timsort, $O(n \log n)$). Sau khi sắp xếp:
- Mọi bản sao của cùng một mã đều nằm **liền kề nhau** thành một đoạn liên tiếp.
- Chỉ cần duyệt qua danh sách đã sắp xếp **đúng 1 lượt** ($O(n)$) để đếm độ dài mỗi đoạn giống nhau; đoạn nào có độ dài `count >= 2` thì đưa `(current_code, count)` vào kết quả.
- Vì danh sách mã đã tăng dần sẵn nên danh sách kết quả tự động đúng thứ tự tăng dần mà không cần sắp xếp lại, đồng thời lô gốc `vouchers` hoàn toàn không bị thay đổi.

#### Minh họa trên lô mẫu (7 voucher)

1. Trích xuất và sắp xếp bản sao danh sách mã:
   `sorted_codes = ["LZ1X5W6D", "LZ3M9P0B", "LZ3M9P0B", "LZ7T4R2C", "LZ8K2Q1A", "LZ8K2Q1A", "LZ8K2Q1A"]`

2. Duyệt 1 lượt gom nhóm liền kề:

```text
["LZ1X5W6D"] | ["LZ3M9P0B", "LZ3M9P0B"] | ["LZ7T4R2C"] | ["LZ8K2Q1A", "LZ8K2Q1A", "LZ8K2Q1A"]
  count = 1          count = 2             count = 1                  count = 3
   (bỏ qua)      → ("LZ3M9P0B", 2)          (bỏ qua)               → ("LZ8K2Q1A", 3)
```

| Bước (`index`) | `sorted_codes[index]` | `current_code` trước bước | So sánh | `count` mới | Kết quả ghi vào `duplicates` |
|---|---|---|---|---|---|
| Khởi tạo (`0`) | `LZ1X5W6D` | `LZ1X5W6D` | — | 1 | `[]` |
| `1` | `LZ3M9P0B` | `LZ1X5W6D` | Khác (`count = 1 < 2`) | Đổi sang `LZ3M9P0B`, `count = 1` | `[]` |
| `2` | `LZ3M9P0B` | `LZ3M9P0B` | Giống | `2` | `[]` |
| `3` | `LZ7T4R2C` | `LZ3M9P0B` | Khác (`count = 2 >= 2`) | Đổi sang `LZ7T4R2C`, `count = 1` | `[("LZ3M9P0B", 2)]` |
| `4` | `LZ8K2Q1A` | `LZ7T4R2C` | Khác (`count = 1 < 2`) | Đổi sang `LZ8K2Q1A`, `count = 1` | `[("LZ3M9P0B", 2)]` |
| `5` | `LZ8K2Q1A` | `LZ8K2Q1A` | Giống | `2` | `[("LZ3M9P0B", 2)]` |
| `6` | `LZ8K2Q1A` | `LZ8K2Q1A` | Giống | `3` | `[("LZ3M9P0B", 2)]` |
| Kết thúc vòng lặp | — | `LZ8K2Q1A` | `count = 3 >= 2` | — | `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]` |

#### Mã giả

```text
HÀM find_duplicates_v2(vouchers):
    NẾU len(vouchers) < 2:
        TRẢ VỀ []
    sorted_codes ← sắp_xếp_tăng_dần(danh sách mã từ vouchers)
    duplicates ← []
    current_code ← sorted_codes[0]
    count ← 1
    VỚI index TỪ 1 ĐẾN len(sorted_codes) - 1:
        NẾU sorted_codes[index] == current_code:
            count ← count + 1
        NGƯỢC LẠI:
            NẾU count >= 2:
                thêm (current_code, count) vào duplicates
            current_code ← sorted_codes[index]
            count ← 1
    NẾU count >= 2:
        thêm (current_code, count) vào duplicates
    TRẢ VỀ duplicates
```

---

## 4. So sánh

| Tiêu chí | Giải pháp 1 (Dò toàn lô) | Giải pháp 2 (Sắp xếp & gom nhóm) |
|---|---|---|
| **Tốc độ (Big-O, số đo)** | **$O(n^2)$** — khi `n` tăng gấp đôi, thời gian tăng khoảng 4–4,8 lần (`11.0 ms → 49.5 ms → 239.8 ms`). | **$O(n \log n)$** — khi `n` tăng gấp đôi, thời gian chỉ tăng khoảng 2,1–2,3 lần (`0.1 ms → 0.2 ms → 0.4 ms`); với `n = 200.000` chỉ mất **`57.8 ms`**. |
| **Bộ nhớ phụ** | **$O(n)$** — lưu bản sao danh sách mã `codes` và danh sách kết quả `duplicates`. | **$O(n)$** — lưu danh sách mã đã sắp xếp `sorted_codes` (Timsort dùng thêm $O(n)$ bộ nhớ tạm) và `duplicates`. |
| **Độ dễ đọc** | Rất trực quan, bám sát cách nghĩ tự nhiên ("gặp mã nào thì đếm mã đó trong cả lô"), ít biến trạng thái. | Rõ ràng và mạch lạc, tuy nhiên cần quản lý biến trạng thái `current_code`, `count` và nhớ kiểm tra nhóm cuối sau vòng lặp. |
| **Dễ bảo trì** | Dễ sửa đổi khi lô nhỏ, nhưng không thể mở rộng khi dữ liệu phình to; phải sắp xếp lại `duplicates` ở cuối. | Dễ bảo trì và mở rộng; kết quả đã tự động xếp tăng dần theo mã; dễ điều chỉnh ngưỡng trùng lặp (`count >= k`) mà không ảnh hưởng hiệu năng. |
| **Phù hợp lô 200.000 mã** | **Không phù hợp.** Ngoại suy từ `n = 4.000` (`239.8 ms`) lên `200.000` (gấp 50 lần → thời gian tăng ~$50^2 = 2.500$ lần) sẽ mất khoảng **~10 phút**, quá chậm cho vận hành trước giờ mở bán 11.11. | **Rất phù hợp.** Chạy thực tế trên `200.000` voucher chỉ tốn **~57,8 ms** (< 0,1 giây), vượt xa yêu cầu dưới 2 giây và sẵn sàng mở rộng lên hàng triệu mã. |

Phiên bản Python, máy đo: **Python 3.14.5**, **Windows 11**, CPU **Intel64 Family 6 Model 170 Stepping 4 (GenuineIntel)**.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 11.0 | 0.1 |
| 2.000 | 49.5 (x4.5) | 0.2 (x2.1) |
| 4.000 | 239.8 (x4.8) | 0.4 (x2.3) |

*Đo bổ sung trên lô giả lập 200.000 voucher (`make_big_vouchers(200000)`): Giải pháp 2 hoàn thành trong **57.8 ms** (~0,06 giây) và tìm chính xác 2.000 mã trùng.*

### Lựa chọn và lý do

**Chọn Giải pháp 2 (Sắp xếp rồi gom nhóm kề nhau)** cho hệ thống kiểm tra lô 200.000 mã voucher đợt 11.11 của Lazada vì các lý do sau:
1. **Đáp ứng nghiêm ngặt yêu cầu hiệu năng thực tế:** Với độ phức tạp $O(n \log n)$, giải pháp 2 xử lý 200.000 voucher chỉ trong **~57,8 ms** (nhanh hơn ngưỡng yêu cầu 2 giây hơn 30 lần), trong khi giải pháp 1 ($O(n^2)$) sẽ mất hàng chục phút và làm chậm giờ mở bán.
2. **Tuân thủ trọn vẹn ràng buộc kỹ thuật:** Không sử dụng `dict`, `set` hay `collections`, giữ nguyên thứ tự lô gốc `vouchers`, và cho ra danh sách mã trùng đã được sắp xếp tăng dần sẵn.
3. **Chi phí bộ nhớ phụ tương đương ($O(n)$):** Cả hai giải pháp đều cần một bản sao danh sách mã để bảo toàn dữ liệu gốc, nên giải pháp 2 đạt bước nhảy vọt về tốc độ mà không đánh đổi thêm bậc độ phức tạp bộ nhớ.
