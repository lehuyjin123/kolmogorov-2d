# Khi chỉ được báo giả khoảng một lần trên 1.000 thời điểm

[Kế hoạch trước khi chạy](protocol.md) · [Kết quả từng ngưỡng](metrics.csv) · [Khoảng bất định](results.json)

Dùng nguyên các mô hình ban đầu học trên 96 quỹ đạo, không gộp tám lần học của nghiên cứu kiểm tra lại. Mô phỏng thêm 576 quỹ đạo ở ε = 0,10 trên lưới 96². Dành 192 quỹ đạo với 567 đợt chỉ để đặt ngưỡng. Chấm trên 384 quỹ đạo khác với 1.053 đợt. Không dùng bất kỳ quỹ đạo nào trong 576 quỹ đạo này để học hệ số.

Dùng nhiễu Gauss độc lập có độ lệch chuẩn bằng tỷ lệ cho trước nhân độ lệch chuẩn từng đại lượng trên tập học. Mức 1% tương ứng độ lệch chuẩn nhiễu D khoảng 0,000379. Cả điều kiện được phép báo và các đặc trưng đều đọc cảm biến sau khi thêm nhiễu. Nhãn thật tính từ chuỗi sạch.

## Kết quả ở ngân sách 0,10 báo giả trên 100 thời điểm

| Nhiễu | Mô hình | Bắt được trên 1.053 | Báo giả trên 191.232 thời điểm | Tỷ lệ bắt đợt | Báo giả trên 100 |
|---|---|---:|---:|---:|---:|
| 0% | Nhị phân 240 cây | 579 | 175 | 54,99% | 0,0915 |
| 0% | Hai cực đại | 652 | 201 | 61,92% | 0,1051 |
| 1% | Nhị phân 240 cây | 557 | 177 | 52,90% | 0,0926 |
| 1% | Hai cực đại | 630 | 196 | 59,83% | 0,1025 |
| 5% | Nhị phân 240 cây | 332 | 141 | 31,53% | 0,0737 |
| 5% | Hai cực đại | 328 | 156 | 31,15% | 0,0816 |

**Ở mức 1% đã chọn trước**, hai cực đại bắt thêm 73 đợt và phát thêm 19 báo giả. Chênh lệch tỷ lệ bắt đợt là +6,93 điểm phần trăm [1,65, 11,05]. Chênh lệch báo giả trên 100 thời điểm là +0,00994 [−0,01307, 0,03556]. Cùng ngân sách đặt trước nhưng chi phí quan sát không bằng nhau. Không thể hứa mức trần báo giả cho tập mới.

**Ở mức 5%**, chênh lệch tỷ lệ bắt đợt còn −0,38 điểm phần trăm [−5,57, 4,73]. Có ba thời điểm dương bị loại ngay do đo nhầm D cao ở lúc cần báo. Đa phần số đợt bị bỏ lỡ không thể giải thích bằng riêng điều kiện này. Đây là phép so bổ sung. Các lần chấm mức nhiễu khác nhau dùng chung quỹ đạo và cùng ma trận nhiễu chuẩn tắc sau khi co giãn.

Ngưỡng chính là điểm âm tính đủ điều kiện lớn thứ 96 trong tập đặt ngưỡng, chỉ báo khi vượt hẳn ngưỡng đó. Mỗi trong 5.000 lượt bootstrap lấy mẫu lại độc lập từ hai bộ quỹ đạo, tính lại ngưỡng rồi mới chấm. Các mô hình dùng chung trọng số từng lượt. Khoảng chỉ phản ánh tập đặt ngưỡng và tập kiểm tra với mô hình cố định.

## Tái lập

Chạy `python -B check.py` để tính lại nhãn, 225 trường hợp đặt ngưỡng và toàn bộ khoảng bất định từ dữ liệu. Chạy `python3 -B assess.py` nếu muốn sinh lại dự báo bằng các mô hình đã lưu, với môi trường trong [hướng dẫn](../REPRODUCE.md). Muốn tạo lại chuỗi, chạy `python3 -B collect.py` trong bản sao không có các tệp block_??_?.npz, sau khi đã tạo bộ giải fine.

Trong scores_??.npz, points ghi điểm chưa áp điều kiện quan sát, gate ghi điều kiện, truth là nhãn thật. draws có các chiều mô hình × lượt lấy mẫu × ngân sách × đại lượng. Đại lượng cuối gồm số đợt bắt được, báo giả, tỷ lệ bắt đợt và số báo giả trên 100 thời điểm. Dòng 0 là kết quả gốc. Thứ tự mô hình và ngân sách lưu ở names và budgets.
