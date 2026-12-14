# Dự báo lúc đợt tiêu tán bắt đầu bằng hai cực đại

**Phát hiện chính.** Trên 384 quỹ đạo kiểm tra độc lập với 1.090 đợt mới, học hai cực đại của tín hiệu tiêu tán giúp xếp hạng cảnh báo tốt hơn học trực tiếp nhãn có hoặc không có đợt mới. Qua tám tập huấn luyện riêng, AP trung bình tăng từ 0,7614 lên 0,8047. Chênh lệch **+0,0433** có khoảng bootstrap 95% **[0,0307, 0,0558]**. Mức tăng xuất hiện ở cả tám tập học. Đây là kết quả trên một phương trình, một quy tắc phát hiện và các mô hình cụ thể.

[Kế hoạch ban đầu](protocol.md) · [Đề cương kiểm tra lại](replication/protocol.md) · [Kết quả từng lần học](replication/metrics.csv) · [Kiểm tra độc lập](audit.json) · [Cách chạy](REPRODUCE.md)

![Kết quả qua tám tập học mới](replication.png)

## Tại sao phải dự báo hai giá trị?

Một đợt được ghi nhận khi D vượt 0,20 sau 20 mẫu liên tiếp không vượt ngưỡng. Cần phát hiện lần bắt đầu trong khoảng hơn 1 đến đúng 2 đơn vị thời gian kể từ quyết định. Mỗi 0,1 đơn vị có một mẫu. Dự đoán đúng rằng D sẽ cao vào 1,5 đơn vị sau vẫn có thể quá muộn nếu đợt đó bắt đầu chỉ 0,3 đơn vị sau.

Ví dụ dưới đây lấy từ seed 4000 ở ε = 0,10. Cùng một đợt bắt đầu lúc 155,3. Dự báo lúc 154 còn trước 1,3 đơn vị, đúng yêu cầu. Đến 155 vẫn chưa có mẫu nào vượt ngưỡng nhưng đã muộn. Màu vàng đánh dấu giai đoạn cần giữ yên, màu xanh đánh dấu giai đoạn cần có lần vượt ngưỡng. Hình vẽ diễn biến thực sau khi biết kết quả.

![Cùng một đợt nhìn từ hai thời điểm quyết định](example.png)

## Quy tắc chính xác trên chuỗi rời rạc

Chỉ ra quyết định ở D(t) ≤ c với c = 0,20. Đánh số mẫu so với t. Gọi h là vị trí gần nhất có D > c trong chín mẫu −9…−1, lấy −10 nếu không có. Đặt a = max(11, h + 21). Vị trí này tính được ngay tại t. Đặt U = max D trên các mẫu 1…a−1 và V = max D trên các mẫu a…20.

**Có đợt mới trong cửa sổ khi và chỉ khi U ≤ c và V > c.** Nếu có đợt bắt đầu ở j thì j phải từ a đến 20. Bất cứ lần vượt nào ở các bước từ 1 đến j−1 đều nằm trong 20 mẫu yên bắt buộc nên không thể xảy ra. Chiều ngược lại, khi điều kiện trên đúng, lấy j là mẫu vượt đầu tiên từ a trở đi. Các bước 1…j−1 đều yên. Lần vượt đã biết trước t gần nhất cũng cách j ít nhất 21 bước, nên j có đủ 20 mẫu yên. Nếu không có lần vượt nào trong chín bước đã xét, các mẫu xa hơn không ảnh hưởng vì j ≥ 11.

Quy tắc dùng hai giá trị **thật** để tạo nhãn học. Lúc dự báo, hai mô hình hồi quy chỉ đọc thông tin hiện có để ước lượng Û và V̂. Điểm xếp hạng là min(c−Û, V̂−c). Đây là khoảng cách có dấu tới điều kiện gần bị vi phạm nhất theo từng trục, không phải xác suất đã hiệu chỉnh. Quy tắc đúng cả khi U = c và V > c, khi đó biên bằng 0. Không dùng dấu biên để tính nhãn thật.

## Dữ liệu và mô hình

