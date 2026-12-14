# Huấn luyện với bản sao nhiễu có cứu được cảnh báo?

Đề cương sau thí nghiệm đặt ngưỡng. Giữ yêu cầu đợt mới, tham số XGBoost và quy trình đo như [lần kiểm tra cảm biến](../calibration/protocol.md). Ở mức 5% độ lệch chuẩn huấn luyện, cả hai mô hình học sạch chỉ bắt khoảng 31% đợt trong lần thử trước.

## Mẫu và can thiệp

- Giữ đúng 96 quỹ đạo học cũ. Mỗi quỹ đạo tạo tám bản quan sát gồm hai bản cho mỗi mức 0%, 1%, 2,5% và 5%. Dùng nhiễu chuẩn độc lập theo mẫu, kênh và bản sao, giữ nguyên thời gian để tính chênh lệch từ chuỗi có nhiễu. Độ lệch chuẩn mỗi kênh lấy từ dữ liệu sạch. Không đưa mức nhiễu vào mô hình. Mỗi bản sao có trọng số 1/8. Chỉ dùng thời điểm hợp lệ cả theo D sạch và D quan sát khi khớp mô hình tăng cường. Mục tiêu U, V và nhãn luôn dựa trên chuỗi sạch. Đối chứng là các mô hình học sạch đã lưu từ đầu.
- Chấm trên 576 quỹ đạo hoàn toàn mới ở ε = 0,10 lưới 96² với 192 quỹ đạo đặt ngưỡng 8000–8191 và 384 quỹ đạo kiểm tra 8192–8575. Đặt ngưỡng riêng như trước với ngân sách danh nghĩa 0,10 báo giả trên 100 thời điểm. Đánh giá mọi thời điểm với quyền báo quyết định từ D đo được. Cùng mẫu nhiễu chuẩn tắc giữa phương pháp, co giãn theo mức. Cộng nhiễu theo từng kênh như trong lúc học.
- Chỉ tiêu chính là hiệu tỷ lệ bắt đợt tại nhiễu 5% của hai cực đại khi học với bản sao nhiễu trừ khi học trên chuỗi sạch, cùng phương pháp đặt ngưỡng riêng. Chỉ ủng hộ lợi ích nếu khoảng 95% phía trên 0. Phải báo cả chênh lệch báo giả thực tế, không dùng ngưỡng tối ưu hậu kiểm. Các mức 0%, 1% và 10%, đối chiếu bộ phân loại nhị phân 240 cây và so sánh hai họ mô hình đều là phụ. Mức 10% vượt khoảng nhiễu huấn luyện.
- Dùng 5.000 lượt bootstrap ghép cặp cả tập đặt ngưỡng và tập kiểm tra. Mỗi lượt lấy lại cả quỹ đạo và tính lại ngưỡng như quy trình trước. Giữ mô hình cố định. Thí nghiệm không tách hoàn toàn tác dụng thêm nhiễu khỏi thay đổi số dòng học, tiêu chí chọn mẫu hợp lệ và phân vị các bin của XGBoost.
