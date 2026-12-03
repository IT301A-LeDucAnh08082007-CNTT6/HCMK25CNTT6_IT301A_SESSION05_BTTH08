# Phân tích và thiết kế: gợi ý combo GrabFood

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
| ----------- | ----------------------- | ---------------------------- | --------------------------- |
| 1. Xem thực đơn | Chọn `"1"` (không nhập thêm) | Mỗi món một dòng: `mã \| tên \| giá`, ví dụ `CT01 \| Cơm tấm sườn \| 55.000đ` | — |
| 2. Gợi ý combo sát ngân sách | Chọn `"2"`, ngân sách (chuỗi) | `Combo <tổng giá> (<số món> món): <tên các món, cách nhau ", ">` | `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000`; `Không có món nào vừa ngân sách.` |
| 3. Đếm combo — Giải pháp 1 | Chọn `"3"`, giải pháp `"1"`, ngân sách (chuỗi) | `Có <số combo> combo trong <ngân sách>.` | Lỗi ngân sách như trên; `Lựa chọn không hợp lệ.` nếu giải pháp không phải 1 hay 2 |
| 3. Đếm combo — Giải pháp 2 | Chọn `"3"`, giải pháp `"2"`, ngân sách (chuỗi) | `Có <số combo> combo trong <ngân sách>.` | Lỗi ngân sách như trên; `Lựa chọn không hợp lệ.` nếu giải pháp không phải 1 hay 2 |
| 4. Đo so sánh hai giải pháp | Chọn `"4"` (không nhập thêm) | Dòng tiêu đề `Số món \| Giải pháp 1 (ms) \| Giải pháp 2 (ms)` và các dòng số đo | — |
| 5. Thoát | Chọn `"5"` | `Chúc ngon miệng!` rồi kết thúc chương trình | — |
| Lựa chọn ngoài 1–5 | Chuỗi bất kỳ (đã bỏ khoảng trắng hai đầu) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

- `main()` gọi `make_menu()` để lấy **bản sao** thực đơn mẫu, tránh làm đổi dữ liệu gốc.
- Vào vòng lặp vô hạn: gọi `show_menu()`, đọc lựa chọn bằng `input(...).strip()`, rồi rẽ nhánh 1–5. Sau mỗi nhánh (trừ nhánh thoát) quay lại đầu vòng lặp.
- **Nhánh 2:** gọi `parse_budget()`. Nếu chuỗi không hợp lệ, hàm ném `ValueError`, chương trình in `Lỗi: <thông báo>` và `continue` về menu. Nếu hợp lệ, gọi `best_combo(menu, budget)`; kết quả rỗng thì in `Không có món nào vừa ngân sách.`, ngược lại in tổng giá thực tế của combo, số món và tên các món theo thứ tự thực đơn.
- **Nhánh 3:** in hai lựa chọn giải pháp; nếu lựa chọn không thuộc `{"1", "2"}` thì in `Lựa chọn không hợp lệ.` và quay về menu. Đọc và kiểm tra ngân sách giống nhánh 2, lấy `prices = [món[2] ...]`, rồi gọi `count_combos_v1` hoặc `count_combos_v2` tùy lựa chọn và in số combo.
- **Nhánh 4:** gọi `benchmark(SIZES)` với `SIZES = (16, 18, 20)`, in bảng tiêu đề rồi in từng dòng `n | ms1 | ms2` (2 chữ số thập phân).
- **Nhánh 5:** in `Chúc ngon miệng!` và `break` khỏi vòng lặp.
- **Nhánh khác:** in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`
- Mọi lỗi dữ liệu người dùng đều được bắt tại chỗ, không làm chương trình dừng hay in traceback.

## 3. Hai giải pháp đếm combo

### Giải pháp 1 (cây lời gọi với 3 món)

`count_combos_v1` duyệt toàn bộ cây nhị phân chọn/không chọn từng món bằng `backtrack(pos, total, picked)`:
- Nếu `total > budget`: cắt nhánh, trả `0`.
- Nếu `pos == n`: trả `1` khi đã chọn ít nhất một món (`picked > 0`), ngược lại `0` (loại tập rỗng).
- Ngược lại: `skip = backtrack(pos + 1, total, picked)` cộng `take = backtrack(pos + 1, total + prices[pos], picked + 1)`.

Ví dụ 3 món giá `[5000, 15000, 18000]`, ngân sách `20000`:

```
backtrack(0, 0, 0)
├─ không chọn 5000 → backtrack(1, 0, 0)
│  ├─ không chọn 15000 → backtrack(2, 0, 0)
│  │  ├─ không chọn 18000 → backtrack(3, 0, 0) = 0      (tập rỗng)
│  │  └─ chọn 18000       → backtrack(3, 18000, 1) = 1  ({18000})
│  │  ⇒ 1
│  └─ chọn 15000 → backtrack(2, 15000, 1)
│     ├─ không chọn 18000 → backtrack(3, 15000, 1) = 1  ({15000})
│     └─ chọn 18000       → backtrack(3, 33000, 1) = 0  (vượt ngân sách)
│     ⇒ 1
│  ⇒ 2
└─ chọn 5000 → backtrack(1, 5000, 1)
   ├─ không chọn 15000 → backtrack(2, 5000, 1)
   │  ├─ không chọn 18000 → backtrack(3, 5000, 1) = 1   ({5000})
   │  └─ chọn 18000       → backtrack(3, 23000, 1) = 0  (vượt ngân sách)
   │  ⇒ 1
   └─ chọn 15000 → backtrack(2, 20000, 2)
      ├─ không chọn 18000 → backtrack(3, 20000, 2) = 1  ({5000, 15000})
      └─ chọn 18000       → backtrack(3, 38000, 2) = 0  (vượt ngân sách)
      ⇒ 1
   ⇒ 2
