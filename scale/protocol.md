# Kiểm tra khi tăng dữ liệu huấn luyện

Kế hoạch nội bộ trước khi mô phỏng các seed mới. Câu hỏi xuất phát từ lần thử cũ với sáu quỹ đạo học. Khi mục đích là phát hiện đợt mới lúc D ≤ 0,20, thêm mức giảm năng lượng vào biên độ có còn cải thiện AP khi mô hình học từ tập lớn hơn không?

- Giữ cùng phương trình, bước thời gian 0,02, lưới 64², bỏ 150 và quan sát 500 đơn vị. Dùng cuFFT, CUDA, số thực 64 bit. So cả D, A, E, P với bộ giải CPU trên quỹ đạo ngắn trước khi chạy. Ngưỡng sai khác tuyệt đối tối đa tại t ≤ 1 là 10⁻⁸. Kiểm tra cân bằng năng lượng và giá trị hữu hạn trên từng quỹ đạo dài.
- Huấn luyện trên 96 seed 1000–1095, ngoại lực gốc. Kiểm tra chính trên 96 seed 2000–2095 tại ε = 0,10. Kiểm tra phụ dùng cùng 96 seed kiểm tra, ngoại lực gốc. Không dùng các tập mới để chọn đặc trưng hay ngưỡng. Phân chia ba GPU theo lô trộn đều giữa học và kiểm tra.
- Khớp logistic có phạt L2 như nghiên cứu trước. Hai phương án đặc trưng là A và A cùng A²(t−1) − A²(t). Chấm ở thời điểm nguyên 1…498, nhãn dương khi vượt 0,20 sau 20 mẫu yên trong khoảng (t+1, t+2]. Chỉ tiêu chính là AP của mô hình hai biến trừ AP mô hình một biến khi cả khớp và chấm đều giới hạn D(t) ≤ 0,20.
- Chỉ tiêu phụ gồm chênh lệch cùng loại khi khớp toàn thời gian, khi cho phép thêm D và biến thiên D, và khi chấm mọi thời điểm. Tính lại với nguồn huấn luyện ban đầu để kiểm tra tính phụ thuộc mẫu. Phân biệt chỉ số trên tập đã lọc và toàn tập.
- Lấy mẫu lại theo quỹ đạo, ghép cặp giữa hai mô hình, lấy lại cả 96 quỹ đạo học và 96 quỹ đạo kiểm tra. Dùng 2.000 lượt cho chỉ tiêu chính. Khoảng phân vị 95% hoàn toàn trên 0 mới ủng hộ giả thuyết cải thiện. Báo nguyên kết quả nếu khoảng chứa 0 hoặc đổi dấu. Không coi số lần lấy mẫu lại là lượng dữ liệu vật lý mới.
