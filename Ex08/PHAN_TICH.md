# Phân tích và thiết kế: gợi ý combo GrabFood

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
| :--- | :--- | :--- | :--- |
| Chức năng 1 — Xem thực đơn | Không nhập thêm (`str` từ menu) | Danh sách các món theo định dạng `<mã> \| <tên> \| <giá>` (ví dụ `CT01 \| Cơm tấm sườn \| 55.000đ`) | - Thực đơn rỗng: thông báo thực đơn đang trống. |
| Chức năng 2 — Gợi ý combo sát ngân sách | Ngân sách (`str` -> `int` trong `[10000, 2000000]`) | `Combo <tổng> (<k> món): <tên món>, ...` hoặc `Không có món nào vừa ngân sách.` | - Ngân sách nhỏ hơn món rẻ nhất: `Không có món nào vừa ngân sách.`<br>- Nhiều combo cùng tổng: ưu tiên ít món hơn, rồi món đứng trước trong thực đơn.<br>- Ngân sách sai / ngoài khoảng: `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000` |
| Chức năng 3 — Đếm số combo trong ngân sách | Lựa chọn giải pháp `1` hoặc `2` (`str`), ngân sách (`str` -> `int`) | `Có <số_combo> combo trong <ngân_sách>.` | - Ngân sách nhỏ hơn món rẻ nhất: `Có 0 combo trong <ngân_sách>.`<br>- Ngân sách `5.000đ` (nếu qua `parse_budget` lỗi vì `< 10.000`, còn gọi hàm trực tiếp với `budget=5000` trên thực đơn mẫu): ra `1` (`Trà đá`), không tính combo rỗng.<br>- Thực đơn `40` món, ngân sách `200.000đ`: giải pháp 2 chạy dưới 1 giây.<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |
| Chức năng 4 — Đo so sánh hai giải pháp | Không nhập thêm (`str` từ menu) | Bảng thời gian `số món | giải pháp 1 (ms) | giải pháp 2 (ms)`) với `16, 18, 20` món, ngân sách `150.000đ` | - Không làm đổi list giá đầu vào. |
| Chức năng 5 — Thoát | Lựa chọn `5` (`str`) | Thoát chương trình | - Chọn sai menu chính: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo thực đơn bằng `make_menu()`.
2. Lặp menu chính (`main()`):
   - In menu và đọc lựa chọn.
   - Nếu chọn `5`: dừng chương trình.
   - Nếu chọn `1`: in từng món của thực đơn hiện tại.
   - Nếu chọn `2`: đọc ngân sách qua `parse_budget(...)`, gọi `best_combo(menu, budget)`. Nếu rỗng thì in `Không có món nào vừa ngân sách.`, ngược lại tính tổng tiền, số món, ghép tên món và in đúng định dạng
   - Nếu chọn `3`: đọc lựa chọn phụ (`1` hoặc `2`). Nếu sai thì in `Lựa chọn không hợp lệ.`. Đọc ngân sách qua `parse_budget(...)`, gọi `count_combos_v1` hoặc `count_combos_v2` trên list giá và in `Có <c> combo trong <tiền>.`
   - Nếu chọn `4`: gọi `benchmark((16, 18, 20), budget=150000)` và in bảng `số món | giải pháp 1 (ms) | giải pháp 2 (ms)`
   - Nếu lựa chọn chính không thuộc `1..5`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

## 3. Hai giải pháp đếm combo

### Giải pháp 1 (cây lời gọi với 3 món)

- Ý tưởng: Đệ quy duyệt qua từng món `i` từ `0` đến `n - 1` với hai nhánh: không chọn món `i` hoặc chọn món `i`. Đến `i == n`, nếu tổng `> 0` và `<= budget` thì đếm là `1`, ngược lại `0`
- Số tập món xét với n món: Xét toàn bộ $2^n$ tập con , nên số lượng là $2^n$ tập 

-Giải pháp 1:
ham count_v1(prices, budget, i=0, cur_sum=0, picked=False):
    neu i == len(prices):
        tra ve 1 neu (picked va cur_sum <= budget) nguoc lai 0
    khong_chon = count_v1(prices, budget, i + 1, cur_sum, picked)
    chon = count_v1(prices, budget, i + 1, cur_sum + prices[i], True)
    tra ve khong_chon + chon

- Giải pháp 2:
ham count_v2(prices, budget):
    memo = {}
    ham dfs(i, rem, has_item):
        neu rem < 0:
            tra ve 0
        neu i == len(prices):
            tra ve 1 neu has_item nguoc lai 0
        key = (i, rem, has_item)
        neu key co trong memo:
            tra ve memo[key]
        total = dfs(i + 1, rem, has_item)
        neu prices[i] <= rem:
            total += dfs(i + 1, rem - prices[i], True)
        memo[key] = total
        tra ve total
    tra ve dfs(0, budget, False)

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
| :--- | :--- | :--- |
| **Tốc độ (số đo)** | Chậm hơn rõ rệt vì duyệt $2^n$ tập con | Rất nhanh nhờ cắt nhánh `rem` và ghi nhớ trạng thái `(i, rem, has_item)` |
| **Bộ nhớ phụ** | $O(n)$  | $O(n \cdot \text{budget})$  |
| **Độ sâu đệ quy** | $n$ | Tối đa $n$ |
| **Độ dễ đọc** | Rất đơn giản, trực quan | Hơi phức tạp hơn do có trạng thái còn lại và `memo` |
| **Phù hợp thực đơn 40 món** | Không phù hợp | Phù hợp, chạy dưới 1 giây với `budget = 200.000đ` |

- **Phiên bản Python, máy đo:** Ghi rõ phiên bản Python và cấu hình máy khi chạy đo

| Số món | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
| :--- | :--- | :--- |
| 16 | *(điền số đo thật)* | *(điền số đo thật)* |
| 18 | *(điền số đo thật)* | *(điền số đo thật)* |
| 20 | *(điền số đo thật)* | *(điền số đo thật)* |