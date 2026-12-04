"""Chương trình menu dòng lệnh gợi ý combo GrabFood. Chạy: python main.py"""
from combo import (
    benchmark,
    best_combo,
    count_combos_v1,
    count_combos_v2,
    make_menu,
    money,
    parse_budget,
)

SIZES = (16, 18, 20)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GRABFOOD - CƠM TẤM PHÚC LỘC THỌ =====")
    print("1. Xem thực đơn")
    print("2. Gợi ý combo sát ngân sách")
    print("3. Đếm số combo trong ngân sách")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def _print_menu_items(menu):
    """In danh sách món trong thực đơn."""
    if not menu:
        print("Thực đơn hiện đang trống.")
        return
    for code, name, price in menu:
        print(f"{code} | {name} | {money(price)}")


def _handle_suggest(menu):
    """Xử lý chức năng 2: gợi ý combo sát ngân sách."""
    budget = parse_budget(input("Ngân sách (đồng): "))
    chosen = best_combo(menu, budget)
    if not chosen:
        print("Không có món nào vừa ngân sách.")
        return

    total_price = sum(item[2] for item in chosen)
    item_names = ", ".join(item[1] for item in chosen)
    print(f"Combo {money(total_price)} ({len(chosen)} món): {item_names}")


def _handle_count(menu):
    """Xử lý chức năng 3: đếm số combo trong ngân sách theo giải pháp chọn."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    solver_choice = input("Chọn giải pháp: ").strip()
    if solver_choice not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return

    budget = parse_budget(input("Ngân sách (đồng): "))
    prices = [item[2] for item in menu]

    if solver_choice == "1":
        total_combos = count_combos_v1(prices, budget)
    else:
        total_combos = count_combos_v2(prices, budget)

    print(f"Có {total_combos} combo trong {money(budget)}.")


def _handle_benchmark():
    """Xử lý chức năng 4: đo và in bảng so sánh hai giải pháp."""
    print("số món | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for size, ms_v1, ms_v2 in benchmark(SIZES, budget=150000, number=1):
        print(f"{size} | {ms_v1:.2f} | {ms_v2:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    menu = make_menu()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "5":
            break

        try:
            if choice == "1":
                _print_menu_items(menu)
            elif choice == "2":
                _handle_suggest(menu)
            elif choice == "3":
                _handle_count(menu)
            elif choice == "4":
                _handle_benchmark()
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as err:
            print(f"Lỗi: {err}")


if __name__ == "__main__":
    main()