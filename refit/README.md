# Nếu thay cả sáu quỹ đạo huấn luyện thì sao?

Kết quả trên 48 quỹ đạo phụ thuộc vào cách huấn luyện và thời điểm cần dự báo. Khi tính cả biến động do khớp lại mô hình, **chỉ so sánh trên toàn bộ thời điểm còn có khoảng chênh lệch AP nằm hoàn toàn phía dương**. Với thời điểm D(t) ≤ 0,20, dữ liệu chưa đủ để kết luận thêm mức giảm năng lượng luôn có lợi hoặc luôn gây hại.

Đây là kiểm tra thăm dò sau khi xem kết quả. Chỉ dùng sáu quỹ đạo huấn luyện ban đầu (100–105, ε = 0) và 48 quỹ đạo lặp (300–347, ε = 0,10). Không sử dụng các quỹ đạo xác nhận. Mọi dòng dưới đây dùng cùng 28 đợt huấn luyện và 118 đợt đánh giá. “Đủ điều kiện” nghĩa là D tại thời điểm ra dự báo chưa vượt 0,20. Theo định nghĩa đợt mới, bộ lọc này chỉ loại thời điểm có nhãn âm.

| Huấn luyện → đánh giá | AP chỉ dùng A | AP thêm mức giảm A² | Chênh lệch | Khoảng 95% giữ nguyên hệ số | Khoảng 95% khớp lại |
|---|---:|---:|---:|---:|---:|
| Tất cả → tất cả | 0,0622 | 0,0840 | +0,0218 | [+0,0119, +0,0410] | [+0,0114, +0,0534] |
| Tất cả → đủ điều kiện | 0,2525 | 0,2055 | −0,0471 | [−0,0835, −0,0122] | [−0,0911, +0,0074] |
| Đủ điều kiện → đủ điều kiện | 0,2525 | 0,2641 | +0,0115 | [+0,0068, +0,0155] | [−0,0259, +0,0274] |

Đọc theo hàng vì bộ lọc làm thay đổi thành phần tập đánh giá. Hai hàng cuối dùng chung 23.065 thời điểm. Khi chỉ huấn luyện trên 2.811 thời điểm đủ điều kiện trong số 2.988 thời điểm, hệ số của mức giảm A² theo thang chuẩn hóa của mỗi tập giảm từ 1,117 xuống 0,191. Mức giảm này cho thấy độ nhạy với cách chọn mẫu. Nó chưa xác định cơ chế truyền năng lượng của dòng chảy.

## Cách kiểm tra

Trong 2.000 lượt, lấy mẫu có hoàn lại **nguyên quỹ đạo**, độc lập giữa tập huấn luyện và tập đánh giá. Mỗi lượt có sáu quỹ đạo huấn luyện và 48 quỹ đạo đánh giá. Cả hai mô hình và ba cách so sánh dùng chung lựa chọn ở mỗi lượt. Cột áp chót chỉ thay tập đánh giá. Cột cuối còn tính lại chuẩn hóa và khớp lại hai hồi quy logistic trên tập huấn luyện vừa lấy mẫu. Hai cột dùng phân vị 2,5% và 97,5% của chênh lệch AP theo cặp.

Hạt giống của bộ sinh số là 20261217. Lượt rút khác báo cáo chính nên hai đầu khoảng giữ nguyên hệ số có thể chênh nhẹ. Sáu quỹ đạo huấn luyện tạo ra ít tổ hợp, chỉ 397 tổ hợp số lần lặp xuất hiện trong 2.000 lượt. Kết quả chỉ mô tả độ nhạy với sáu quỹ đạo đã có. Cần thêm dữ liệu huấn luyện độc lập để đánh giá khả năng tổng quát hóa.

Từ thư mục `kolmogorov-2d`, chạy `python -B refit/bootstrap_refit.py` để tính lại [kết quả](results.json). [Mã kiểm tra](bootstrap_refit.py) dùng hàm huấn luyện của thí nghiệm gốc và đối chiếu AP với cách đếm độc lập tại từng ngưỡng có sự kiện.
