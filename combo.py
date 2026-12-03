"""Nghiệp vụ gợi ý combo trong ngân sách cho quán Cơm Tấm Phúc Lộc Thọ trên GrabFood.

Thực đơn là list các món [mã món, tên món, giá (đồng)]. Một combo là một tập các món khác nhau (mỗi món nhiều nhất một phần),
không rỗng, tổng giá không vượt ngân sách. Các hàm liệt kê, đếm combo viết bằng ĐỆ QUY.
"""
import timeit

SAMPLE_MENU = [
    ["CT01", "Cơm tấm sườn", 55000], ["CT02", "Cơm tấm sườn bì chả", 69000], ["CT03", "Canh khổ qua", 25000],
    ["CT04", "Trà đá", 5000], ["CT05", "Chả trứng thêm", 15000], ["CT06", "Nước sâm", 18000], ["CT07", "Sườn thêm", 30000],
]


def make_menu():
    """Có sẵn. Trả về bản sao thực đơn mẫu."""
    return [m[:] for m in SAMPLE_MENU]


def make_big_prices(n):
    """Có sẵn. Giá n món giả lập (đồng)."""
    return [5000 + (k * 7919) % 60 * 1000 for k in range(n)]


def money(amount):
    """Có sẵn. 99000 -> "99.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_budget(text):
    """Có sẵn. Ngân sách là số nguyên từ 10.000 đến 2.000.000; sai báo ValueError."""
    text = text.strip()
    if not text.isdigit() or not 10000 <= int(text) <= 2000000:
        raise ValueError("Ngân sách phải là số nguyên từ 10.000 đến 2.000.000")
    return int(text)


def count_combos_v1(prices, budget):
    """Giải pháp 1. Số combo (tập món không rỗng) có tổng giá <= budget; prices là list giá. Không làm đổi prices."""
    n = len(prices)

    def backtrack(pos, total, picked):
        if total > budget:
            return 0
        if pos == n:
            return 1 if picked > 0 else 0
        # Nhánh 1: không chọn món ở vị trí hiện tại
        skip = backtrack(pos + 1, total, picked)
        # Nhánh 2: chọn món ở vị trí hiện tại
        take = backtrack(pos + 1, total + prices[pos], picked + 1)
        return skip + take

    return backtrack(0, 0, 0)


def count_combos_v2(prices, budget):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác, nhanh hơn rõ rệt khi ngân sách nhỏ so với thực đơn;
    40 món, ngân sách 200.000đ trong 1 giây. Không làm đổi prices."""
    # Sao chép rồi sắp xếp tăng dần: không làm đổi prices gốc và cho phép cắt tỉa nhánh
    sorted_prices = sorted(prices)
    n = len(sorted_prices)
    memo = {}  # (vị_trí, ngân_sách_còn_lại) -> số cách chọn

    def solve(pos, remaining):
        # Cắt tỉa: hết món, hoặc món rẻ nhất còn lại đã vượt ngân sách
        # -> chỉ còn đúng 1 cách là không chọn thêm món nào
        if pos == n or remaining < sorted_prices[pos]:
            return 1

        key = (pos, remaining)
        if key in memo:
            return memo[key]

        # Nhánh 1: không chọn món hiện tại
        result = solve(pos + 1, remaining)
        # Nhánh 2: chọn món hiện tại (chắc chắn giá <= remaining nhờ điều kiện cắt tỉa trên)
        result += solve(pos + 1, remaining - sorted_prices[pos])

        memo[key] = result
        return result

    # Trừ 1 để loại bỏ tập rỗng (0 món)
    return solve(0, budget) - 1


def best_combo(menu, budget):
    """Combo có tổng giá lớn nhất không vượt budget; nhiều combo cùng tổng thì chọn combo ít món hơn,
    vẫn bằng thì chọn combo có món đứng trước trong thực đơn (so lần lượt chỉ số món). Trả về list món theo thứ tự thực đơn,
    hoặc [] nếu không món nào vừa ngân sách. Đệ quy."""
    # Bộ so sánh (tổng_giá, -số_món, danh_sách_chỉ_số_âm); so sánh tuple của Python
    # sẽ ưu tiên tổng giá lớn nhất, rồi số món nhỏ nhất, rồi chỉ số món đứng trước.
    best = (0, 0, [])
    best_indices = []
    n = len(menu)

    def search(pos, total, chosen):
        nonlocal best, best_indices
        if total > budget:
            return
        if pos == n:
            if chosen:
                candidate = (total, -len(chosen), [-i for i in chosen])
                if candidate > best:
                    best = candidate
                    best_indices = chosen[:]
            return

        # Thử chọn món tại vị trí hiện tại
        chosen.append(pos)
        search(pos + 1, total + menu[pos][2], chosen)
        chosen.pop()  # quay lui

        # Thử không chọn món tại vị trí hiện tại
        search(pos + 1, total, chosen)

    search(0, 0, [])
    return [menu[i] for i in best_indices]


def benchmark(sizes, budget=150000, number=1):
    """Với từng n trong sizes, trên make_big_prices(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        prices = make_big_prices(n)
        ms1 = timeit.timeit(lambda: count_combos_v1(prices, budget), number=number) * 1000
        ms2 = timeit.timeit(lambda: count_combos_v2(prices, budget), number=number) * 1000
        rows.append((n, ms1, ms2))
    return rows