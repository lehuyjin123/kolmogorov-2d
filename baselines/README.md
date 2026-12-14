# Mức giảm năng lượng còn giúp dự báo khi biết độ tiêu tán hiện tại?

**Phân tích bổ sung sau khi xem kết quả chính.** Trên 48 quỹ đạo có lực phụ, lợi ích của mức giảm năng lượng phụ thuộc vào cách huấn luyện. Nếu đã dùng cả biên độ A và độ tiêu tán D, thêm mức giảm năng lượng làm AP thay đổi **−0,0011** khi dùng mọi thời điểm. Nếu chỉ học và dự báo khi D chưa vượt ngưỡng, mức thay đổi là **+0,0042**. Khoảng bootstrap của so sánh đầu gồm cả 0. Mức tăng ở so sánh sau còn nhỏ và cần kiểm tra độc lập.

## Vì sao cách chọn thời điểm quan trọng?

Đích dự báo giữ nguyên như [kế hoạch ban đầu](../protocol.md). D phải vượt 0,20 trong khoảng (t+1, t+2] sau 20 mẫu liên tiếp ở hoặc dưới 0,20, cách nhau 0,1 đơn vị thời gian. Nếu D(t) đã vượt ngưỡng thì t nằm trong 20 mẫu trước mọi thời điểm khởi phát có thể có của cửa sổ này. Vì thế một đợt mới theo định nghĩa trên không thể bắt đầu trong cửa sổ đó. Ta biết điều này ngay lúc dự báo.

Ba cách chấm cùng dùng các quỹ đạo kiểm tra 300–347 với ε = 0,10 và giữ đủ 118 đợt mới.

1. **Mọi thời điểm** dùng cả 2.988 mẫu huấn luyện và 23.904 dự báo. Có 118/23.904 ≈ 0,494% nhãn dương.
2. **Chỉ lọc khi dự báo** giữ nguyên hệ số và chỉ xếp hạng 23.065 dự báo có D(t) ≤ 0,20. Có 118/23.065 ≈ 0,512% nhãn dương. Đẩy 839 mẫu còn lại xuống cuối bảng cho AP giống hệt vì chúng đều âm.
3. **Lọc cả khi học và dự báo** bỏ 177 mẫu đã vượt ngưỡng ngay trong tập huấn luyện, khớp lại trên 2.811 mẫu còn đủ 28 đợt và chấm trên đúng 23.065 dự báo ở cách 2.

Hai cột có lọc đều cần đo D(t), kể cả khi hàm tính điểm chỉ dùng A. Muốn tách tác dụng của việc khớp lại, hãy so sánh hai cột này với nhau.

## Kết quả xếp hạng

A là biên độ Fourier vận tốc (1,0). Đặt **L = A²(t−1) − A²(t)** và **ΔD = D(t) − D(t−1)**. L dương khi năng lượng của cặp mode giảm. Dấu cộng trong bảng chỉ các biến đầu vào của hồi quy logistic.

| Biến dùng để tính điểm | AP mọi thời điểm | AP chỉ lọc khi dự báo | AP lọc cả khi học và dự báo |
| --- | ---: | ---: | ---: |
| A | 0,0622 | 0,2525 | 0,2525 |
| A + L | 0,0840 | 0,2055 | 0,2641 |
| D | 0,0395 | 0,1014 | 0,1014 |
| D + ΔD | 0,0416 | 0,1214 | 0,1187 |
| D + A | 0,1177 | 0,2338 | 0,2579 |
| D + A + L | 0,1166 | 0,2170 | 0,2621 |
| D + ΔD + A | 0,1167 | 0,2275 | 0,2581 |
| D + ΔD + A + L | 0,1166 | 0,2172 | 0,2626 |

Mức thay đổi AP do thêm L vào từng mô hình, kèm khoảng phân vị bootstrap 95%.

| Mô hình trước khi thêm L | Mọi thời điểm | Chỉ lọc khi dự báo | Lọc cả khi học và dự báo |
| --- | ---: | ---: | ---: |
| A | +0,0218 [0,0118 đến 0,0389] | −0,0471 [−0,0782 đến −0,0137] | +0,0115 [0,0070 đến 0,0155] |
| D + A | −0,0011 [−0,0087 đến 0,0079] | −0,0168 [−0,0286 đến −0,0066] | +0,0042 [0,0005 đến 0,0072] |
| D + ΔD + A | −0,0001 [−0,0084 đến 0,0093] | −0,0103 [−0,0261 đến 0,0037] | +0,0045 [0,0004 đến 0,0080] |

**Điều gì đổi khi khớp lại?** Trên cùng 23.065 thời điểm, khớp lại mô hình A + L nâng AP thêm 0,0586 [0,0279 đến 0,0871]. Hệ số trên thang đo gốc giải thích cách mô hình thay đổi thứ tự. Bỏ hệ số tự do, điểm cũ là `−7,65 A + 34,14 L`. Điểm khớp lại là `−20,11 A + 5,87 L`. Mô hình mới giảm mạnh trọng số tương đối của L. Với A đơn lẻ, hệ số vẫn âm nên xếp hạng không đổi. Đây là mô tả của mô hình trên bộ mô phỏng này, chưa xác định cơ chế truyền năng lượng.

## Cách kiểm tra

- Sáu quỹ đạo 100–105 với ε = 0 dùng để chuẩn hóa và khớp hệ số, tách biệt với toàn bộ quỹ đạo kiểm tra. Cùng hàm mất mát và phạt L² như [phân tích chính](../analyze.py). Hai mô hình gốc dùng lại hệ số đã lưu khi chưa lọc tập học. Các biến chỉ lấy từ t và t−1. Chương trình so với dữ liệu cắt ngay tại t ở ba mốc trên từng quỹ đạo, đồng thời đối chiếu nhãn bằng một cách tính khác.
- AP tính chung trên mọi dự báo được chấm. Cùng 2.000 mẫu bootstrap có hoàn lại theo nguyên quỹ đạo cho mọi mô hình và mọi hiệu số. Mỗi mẫu rút 48 quỹ đạo, giữ nguyên các cặp so sánh, kể cả những quỹ đạo khác nhau về số thời điểm đủ điều kiện. Mã kiểm tra AP của việc lọc và việc đẩy xuống cuối trùng nhau ở từng lần rút.
- Khoảng phân vị chỉ phản ánh dao động giữa quỹ đạo kiểm tra với hệ số đã khớp. Chưa tính độ bất định do chỉ có 28 đợt học, lựa chọn phân tích sau khi thấy kết quả, thử nhiều phép so sánh hoặc sai số mô phỏng. Chưa có cơ sở để chọn mô hình tốt nhất cho một ngân sách báo nhầm cụ thể.

Chạy `python -B baselines/compare.py` từ thư mục `kolmogorov-2d` với các tệp mô phỏng, `metrics.json` và `replicate.json` đã có. [Mã phân tích](compare.py) dùng CPU một luồng và chỉ ghi [kết quả](results.json) trong thư mục này. Ba nhóm `raw`, `demote_high` và `refit_eligible` tương ứng với ba cột trong bảng. Các hiệu số được tính trước khi làm tròn.
