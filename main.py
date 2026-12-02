"""Chương trình menu dòng lệnh kiểm tra voucher Lazada. Chạy: python main.py"""
from voucher import make_vouchers, issue, total_value, find_duplicates_v1, find_duplicates_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== LAZADA - KIỂM TRA VOUCHER ĐỢT 11.11 =====")
    print("1. Xem lô voucher")
    print("2. Phát thêm voucher")
    print("3. Kiểm tra mã trùng")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def view_menu(vouchers):
    """Chức năng 1, menu phụ: 1 toàn bộ kèm tổng giá trị; 2 k voucher phát gần nhất (mới nhất trước)."""
    print("1. Toàn bộ  2. k voucher gần nhất")
    sub_choice = input("Chọn cách xem: ").strip()

    if sub_choice == "1":
        if not vouchers:
            print("Lô voucher đang trống.")
            return
        for index, voucher in enumerate(vouchers, start=1):
            print(f"{index}. {voucher[0]} | {voucher[1]}k")
        print(f"Tổng: {len(vouchers)} voucher, giá trị {total_value(vouchers)}k")
    elif sub_choice == "2":
        count_text = input("Nhập số voucher gần nhất (k): ").strip()
        try:
            recent_count = int(count_text)
        except ValueError:
            print("Lỗi: Số voucher phải là số nguyên dương")
            return
        if recent_count <= 0:
            print("Lỗi: Số voucher phải là số nguyên dương")
            return
        if not vouchers:
            print("Lô voucher đang trống.")
            return
        # Lấy k voucher cuối lô và đảo ngược để hiển thị voucher mới nhất trước
        recent_vouchers = vouchers[-recent_count:][::-1]
        for index, voucher in enumerate(recent_vouchers, start=1):
            print(f"{index}. {voucher[0]} | {voucher[1]}k")
    else:
        print("Lựa chọn không hợp lệ.")


def duplicate_menu(vouchers):
    """Chức năng 3, menu phụ: chọn giải pháp; in "Mã trùng: <mã> (<k> lần), ..." hoặc "Không có mã trùng."."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    sub_choice = input("Chọn giải pháp: ").strip()

    if sub_choice == "1":
        duplicates = find_duplicates_v1(vouchers)
    elif sub_choice == "2":
        duplicates = find_duplicates_v2(vouchers)
    else:
        print("Lựa chọn không hợp lệ.")
        return

    if not duplicates:
        print("Không có mã trùng.")
        return

    duplicate_text = ", ".join(f"{code} ({count} lần)" for code, count in duplicates)
    print(f"Mã trùng: {duplicate_text}")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")

    prev_v1 = None
    prev_v2 = None
    for size, time_v1, time_v2 in rows:
        if prev_v1 is None:
            print(f"{size} | {time_v1:.1f} | {time_v2:.1f}")
        else:
            ratio_v1 = time_v1 / prev_v1 if prev_v1 > 0 else 0.0
            ratio_v2 = time_v2 / prev_v2 if prev_v2 > 0 else 0.0
            print(f"{size} | {time_v1:.1f} (x{ratio_v1:.1f}) | {time_v2:.1f} (x{ratio_v2:.1f})")
        prev_v1 = time_v1
        prev_v2 = time_v2


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    vouchers = make_vouchers()

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        if choice == "1":
            view_menu(vouchers)
        elif choice == "2":
            code_text = input("Mã voucher: ")
            value_text = input("Giá trị (nghìn đồng): ")
            try:
                new_voucher = issue(vouchers, code_text, value_text)
                print(
                    f"Đã phát {new_voucher[0]} trị giá {new_voucher[1]}k. "
                    f"Lô có {len(vouchers)} voucher."
                )
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            duplicate_menu(vouchers)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã khóa lô voucher. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