Dòng chảy Kolmogorov 2D tuần hoàn dùng cùng [phương trình và bộ giải](../README.md) như trước. Tập học được mô phỏng ở ε = 0, lưới 64² và bước 0,02. Kiểm tra chính thay đồng thời ngoại lực thành ε = 0,10 và lưới thành 96² với bước 0,01. Không thể tách riêng hiệu ứng đổi lưới và đổi ngoại lực từ phép so chính. Mỗi quỹ đạo bỏ 150 đơn vị đầu, ghi tiếp 500 và xét t nguyên từ 1 đến 498. Các quyết định D(t) > 0,20 luôn có nhãn âm theo định nghĩa nên bỏ ở cả khớp lẫn chấm.

D là tốc độ tiêu tán, A là biên độ mode (1,0), E là động năng và P là công suất ngoại lực. Đầu vào gồm bốn đại lượng ở hiện tại và bốn độ trễ 0,1, 0,2, 0,5 và 1,0, thêm 16 chênh lệch so với hiện tại và a, tổng 37 biến. Chỉ số a phụ thuộc chín mẫu D quá khứ. Dữ liệu chính xác như trong bộ giải. Chưa có nhiễu cảm biến hay trễ chuyển tin trong thử nghiệm chính.

XGBoost CPU với độ sâu 4, tốc độ học 0,06, hist 256 bin, L2 = 1. Cùng 37 biến cho tất cả phương án chính. Hai bộ hồi quy bình phương sai số dùng 240 cây mỗi bộ. Bộ phân loại logistic dùng 240 cây, đối chứng thứ hai dùng 480 cây. Một hồi quy khác dự đoán trực tiếp min(c−U,V−c) và một đối chứng chỉ xếp theo V̂. Không tìm siêu tham số trên các tập kiểm tra. Chênh lệch AP đánh giá thứ tự dự báo.

## Lần đầu với một bộ học

96 quỹ đạo học 1000–1095, kiểm tra trên 96 điều kiện đầu mới 4000–4095 cho mỗi ngoại lực. Khoảng 95% lấy mẫu lại theo quỹ đạo kiểm tra 5.000 lần với mô hình cố định. Các hàng dùng lại cùng seed.

| ε | Đợt | AP phân loại | AP hai cực đại | Chênh lệch AP và khoảng 95% |
|---|---:|---:|---:|---:|
| 0,10, chính | 302 | 0,7811 | 0,8125 | +0,0315 [−0,0058, 0,0663] |
| 0 | 309 | 0,7644 | 0,7770 | +0,0126 [−0,0319, 0,0568] |
| 0,25 | 124 | 0,7089 | 0,8021 | +0,0933 [0,0160, 0,1697] |

Lần đầu chưa đạt tiêu chí chính. Không chuyển kết quả phụ ở ε = 0,25 thành kết luận chính. Khi chỉ dùng D và quá khứ của D, cả hai phương án đều kém hơn hẳn tại ε = 0,10. AP hai cực đại là 0,3216, dưới bộ phân loại 0,3425. Cần biết điều kiện quan sát trước khi chọn cách học. [Toàn bộ kết quả ban đầu](metrics.csv)

## Lặp với tám tập học

768 quỹ đạo học mới tách thành 8 bộ, mỗi bộ 96 quỹ đạo. Kiểm tra trên cùng 384 quỹ đạo mới, có 182.961 quyết định đủ điều kiện trong 191.232 thời điểm. Tất cả 1.090 đợt có thể được báo trong tập đủ điều kiện. Mỗi mô hình được tính AP riêng, sau đó lấy trung bình qua tám bộ. Tám lần học dùng chung tập chấm nên không nhân số đợt lên tám lần.

| Cách học | AP trung bình | Lợi thế AP của hai cực đại so với hàng này | Đợt báo đúng trung bình | Báo giả trung bình |
|---|---:|---:|---:|---:|
| Nhị phân 240 cây | 0,7614 | +0,0433 [0,0307, 0,0558] | 1.041,6 | 1.730,6 |
| Nhị phân 480 cây | 0,7706 | +0,0341 [0,0217, 0,0466] | 1.046,1 | 1.748,4 |
| Hồi quy trực tiếp biên | 0,7789 | +0,0258 [0,0120, 0,0408] | 1.038,5 | 1.618,6 |
| Chỉ xếp theo V̂ | 0,2837 | +0,5210 [0,5018, 0,5401] | 932,0 | 1.592,8 |
| Hai cực đại | **0,8047** | — | 1.045,8 | 1.626,5 |

