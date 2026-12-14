# Xác nhận trên lưới 96² và đếm số lần báo đúng

[Kế hoạch trước khi chạy](protocol.md) · [Hệ số đã khóa](frozen.json) · [Kết quả](results.json) · [Bảng báo động](alarms.csv)

96 điều kiện đầu mới, mỗi điều kiện chạy bốn lần với cường độ thành phần ngoại lực phụ ε khác nhau. Tổng cộng 384 quỹ đạo, mỗi quỹ đạo có 498 thời điểm dự báo. Lưới tăng từ 64² lên 96², bước thời gian giảm từ 0,02 xuống 0,01. Hệ số được học trên lưới cũ tại ε = 0 rồi giữ nguyên. Khớp và chấm lúc D ≤ 0,20. Các khoảng 95% lấy mẫu lại 5.000 lần theo quỹ đạo kiểm tra với mô hình cố định.

| ε | Số đợt | AP chỉ A | AP thêm L | Chênh lệch và khoảng 95% |
|---|---:|---:|---:|---:|
| **0,10** | 291 | 0,25046 | 0,26187 | **+0,01141 [0,00773, 0,01502]** |
| 0 | 330 | 0,25844 | 0,26351 | +0,00507 [0,00088, 0,00905] |
| 0,20 | 168 | 0,26375 | 0,27373 | +0,00998 [0,00425, 0,01594] |
| 0,30 | 79 | 0,22331 | 0,23624 | +0,01293 [0,00375, 0,02348] |

Tại ε = 0,10, chỉ tiêu chính lặp lại hiệu ứng trên lưới 64². Nếu khớp trên cả lúc D cao rồi chỉ chấm lúc D ≤ 0,20, việc thêm L lại làm AP giảm 0,03977, khoảng chênh lệch [−0,06675, −0,00895]. Khi mô hình đã dùng A, D và biến thiên D, thêm L chỉ thay đổi AP +0,00031 [−0,00379, 0,00518]. Vì vậy cần nêu rõ mốc đối chiếu. Ba hàng phụ dùng lại cùng các seed, chưa điều chỉnh cho nhiều phép thử. Đây là kiểm tra tính lặp lại của kết quả thống kê khi thay cả bước lẫn lưới, chưa phải phép xác định bậc hội tụ.

## Chênh lệch có đáng kể khi phải ra quyết định?

Cửa sổ dự báo là hơn 1 đến 2 đơn vị trước đợt mới. Mỗi lần báo ngoài cửa sổ là một báo giả, kể cả khi báo suýt trúng. Mỗi đợt chỉ có một thời điểm dương tính. So sánh trên 47.808 quyết định ở ε = 0,10, trong đó 45.379 thời điểm cho phép báo. Ngân sách mục tiêu là một báo giả trên 100 đơn vị thời gian quyết định.

| Cách chọn ngưỡng | Tín hiệu | Đợt bắt được trên 291 | Báo giả | Tỷ lệ bắt được |
|---|---|---:|---:|---:|
| Chọn sau khi biết thứ tự trên tập kiểm tra | A | 222 | 478 | 76,29% |
| Như trên | A và L | 227 | 478 | 78,01% |
| Khóa ngưỡng từ tập học | A | 224 | 481 | 76,98% |
| Như trên | A và L | 225 | 464 | 77,32% |

Chọn theo thứ tự của tập kiểm tra cho biết mô hình xếp hạng thế nào ở cùng số báo giả. Muốn dự báo trên dữ liệu chưa biết, cần dùng hai hàng cuối. Với ngưỡng đã khóa, thêm L bắt được thêm một đợt và giảm 17 báo giả. Khoảng 95% của chênh lệch tỷ lệ bắt đợt là [−2,62, +3,36] điểm phần trăm, của chênh lệch số báo giả trên 100 đơn vị là [−0,0774, +0,0021]. Cả hai đều chứa 0. **Lợi ích về AP chưa đủ để kết luận lợi ích vận hành ở mức ngân sách này.**

Ở ε = 0 với cùng 478 báo giả, A bắt 242 đợt, A và L bắt 240 đợt. Tại ε = 0,20 hai con số là 163 và 162, tại ε = 0,30 cả hai đều bắt 79/79. Đường xếp hạng thay đổi theo ngân sách. Bảng CSV ghi cả bốn mức ngân sách, năm mô hình và hai cách chọn ngưỡng. Cột mode nhận rank khi so hậu kiểm và deploy khi ngưỡng được học trước.

## Tái lập

Chạy `python -B score.py` từ thư mục này với dữ liệu kèm theo. Tệp comparisons.npz chứa các hiệu ghép cặp, dòng đầu là ước lượng trên dữ liệu gốc và 5.000 dòng sau là các mẫu lại. Cột additional_D đo lợi ích **của L khi đã có D**. Mô hình D_A dùng D, biến thiên D và A.

Muốn tích phân lại, dùng bản sao không có các tệp fine_??_?.npz và chạy `python3 -B launch_fine.py` trên hệ Linux CUDA ba GPU như ở [phần lưới 64²](../README.md). Chương trình tạo mã lưới mịn từ cùng nguồn CUDA, kiểm tra với CPU rồi mới tính mỗi lô. Trên dữ liệu gốc, sai số tuyệt đối ngắn hạn tối đa dưới 1,56 × 10⁻¹⁵, sai lệch cân bằng năng lượng tương đối dưới 2,42 × 10⁻⁶.
