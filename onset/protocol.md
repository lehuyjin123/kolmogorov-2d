# Dự báo hai cực đại thay vì một nhãn hiếm

Kế hoạch trước kiểm tra. Bài toán giữ nguyên định nghĩa đợt mới của [lần chạy quy mô lớn](../scale/protocol.md). Câu hỏi mới là liệu chia cửa sổ tương lai làm hai khoảng rồi dự đoán hai cực đại có xếp hạng lúc bắt đầu tốt hơn học trực tiếp nhãn 0/1 hay không. Đây là một thí nghiệm bổ sung sau khi đã xem kết quả logistic. Không chỉnh siêu tham số sau khi xem kết quả của tập kiểm tra mới.

## Nhãn

Đo mỗi 0,1 đơn vị. Lúc t đang đủ điều kiện D(t) ≤ c = 0,20. Gọi h là chỉ số tương đối của lần gần nhất có D > c trong 9 mẫu trước t. Đặt h = −10 nếu không có. Chỉ số sớm nhất có thể báo đúng là a = max(11, h + 21). Đặt U là cực đại D từ bước 1 đến a−1, V từ bước a đến 20. Đợt mới trong khoảng dự báo tồn tại khi và chỉ khi U ≤ c và V > c. Kiểm tra đẳng thức với quy tắc quét độc lập trên từng mẫu và với các ca biên. Không đưa U, V hay bất cứ số tương lai nào vào đầu vào mô hình.

## So sánh

- Tập học giữ nguyên 96 quỹ đạo 64² ε = 0 của scale. Mỗi quỹ đạo có 498 quyết định, bỏ qua các thời điểm D(t) > c. Đầu vào chính dùng D, A, E và P ở t, t−0,1, t−0,2, t−0,5 và t−1, kèm chênh lệch từng đại lượng so với t và a. Kiểm tra phụ chỉ dùng lịch sử D và a. Đo D, A, E, P là giả định cảm biến lý tưởng. Không dùng seed hoặc ε làm biến đầu vào.
- Cùng XGBoost trên CPU, cây sâu 4, tốc độ học 0,06, 240 vòng, L2 = 1, min_child_weight = 1, hist 256 bin, không lấy mẫu ngẫu nhiên theo hàng hoặc cột, không dừng sớm. Chính là hồi quy riêng U và V rồi xếp theo min(c−Û, V̂−c) so với bộ phân loại logistic tăng cường cây 240 vòng dự đoán trực tiếp đợt mới. So thêm bộ phân loại 480 vòng để đối chiếu số cây, hồi quy trực tiếp biên min(c−U,V−c), chỉ dùng V̂, và logistic tuyến tính A kèm độ giảm bình phương. Không dùng tập kiểm tra để chọn điểm cắt. Không suy ra độ phức tạp tính toán tương đương chỉ vì số cây bằng nhau.
- Kiểm tra chính trên 96 seed mới 4000–4095, lưới 96² bước 0,01 tại ε = 0,10. Kiểm tra phụ trên cùng các seed tại ε = 0 và 0,25. Không gộp như quan sát độc lập. Kiểm tra CPU/GPU và bảo toàn như [lần chạy lưới mịn](../scale/refinement/protocol.md). Bỏ 150 đơn vị, lấy 500 đơn vị. Lưu mô hình và thông số trước khi chấm.
- Hiệu AP của hai cực đại trừ bộ phân loại 240 vòng trên dữ liệu bốn đại lượng tại ε = 0,10 là phép so chính. Báo khoảng phân vị 95% từ 5.000 lần lấy mẫu lại theo cả quỹ đạo kiểm tra, ghép cặp giữa hai mô hình, cố định tập học. Gộp các điểm đồng hạng. Chỉ coi là có bằng chứng ủng hộ khi cả khoảng trên 0. Báo cả kết quả bất lợi. Chỉ tiêu phụ là tỷ lệ bắt đợt và số báo giả tại ngưỡng học trên tập huấn luyện với mục tiêu 1 báo giả trên 100 đơn vị thời gian quyết định. Đánh giá này cũng kiểm tra hiện tượng khớp quá mức vì ngưỡng dùng điểm trong mẫu.
- Kết quả trên dữ liệu tổng hợp không thay thế kiểm tra dữ liệu vật lý thật. Chỉ tiêu chính là đánh giá thuật toán với bộ siêu tham số đã chọn, không chứng minh một thuật toán tối ưu hoặc lần đầu có phương pháp này.