Hai cột cuối dùng ngưỡng đặt riêng từ điểm trong mẫu học, mục tiêu một báo giả trên 100 đơn vị có quyết định. Cùng một ngân sách danh nghĩa nhưng số báo giả thực tế khác nhau. Trung bình mô hình hai cực đại giảm 104,1 báo giả và tăng 4,1 đợt báo đúng so với nhị phân 240 cây. So với nhị phân 480 cây thì số bắt được lại ít hơn 0,4 đợt. Các chênh lệch này là mô tả phụ, không có cam kết lợi ích ở mọi ngưỡng.

Mỗi lượt bootstrap lấy lại tám bộ học và 384 quỹ đạo chấm độc lập có hoàn lại. Cùng một mẫu chấm được dùng cho tất cả mô hình và tất cả bộ học. Gộp đồng hạng, tính lại AP có trọng số rồi lấy trung bình theo số lần mỗi bộ học được lấy. Khoảng chính thuộc về chênh lệch trung bình, không dự đoán một lần học bất kỳ. Chỉ có tám bộ học, nên xem thêm độ nhạy khi bỏ một bộ. Khi làm vậy, mức tăng trung bình còn trong khoảng 0,04228 đến 0,04403. [Chi tiết](replication/results.json)

## Đặt ngưỡng trên dữ liệu riêng

[Thí nghiệm thêm với 576 quỹ đạo](calibration/README.md) dùng lại mô hình đầu ở ba mức nhiễu. Với nhiễu bằng 1% độ lệch chuẩn từng kênh, mô hình hai cực đại bắt thêm 73 đợt trên 1.053, đồng thời có thêm 19 báo giả. Nâng nhiễu lên 5% thì chênh lệch tỷ lệ bắt đợt còn −0,38 điểm phần trăm với khoảng 95% chứa 0. [Bản thảo tiếng Anh](../../output/pdf/Forecasting-burst-onset.pdf) trình bày cả thử nghiệm bổ sung sau đây.

[Thử huấn luyện với nhiễu](noise_training/README.md) trên 96 quỹ đạo cũ rồi kiểm tra với 576 quỹ đạo mới cho thấy một đánh đổi. Tỷ lệ bắt đợt ở nhiễu 5% tăng 20,44 điểm phần trăm, còn ở mức sạch giảm 5,00 điểm phần trăm. Bộ phân loại cũng hưởng lợi khi thêm nhiễu trong lúc học. Thử với [chương trình Python không cần thư viện ngoài](demo/README.md).

## Phạm vi đóng góp

Nghiên cứu của [Farazmand và Sapsis](https://pmc.ncbi.nlm.nih.gov/articles/PMC5609843/) đã nghiên cứu tín hiệu báo trước đợt tiêu tán mạnh trong dòng chảy Kolmogorov. [Công trình về học máy cho sự kiện cực đoan](https://www.mdpi.com/1099-4300/21/10/925) cũng đã dùng hệ này và thảo luận cách đánh giá. [Một nghiên cứu năm 2019](https://link.aps.org/pdf/10.1103/PhysRevE.100.033110) dùng cực đại tiêu tán trong khoảng tương lai. Giá trị có thể kiểm tra ở đây là tách điều kiện không vượt sớm khỏi điều kiện vượt đúng khoảng, đưa ra chứng minh cho quy tắc 20 mẫu và kiểm tra định lượng trên dữ liệu mới. Chưa xác minh tính mới trên toàn bộ tài liệu khoa học.

Đây là dự báo quan sát trên mô phỏng hai chiều. Hệ số phụ, ngưỡng, điều kiện đầu, độ phân giải và thiết kế cửa sổ đều cụ thể. Chưa kiểm tra trên dữ liệu phòng thí nghiệm. Không suy ra thuật toán này thắng mọi mô hình, giải được Navier–Stokes 3D hay chứng minh khả năng AI tự nâng cấp.

## Kiểm tra cuối khi không biết độ nhiễu

Trong [thử nghiệm tự chọn mô hình](adaptive/README.md), một quy tắc dùng trung vị sai phân bậc hai của 11 mẫu giúp phát hiện thêm 29 đợt trong 1.076 đợt và tăng 5 báo giả so với mô hình học thêm nhiễu được dùng cố định. Quá trình kiểm tra dùng 576 quỹ đạo mới. Lợi ích 2,70 điểm phần trăm có cận dưới 0,18 điểm, cần thử thêm với lỗi cảm biến có tương quan trước khi khái quát hóa.
