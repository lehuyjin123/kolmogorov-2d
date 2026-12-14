# Giới hạn báo động giả với phép đo có nhiễu

Sau khi quan sát lợi ích AP của hai cực đại trên tám lần học, thử một câu hỏi vận hành mới. Dùng nguyên mô hình ban đầu trong [locked.json](../locked.json), gồm hai cực đại, nhị phân 240 cây và nhị phân 480 cây. Không học thêm trên quỹ đạo kiểm tra. Không chọn mô hình theo kết quả phụ.

## Thiết kế

- 576 quỹ đạo mới, lưới 96² và ε = 0,10. Hai lô đầu, 192 seed 7000–7191 dùng đặt ngưỡng. Bốn lô sau, 384 seed 7192–7575 dùng chấm. Thời lượng, bước, nhãn và kiểm tra vật lý giữ như [lần lặp](../replication/protocol.md). Chỉ dùng dữ liệu học cũ để đo độ lệch chuẩn mỗi kênh.
- Cộng nhiễu Gauss có độ lệch chuẩn bằng 0%, 1% và 5% độ lệch chuẩn huấn luyện của từng kênh D, A, E, P. Nhiễu độc lập theo mẫu và kênh, dùng chung một ma trận nhiễu chuẩn tắc giữa các mô hình và các mức trên cùng quỹ đạo. Mỗi mẫu xuất hiện trong nhiều cửa sổ luôn có cùng nhiễu. Không cắt giá trị. Không huấn luyện lại theo nhiễu.
- Chỉ từ chuỗi đã thêm nhiễu mới tính đặc trưng và kiểm tra quyền phát báo tại D quan sát ≤ 0,20. Tất cả 498 thời điểm mỗi quỹ đạo được giữ khi tính số đợt và báo giả. Chân lý luôn từ D sạch, kể cả khi bị mất quyền phát báo vì đo sai.
- Chọn riêng ngưỡng mỗi mô hình và mức nhiễu trên tập đặt ngưỡng có cùng ngoại lực, lưới và mức nhiễu với lúc triển khai. Ngưỡng là điểm lớn thứ K+1 trong tập âm tính được phép báo với K = phần nguyên của số thời điểm nhân ngân sách chia 100. Chỉ báo khi điểm lớn hơn ngưỡng. Không sử dụng kết quả của tập chấm để chọn lại ngưỡng. Mỗi thời điểm báo là một quyết định.
- Chỉ tiêu chính là hiệu tỷ lệ bắt đợt giữa hai cực đại và nhị phân 240 cây ở nhiễu 1%, ngân sách **0,10 báo giả trên 100 đơn vị thời gian quyết định**. Báo kèm chênh lệch số báo giả trên 100 đơn vị và số báo giả thực tế, không khẳng định hai mức chi phí thực tế bằng nhau. Chỉ ủng hộ tăng tỷ lệ bắt đợt nếu khoảng phân vị 95% hoàn toàn trên 0. Các mức phụ 0,05, 0,25, 0,50 và 1,00. Đối chứng phụ gồm 480 cây, nhiễu 0% và 5%.
- 5.000 mẫu lại theo quỹ đạo, ghép cặp giữa mô hình, lấy lại cả tập đặt ngưỡng và tập chấm độc lập. Mỗi lượt tính lại ngưỡng trên phần đặt ngưỡng đã lấy lại. Cố định mô hình, một hiện thực nhiễu mỗi quỹ đạo. Không diễn giải thành bảo đảm tỷ lệ báo giả. Không trộn lẫn độ lệch chuẩn tín hiệu với phần trăm biên độ tức thời.
