# Chọn mô hình từ 11 mẫu gần nhất

[Thiết kế](protocol.md) · [Tất cả phương án](metrics.csv) · [Ngưỡng](cutoffs.csv) · [Từng mức nhiễu](detail.csv) · [Chạy thử](../demo/adaptive.py)

Trong lần kiểm tra này, mỗi quỹ đạo trải qua bốn đoạn liên tiếp ở mức nhiễu 0%, 1%, 5% và 10% độ lệch chuẩn mỗi kênh, theo thứ tự xáo ngẫu nhiên. Chương trình dự báo không biết thứ tự này. Không đặt lại lịch sử ở biên giữa hai đoạn. Đặt ngưỡng trên 192 quỹ đạo riêng chứa 581 đợt và kiểm tra trên 384 quỹ đạo khác chứa 1.076 đợt.

## Quyết định khi không biết mức nhiễu

Tại mỗi thời điểm, chia từng kênh cho độ lệch chuẩn trên tập học. Trên 11 mẫu gần nhất của bốn kênh, tính 36 trị tuyệt đối của sai phân bậc hai x(t) − 2x(t−0,1) + x(t−0,2). Lấy trung vị chia cho 0,67448975 × √6. Với tín hiệu nền tuyến tính và nhiễu Gauss độc lập cùng độ lệch chuẩn, phương sai của sai phân bậc hai bằng 6 lần phương sai nhiễu. Độ cong của tín hiệu thật và các cửa sổ chồng nhau làm đây chỉ là một ước lượng gần đúng.

Nếu ước lượng nhỏ hơn 0,025 thì dùng mô hình học sạch. Còn lại dùng mô hình học thêm nhiễu. Ngưỡng phát báo riêng cho ba khoảng, tách ở 0,025 và 0,075. Ngân sách đặt trước là 0,10 báo giả trên 100 thời điểm mỗi khoảng. Trong kiểm tra, chương trình chỉ đọc 11 mẫu gồm cả hiện tại, không đọc tương lai hoặc chuỗi sạch.

| Cách dự báo | Bắt được trên 1.076 | Báo giả | Tỷ lệ bắt đợt |
|---|---:|---:|---:|
| Chọn mô hình từ quan sát, ba ngưỡng | 567 | 164 | 52,70% |
| Luôn học thêm nhiễu, cùng ba khoảng | 538 | 159 | 50,00% |
| Luôn học sạch, cùng ba khoảng | 461 | 165 | 42,84% |
| Luôn học thêm nhiễu, một ngưỡng | 539 | 159 | 50,09% |
| Luôn học sạch, một ngưỡng | 420 | 146 | 39,03% |
| Dùng mức nhiễu thật để chia ba khoảng | 563 | 164 | 52,32% |

Hai hàng đầu là phép so chính. Việc chọn mô hình bắt thêm **29 đợt** và phát thêm **5 báo giả** trên 191.232 thời điểm. Chênh lệch tỷ lệ bắt đợt là +2,70 điểm phần trăm [0,18, 6,43]. Cận dưới dương nhưng gần 0. Chênh lệch báo giả trên 100 thời điểm là +0,00261 [−0,00889, 0,01726]. Khoảng từ 5.000 lần lấy mẫu lại cả tập đặt ngưỡng và tập kiểm tra, giữ nguyên các mô hình. Hàng dùng mức thật áp quy tắc cố định theo mức, không phải cận trên lý thuyết.

Khi có nhiễu 0% và 1%, cách thích nghi bắt thêm lần lượt 20 và 10 đợt so với luôn dùng mô hình học với nhiễu. Ở 5% bị mất một đợt, ở 10% không thay đổi. Trong [ma trận phân nhóm](results.json), các hàng tương ứng 0%, 1%, 5% và 10%, các cột là dự đoán thấp, vừa và cao. Không nên ngoại suy sang nhiễu có tương quan, dịch chuẩn cảm biến hoặc động lực học có độ cong lớn hơn.

## Tái lập

Chạy `python -B check.py` để dựng lại nhãn, tín hiệu, độ nhiễu ước lượng, các khoảng bất định, mọi quyết định và 70 trường hợp đặt ngưỡng. Lệnh `python -B ../demo/verify_adaptive.py` so bản suy luận Python tiêu chuẩn trên 3.120 cửa sổ, gồm toàn bộ 731 lần báo trong bộ chấm. Chạy `python3 -B switch.py` trong môi trường [mô phỏng](../REPRODUCE.md) để tính lại. Muốn tạo lại chuỗi, dùng bản sao trống dữ liệu block và chạy `python3 -B collect_mixed.py` với bộ giải fine.

Tệp measurements.npz ghi thứ tự đoạn, thang nhiễu thực, thang ước lượng, hai loại điểm, nhãn và điều kiện cho phép báo. Tệp decisions.npz ghi các quyết định và kết quả lấy mẫu lại. Dòng 0 của từng mảng lấy mẫu là ước lượng gốc.
