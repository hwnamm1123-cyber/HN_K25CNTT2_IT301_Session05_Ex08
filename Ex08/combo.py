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

    def dfs(index, current_sum, non_empty):
        if index == n:
            return 1 if (non_empty and current_sum <= budget) else 0

        skip_count = dfs(index + 1, current_sum, non_empty)
        take_count = dfs(index + 1, current_sum + prices[index], True)
        return skip_count + take_count

    return dfs(0, 0, False)


def count_combos_v2(prices, budget):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác, nhanh hơn rõ rệt khi ngân sách nhỏ so với thực đơn;
    40 món, ngân sách 200.000đ trong 1 giây. Không làm đổi prices."""
    n = len(prices)
    memo = {}

    def dfs(index, remaining, non_empty):
        if remaining < 0:
            return 0
        if index == n:
            return 1 if non_empty else 0

        state = (index, remaining, non_empty)
        if state in memo:
            return memo[state]

        total = dfs(index + 1, remaining, non_empty)

        item_price = prices[index]
        if item_price <= remaining:
            total += dfs(index + 1, remaining - item_price, True)

        memo[state] = total
        return total

    return dfs(0, budget, False)


def _is_better_combo(candidate, current_best):
    """So sánh hai combo cùng hợp lệ (<= budget) theo quy tắc: tổng lớn hơn -> ít món hơn -> thứ tự thực đơn."""
    if current_best is None:
        return True

    cand_sum = sum(item[2] for item in candidate)
    best_sum = sum(item[2] for item in current_best)
    if cand_sum != best_sum:
        return cand_sum > best_sum

    if len(candidate) != len(current_best):
        return len(candidate) < len(current_best)

    max_len = min(len(candidate), len(current_best))
    for k in range(max_len):
        cand_pos = candidate[k][0]
        best_pos = current_best[k][0]
        if cand_pos != best_pos:
            return cand_pos < best_pos

    return False


def best_combo(menu, budget):
    """Combo có tổng giá lớn nhất không vượt budget; nhiều combo cùng tổng thì chọn combo ít món hơn,
    vẫn bằng thì chọn combo có món đứng trước trong thực đơn (so lần lượt chỉ số món). Trả về list món theo thứ tự thực đơn,
    hoặc [] nếu không món nào vừa ngân sách. Đệ quy."""
    indexed_items = [(idx, item) for idx, item in enumerate(menu)]
    n = len(indexed_items)

    def search(index, current_sum, chosen):
        if current_sum > budget:
            return None

        if index == n:
            if not chosen:
                return None
            return chosen[:]

        # Nhánh chọn món hiện tại
        next_sum = current_sum + indexed_items[index][1][2]
        with_current = None
        if next_sum <= budget:
            chosen.append(indexed_items[index])
            with_current = search(index + 1, next_sum, chosen)
            chosen.pop()

        without_current = search(index + 1, current_sum, chosen)

        if _is_better_combo(with_current, without_current):
            return with_current
        return without_current

    best_indexed = search(0, 0, [])
    if not best_indexed:
        return []
    return [item[:] for _, item in best_indexed]


def benchmark(sizes, budget=150000, number=1):
    """Với từng n trong sizes, trên make_big_prices(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    output = []
    for n in sizes:
        prices = make_big_prices(n)
        t1 = timeit.timeit(lambda p=prices: count_combos_v1(p, budget), number=number)
        t2 = timeit.timeit(lambda p=prices: count_combos_v2(p, budget), number=number)
        output.append((n, t1 * 1000, t2 * 1000))
    return output