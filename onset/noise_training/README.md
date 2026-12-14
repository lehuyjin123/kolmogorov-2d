# Đánh đổi giữa dữ liệu sạch và khả năng chịu nhiễu

[Kế hoạch trước khi chạy](protocol.md) · [Bảng đầy đủ](metrics.csv) · [Các khoảng 95%](results.json) · [Thử dự báo](../demo/README.md)

Thí nghiệm trước cho thấy chỉ đổi cách đặt ngưỡng chưa đủ để phục hồi số đợt bắt được khi cảm biến có nhiễu. Ở đây thêm nhiễu ngay từ lúc huấn luyện cả hai họ mô hình. Mỗi chuỗi học gốc có tám bản, hai bản cho mỗi mức 0%, 1%, 2,5% và 5% độ lệch chuẩn riêng của kênh. Trọng số mỗi bản là 1/8. Đây vẫn là 96 quỹ đạo học, không nhân số điều kiện đầu lên tám lần.

Dùng 192 quỹ đạo mới chứa 538 đợt để đặt ngưỡng, 384 quỹ đạo mới khác có 1.081 đợt để chấm. Ngân sách danh nghĩa là 0,10 báo giả trên 100 lần ra quyết định. Đặt lại ngưỡng cho từng mô hình và mức nhiễu. Báo giả tính trên toàn bộ 191.232 thời điểm. Bảng dưới so cùng kiến trúc hai cực đại.

| Nhiễu kiểm tra | Đợt bắt được, học sạch | Đợt bắt được, học thêm nhiễu | Báo giả, học sạch → học thêm nhiễu | Chênh tỷ lệ bắt đợt, điểm phần trăm |
|---|---:|---:|---:|---:|
| **5%** | 371 | 592 | 206 → 193 | **+20,44 [14,53, 26,78]** |
| 0% | 720 | 666 | 201 → 192 | −5,00 [−8,79, −2,62] |
| 1% | 677 | 664 | 209 → 188 | −1,20 [−5,70, 2,97] |
| 10% | 259 | 491 | 197 → 190 | +21,46 [14,78, 25,94] |

**Kết quả chính ở 5%.** Tỷ lệ bắt đợt tăng từ 34,32% lên 54,76%. Tức là bắt thêm 221 đợt, đồng thời ít hơn 13 báo giả trong mẫu chấm này. Khoảng của chênh số báo giả trên 100 thời điểm [−0,04393, 0,02772] chứa 0, nên chưa kết luận được giảm báo giả. Ở phép đo sạch, mô hình học với nhiễu lại bắt ít hơn 54 đợt. Các mức dùng chung quỹ đạo và nhiễu chuẩn tắc sau khi co giãn.

**Đối chứng quan trọng.** Bộ phân loại nhị phân 240 cây cũng hưởng lợi từ huấn luyện nhiễu. Tại 5%, số đợt bắt được tăng từ 427 lên 612, báo giả giảm từ 226 xuống 214. So hai mô hình đều học với nhiễu, hai cực đại bắt ít hơn 20 đợt và báo giả ít hơn 21. Khoảng 95% của chênh tỷ lệ bắt đợt là [−7,30, 3,94] điểm phần trăm. Ở mức này kết quả mạnh nhất thuộc về cách huấn luyện, chưa phân biệt được mô hình nào tốt hơn.

Các khoảng dùng 5.000 lượt lấy mẫu lại cả tập đặt ngưỡng và tập chấm theo quỹ đạo, giữ nguyên mô hình. XGBoost khớp lại trên số dòng lớn hơn, với dữ liệu đo bị nhiễu và yêu cầu đồng thời đủ điều kiện theo D sạch và D đo được. Không tách được hoàn toàn tác dụng của từng thay đổi. Chưa thử nhiễu tương quan theo thời gian, độ trễ hoặc lệch chuẩn hệ thống.

## Tái lập

Từ thư mục này, chạy `python -B check.py` để kiểm tra mảng, nhãn, toàn bộ điều kiện D quan sát, các khoảng và 96 trường hợp đặt ngưỡng. Chạy `python3 -B augment.py --train` rồi `python3 -B augment.py --test` trên bản sao có dữ liệu và phiên bản thư viện như [hướng dẫn](../REPRODUCE.md). Muốn tạo lại quỹ đạo, chạy `python3 -B collect_new.py` trên bản sao trống các tệp block_??_?.npz và có bộ giải fine.

pred_??.npz lưu điểm thô, nhãn, điều kiện báo, ngưỡng và kết quả lấy mẫu lại. Dòng đầu tiên trên chiều lấy mẫu là ước lượng gốc. [Mã suy luận thuần Python](../demo/forecast.py) đọc hai tệp aug_U.json và aug_V.json để dùng mô hình hồi quy này.