⇒ 4 combo
```

Thời gian `O(2^n)` vì mỗi món sinh 2 nhánh; bộ nhớ phụ chỉ là ngăn xếp đệ quy `O(n)`. Việc cắt khi `total > budget` giúp bớt nhánh nhưng độ phức tạp trong trường hợp xấu vẫn là hàm mũ.

### Giải pháp 2 (nhánh được bỏ qua, vì sao vẫn đúng)

`count_combos_v2` sắp xếp **bản sao** giá tăng dần rồi đệ quy có nhớ `solve(pos, remaining)`, với ý nghĩa: số cách chọn một tập con từ các món `pos..n-1` sao cho tổng không vượt `remaining`, **tính cả tập rỗng**.

- **Cơ sở / cắt tỉa:** nếu `pos == n` hoặc `remaining < sorted_prices[pos]` thì trả `1`.
  - Vì mảng đã tăng dần, khi món rẻ nhất còn lại đã vượt ngân sách thì mọi món sau cũng vượt; cách duy nhất để hoàn tất là **không chọn thêm món nào** → đúng `1` cách.
  - Nhánh "chọn món hiện tại" vì thế **không cần gọi** khi giá của nó lớn hơn `remaining`: mọi tập chứa món đó đều vượt ngân sách nên đóng góp `0`, chỉ còn nhánh rỗng được đếm bởi `1`. Đây là lý do bỏ nhánh mà kết quả vẫn đúng.
- **Truy hồi:** `solve(pos, remaining) = solve(pos + 1, remaining) + solve(pos + 1, remaining - sorted_prices[pos])` (nhánh chọn chỉ gọi khi `sorted_prices[pos] <= remaining`).
- **Ghi nhớ:** lưu `memo[(pos, remaining)]` để mỗi trạng thái chỉ tính một lần, dù có nhiều đường chọn khác nhau dẫn tới cùng `(pos, remaining)`. Số trạng thái bị chặn bởi `n × (budget + 1)`, thực tế ít hơn nhiều nhờ cắt tỉa.
- **Loại tập rỗng:** `solve(0, budget)` đếm cả tập rỗng nên trả về `solve(0, budget) - 1` để chỉ đếm combo không rỗng.

## 4. So sánh

| Tiêu chí                    | Giải pháp 1 | Giải pháp 2 |
| ----------------------------- | ------------- | ------------- |
| Tốc độ (số đo)           | 0,54 ms / 1,23 ms / 1,74 ms với 16 / 18 / 20 món; tăng theo hàm mũ, không khả thi với 40 món | 0,24 ms / 0,28 ms / 0,39 ms với 16 / 18 / 20 món; 40 món với 200.000đ chạy dưới 1 giây |
| Bộ nhớ phụ                 | `O(n)` ngăn xếp đệ quy, không lưu bảng | `O(số trạng thái)` cho `memo` + `O(n)` ngăn xếp đệ quy |
| Độ sâu đệ quy            | `n + 1` | `n + 1` |
| Độ dễ đọc                | Dễ hiểu, bám sát định nghĩa tập con | Phức tạp hơn: sắp xếp, cắt tỉa, ghi nhớ, trừ tập rỗng |
| Phù hợp thực đơn 40 món | Không: `2^40` nhánh là bất khả thi | Có: đã cho kết quả 314.597 combo dưới 1 giây |

Phiên bản Python, máy đo: Python 3.12.10 trên Windows 10 (Intel64 Family 6 Model 61), đo bằng `benchmark((16, 18, 20))`, `number=1`.

| Số món | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
| -------- | ------------------ | ------------------ |
| 16       | 0.54               | 0.24               |
| 18       | 1.23               | 0.28               |
| 20       | 1.74               | 0.39               |

Lựa chọn và lý do: dùng **Giải pháp 2** cho thực đơn lớn (ví dụ 40 món) vì cho cùng kết quả nhưng nhanh hơn nhiều nhờ cắt tỉa nhánh và ghi nhớ trạng thái; **Giải pháp 1** vẫn được giữ để minh họa trực quan cây lời gọi và kiểm chứng kết quả trên thực đơn nhỏ. Đánh đổi của Giải pháp 2 là tốn thêm bộ nhớ cho `memo` và khó đọc hơn.
