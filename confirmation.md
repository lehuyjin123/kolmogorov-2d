# Phép kiểm tra xác nhận thứ tự hai mô hình

Phân tích bổ sung sau khi đã xem 48 quỹ đạo ở lần lặp cho thấy thứ tự hai mô hình đảo chiều khi chỉ chấm những thời điểm D(t) ≤ 0,20. Kế hoạch này được viết trước khi tạo 32 quỹ đạo mới. Không chọn thêm đặc trưng, ngưỡng hoặc nhóm kiểm tra sau khi thấy kết quả của lần xác nhận.

- Chạy đúng 32 seed 500–531, mỗi seed một quỹ đạo, ε = 0,10, Re = 40. Giữ lưới 64², bước 0,02, khởi động 150 đơn vị, quan sát 500 đơn vị cách nhau 0,1 để so sánh trực tiếp. Các hệ số đã khớp ở seed 100–105 lưu trong metrics.json, không khớp lại.
- Giữ định nghĩa nhãn và dự báo t = 1…498 của protocol.md. Cùng hai bộ điểm xếp hạng, chấm (i) tất cả thời điểm và (ii) chỉ khi D(t) ≤ 0,20. Chênh lệch là AP của mô hình có biến mức giảm năng lượng trừ AP của mô hình chỉ dùng biên độ. Dự đoán trước khi chạy là chênh lệch dương ở (i) và âm ở (ii).
- Dùng 2.000 lần bootstrap nguyên quỹ đạo với bộ sinh số NumPy seed 20261215. Mỗi lần giữ nguyên cặp giữa hai mô hình và hai cách chấm. Báo cả hai chênh lệch và hiệu (i) trừ (ii) kèm khoảng phân vị 95% riêng rẽ. Gọi là đảo chiều rõ trên mẫu mới nếu cả hai khoảng của chênh lệch AP cùng nằm hẳn về phía dấu dự đoán. Đây là tiêu chuẩn mô tả cục bộ, các khoảng chưa hiệu chỉnh cho nhiều so sánh.
- Giữ kết quả tách riêng khỏi 48 quỹ đạo đã xem. Xác nhận bằng điều kiện đầu mới chỉ kiểm tra độ lặp trong cùng bộ mô phỏng, cùng họ ngoại lực và cùng định nghĩa đợt.

## Bổ sung trước khi xem dữ liệu mới

Sau khi khởi động tiến trình mô phỏng nhưng trước khi đọc bất kỳ dữ liệu nào từ các seed 500–531, nhóm phản biện cho biết nếu học lại hệ số trên nhóm D(t) ≤ 0,20 thì kết quả ở 48 quỹ đạo có thể thay đổi. Do vậy thêm **một phép đối chứng phụ riêng**. Chỉ dùng các thời điểm D(t) ≤ 0,20 của tập khớp cũ 100–105 để tính lại trung bình, độ lệch chuẩn và hệ số mô hình hai biến với cùng mức phạt. Trên các thời điểm đủ điều kiện của 32 quỹ đạo mới, so AP mô hình này với hai mô hình cố định bằng cùng các mẫu bootstrap trên. Dự đoán biến bổ sung có ích nếu khớp riêng cho đúng nhóm dự báo. Không dùng đối chứng phụ để thay đổi hai mô hình chính hoặc tiêu chuẩn đảo chiều.
