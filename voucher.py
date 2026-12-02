"""Nghiệp vụ kiểm tra mã voucher phát trùng trong một đợt khuyến mãi của Lazada.

Mỗi voucher là một list: [mã voucher, giá trị (nghìn đồng)]. Voucher được phát từ nhiều máy chủ nên một mã có thể bị phát nhiều lần.
"""
import timeit

SAMPLE_VOUCHERS = [
    ["LZ8K2Q1A", 50], ["LZ3M9P0B", 20], ["LZ8K2Q1A", 50], ["LZ7T4R2C", 100],
    ["LZ3M9P0B", 20], ["LZ1X5W6D", 10], ["LZ8K2Q1A", 50],
]
VALUES = (10, 20, 50, 100)


def make_vouchers():
    """Có sẵn. Trả về bản sao lô voucher mẫu."""
    return [v[:] for v in SAMPLE_VOUCHERS]


def make_big_vouchers(n):
    """Có sẵn. Lô giả lập n voucher, khoảng 1% số mã bị phát trùng."""
    return [[f"LZ{(k * 7919) % (n - n // 100):06d}", 10] for k in range(n)]


def issue(vouchers, code_text, value_text):
    """Phát thêm một voucher vào cuối lô (mã trùng vẫn được phát), trả về voucher. Lỗi (lô giữ nguyên):
    "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ", "Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)"."""
    # Chuẩn hóa mã voucher: bỏ khoảng trắng hai đầu và viết hoa
    code = str(code_text).strip().upper()
    if len(code) != 8 or not code.startswith("LZ") or not (code.isascii() and code.isalnum()):
        raise ValueError("Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")

    # Kiểm tra giá trị voucher phải là số nguyên thuộc tập VALUES
    value_clean = str(value_text).strip()
    try:
        value = int(value_clean)
    except ValueError:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    if value not in VALUES:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    # Thêm voucher hợp lệ vào cuối lô (cho phép trùng mã)
    new_voucher = [code, value]
    vouchers.append(new_voucher)
    return new_voucher


def total_value(vouchers):
    """Tổng giá trị lô (nghìn đồng)."""
    total = 0
    for voucher in vouchers:
        total += voucher[1]
    return total


def find_duplicates_v1(vouchers):
    """Giải pháp 1. List bộ (mã, số lần xuất hiện) của các mã xuất hiện từ 2 lần, xếp tăng dần theo mã;
    không làm đổi vouchers."""
    # Tạo bản sao danh sách mã để không tác động tới lô gốc
    codes = [voucher[0] for voucher in vouchers]
    duplicates = []

    for index, code in enumerate(codes):
        # Chỉ đếm tại vị trí xuất hiện đầu tiên để mỗi mã trùng chỉ ghi một lần
        if codes.index(code) == index:
            count = codes.count(code)
            if count >= 2:
                duplicates.append((code, count))

    # Sắp xếp kết quả tăng dần theo mã voucher
    duplicates.sort()
    return duplicates


def find_duplicates_v2(vouchers):
    """Giải pháp 2: cùng đầu ra với giải pháp 1, cách làm khác và nhanh hơn rõ rệt khi lô lớn."""
    if len(vouchers) < 2:
        return []

    # Sao chép và sắp xếp danh sách mã tăng dần (O(n log n)), giữ nguyên lô gốc
    sorted_codes = sorted(voucher[0] for voucher in vouchers)
    duplicates = []

    # Duyệt một lượt (O(n)) để gom nhóm và đếm các mã giống nhau đứng kề nhau
    current_code = sorted_codes[0]
    count = 1
    for index in range(1, len(sorted_codes)):
        if sorted_codes[index] == current_code:
            count += 1
        else:
            if count >= 2:
                duplicates.append((current_code, count))
            current_code = sorted_codes[index]
            count = 1

    # Kiểm tra nhóm mã cuối cùng sau khi kết thúc vòng lặp
    if count >= 2:
        duplicates.append((current_code, count))

    return duplicates


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_vouchers(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for size in sizes:
        sample_batch = make_big_vouchers(size)
        # Đo thời gian chạy của từng giải pháp và đổi từ giây sang mili-giây
        time_v1_ms = timeit.timeit(
            lambda: find_duplicates_v1(sample_batch), number=number
        ) * 1000 / number
        time_v2_ms = timeit.timeit(
            lambda: find_duplicates_v2(sample_batch), number=number
        ) * 1000 / number
        results.append((size, time_v1_ms, time_v2_ms))
    return results
