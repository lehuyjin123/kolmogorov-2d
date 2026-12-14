# Dự báo lúc dòng chảy bắt đầu tiêu tán năng lượng mạnh

Một báo động có thể dự đoán đúng rằng dòng chảy sắp tiêu tán nhiều năng lượng nhưng đã quá trễ để báo trước lúc đợt đó bắt đầu. Thí nghiệm này tách hai câu hỏi ấy trong mô phỏng Navier–Stokes hai chiều. Khi thay đổi nhẹ cách khuấy, liệu theo dõi **mức giảm năng lượng của một thành phần chuyển động quy mô lớn** có hữu ích hơn chỉ theo dõi biên độ hiện tại?

## Kết quả nổi bật với mô hình dự báo mới

[Phép thử hai cực đại](onset/README.md) tách thời gian cần còn yên khỏi thời gian cần xảy ra một đợt mới. Ở lần kiểm tra độc lập trên 1.090 đợt, AP trung bình đạt 0,8047 so với 0,7614 khi học nhãn trực tiếp trên cùng lịch sử bốn đại lượng. [Tám lần học](onset/replication/results.json) và [hướng dẫn kiểm tra](onset/REPRODUCE.md) được lưu riêng. Những kết quả bên dưới trình bày quá trình xây dựng định nghĩa cảnh báo, ban đầu chỉ dùng một hoặc hai biến.

## Kiểm tra mở rộng trên workstation

[288 quỹ đạo ở lưới 64²](scale/README.md) và [384 quỹ đạo lưới 96²](scale/refinement/README.md) bổ sung cho các thí nghiệm CPU bên dưới. Với 96 quỹ đạo học và 96 quỹ đạo kiểm tra tại ε = 0,10, nếu chỉ chấm lúc D ≤ 0,20, thêm mức giảm năng lượng **làm giảm AP 0,04704** khi huấn luyện ở mọi thời điểm nhưng **tăng AP 0,01025** khi giới hạn cả lúc huấn luyện. Trên lưới mịn, hai hiệu là −0,03977 và +0,01141. Khi dùng ngưỡng đã khóa từ tập học, số đợt bắt được chỉ tăng từ 224 lên 225 trên 291. Cần phân biệt lợi ích xếp hạng với lợi ích ra quyết định.

## Các thử nghiệm ban đầu trên CPU

**Khi chấm ở mọi thời điểm, thêm mức giảm năng lượng giúp xếp hạng thời điểm cảnh báo tốt hơn trên cả hai tập kiểm tra độc lập có 48 và 32 quỹ đạo.** Nếu chỉ chấm lúc dòng chảy đang dưới hoặc đúng ngưỡng tiêu tán, ưu thế này biến mất. Dữ liệu mới chưa xác nhận được hiệu ứng đảo chiều rõ rệt mà lần phân tích đầu gợi ý.

Nhiều thời điểm mô hình biên độ đánh giá là nguy cơ cao thực ra đang nằm trong một đợt mạnh. Để kiểm tra ảnh hưởng của chúng, hai cách chấm dưới đây cùng sử dụng điểm số do hai mô hình cố định tạo ra. AP là chỉ số xếp hạng dự báo, càng cao càng tốt.

1. Chấm ở mọi thời điểm, kể cả khi tốc độ tiêu tán D đã cao.
2. Chỉ chấm lúc D ≤ 0,20. Có thể áp dụng điều kiện này ngay khi phát báo nếu có phép đo D. Không cần biết diễn biến tương lai. Điều kiện này giữ nguyên toàn bộ các lần bắt đầu cần dự báo do quy ước mỗi đợt mới phải có ít nhất 2 đơn vị thời gian yên tĩnh trước đó.

Trong [phân tích bổ sung](sensitivity.json) sau khi đã xem 48 quỹ đạo, chênh lệch điểm AP của mô hình thêm mức giảm năng lượng so với mô hình biên độ là **+0,0218** khi chấm cả 23.904 thời điểm. Khi bỏ 839 thời điểm có D cao, mô hình biên độ đạt 0,2525 còn mô hình hai biến đạt 0,2055. Chênh lệch chuyển thành **−0,0471** với khoảng bootstrap 95% [−0,0782, −0,0137]. Cả hai cách vẫn có 118 đợt mới.

![Tác động của cách chọn thời điểm đánh giá đến thứ tự hai mô hình](eligibility.png)

### Kiểm tra trên 32 quỹ đạo chưa dùng

[Kế hoạch xác nhận](confirmation.md) đặt trước hai cách chấm, sử dụng 32 điều kiện đầu mới, giữ nguyên hệ số của cả hai mô hình. Có 65 đợt mới trong các quỹ đạo này. Hàng cuối là đối chứng phụ, bổ sung khi mô phỏng đã bắt đầu và trước khi xem dữ liệu mới. Mô hình hai biến ở hàng đó được khớp lại trên 2.811 thời điểm có D ≤ 0,20 trong chính 6 quỹ đạo học ban đầu.

| Thời điểm khớp → thời điểm chấm | Số dự báo | AP biên độ | AP thêm mức giảm năng lượng | Chênh lệch AP và khoảng bootstrap 95% |
|---|---:|---:|---:|---:|
| Tất cả → tất cả | 15.936 | 0,04995 | 0,08377 | +0,03383 [0,01997, 0,05252] |
| Tất cả → D ≤ 0,20 | 15.344 | 0,26526 | 0,26000 | −0,00526 [−0,06617, 0,04710] |
| D ≤ 0,20 → D ≤ 0,20 | 15.344 | 0,26526 | 0,27600 | +0,01074 [0,00446, 0,01655] |

Khoảng ở hàng thứ hai chứa 0 nên **không đạt tiêu chí xác nhận đảo chiều**. Hiệu giữa hai mức tăng AP ở hàng 1 và 2 là +0,03908 [−0,00040, 0,08978]. Đối chứng phụ gợi ý nên chọn dữ liệu học phù hợp với lúc cần dự báo. Chênh lệch giữa chính hai mô hình hai biến ở hàng 3 và 2 là +0,01600 [−0,03312, 0,07296], còn nhiều bất định.

Các khoảng trên chỉ lấy mẫu lại tập kiểm tra. Trong [phân tích thay cả tập huấn luyện](refit/README.md) trên 48 quỹ đạo trước đó, khoảng chênh lệch AP khi khớp và chấm ở D ≤ 0,20 mở rộng thành [−0,0259, 0,0274]. Để kiểm tra hiệu quả của đặc trưng bổ sung, cần tăng số quỹ đạo huấn luyện độc lập.

**Ý nghĩa của cách chọn mẫu.** Nếu đo được D theo thời gian thực, có thể bỏ qua các thời điểm D đã cao ngay từ lúc phát báo. Như vậy nguồn dữ liệu mà hệ thống cần sẽ khác. [Đối chứng dùng trực tiếp D trong mô hình](baselines/README.md) trên 48 quỹ đạo cho thấy thêm mức giảm năng lượng vào mô hình đã có cả A và D làm AP thay đổi −0,0011 khi dùng mọi thời điểm. Mức tăng +0,0218 ở trên chỉ áp dụng khi mốc so sánh dùng riêng A.

## Kết quả khi chấm ở mọi thời điểm

Trong lần lặp trên 48 quỹ đạo mới, theo dõi mức giảm năng lượng giúp xếp hạng thời điểm cảnh báo tốt hơn khi đánh giá toàn bộ quỹ đạo. Với ngưỡng chặt, mô hình bổ sung vẫn bỏ sót 103 trong 118 đợt.

Mỗi quỹ đạo có 498 thời điểm dự báo. Mỗi thời điểm được gắn nhãn dương nếu một đợt mới bắt đầu sau hơn 1 và không quá 2 đơn vị thời gian. Các đơn vị này thuộc mô hình, không quy đổi sang giây.

| Tập kiểm tra | Số đợt mới / số dự báo | AP dùng biên độ | AP thêm mức giảm năng lượng | Chênh lệch AP và khoảng bootstrap 95% |
|---|---:|---:|---:|---:|
| Lực ban đầu, 10 quỹ đạo | 44 / 4.980 | 0,0702 | 0,1002 | +0,0300 [0,0175, 0,0656] |
| Thành phần lực phụ 10%, 10 quỹ đạo | 23 / 4.980 | 0,0459 | 0,0576 | +0,0116 [−0,0012, 0,0268] |
| Lặp độc lập với lực phụ 10%, 48 quỹ đạo | 118 / 23.904 | 0,0622 | 0,0840 | +0,0218 [0,0118, 0,0389] |

AP (*average precision*) đo khả năng xếp hạng. Để tính AP, sắp các thời điểm từ điểm cảnh báo cao đến thấp. Mỗi lần gặp một dự báo trúng, tính tỷ lệ dự báo đúng từ đầu danh sách đến vị trí đó, rồi lấy trung bình các tỷ lệ vừa tính. AP cao hơn là tốt hơn. AP phụ thuộc tần suất sự kiện nên so hai mô hình trên cùng tập kiểm tra. Không thể quy mọi chênh lệch giữa hai mức lực cho sự thay đổi của cơ chế vật lý.

![Chênh lệch AP giữa hai mô hình và độ bất định](gain.png)

## Vì sao cảnh báo có thể đúng mà vẫn muộn?

[Farazmand và Sapsis (2017)](https://doi.org/10.1126/sciadv.1701533) tìm thấy một dấu hiệu báo trước liên quan đến độ lớn A của thành phần Fourier vận tốc (1,0). Họ xem xác suất tốc độ tiêu tán D vượt ngưỡng trong một khoảng tương lai. [Nghiên cứu tiếp theo năm 2019](https://doi.org/10.1103/PhysRevE.100.033110) dùng ngưỡng D = 0,20 và độ trễ khoảng 1–2 đơn vị ở Re = 40. Thí nghiệm này dùng các mốc đó nhưng đổi cách chấm. Một đợt **mới** bắt đầu khi D vượt 0,20 sau ít nhất 20 mẫu liên tiếp ở hoặc dưới mốc này, tương đương 2 đơn vị. Chỉ chấm một lần cho mỗi đợt.

Trong 10 quỹ đạo đầu có lực phụ, mô hình chỉ dùng A phát 80 cảnh báo khi áp dụng ngưỡng chặt đã chọn trên tập khớp. Cả 80 lần D đều cao trong cửa sổ tương lai, nhưng 77 lần D đã cao ngay lúc phát báo. Không lần nào trúng thời điểm bắt đầu theo định nghĩa trên. Mô hình thêm mức giảm năng lượng bắt 1/23 đợt với 66 báo nhầm. Ngưỡng chặt được chọn theo phân vị điểm, không tối ưu cho thời điểm bắt đầu.

![Ví dụ diễn biến D và A trên quỹ đạo 200 có lực phụ](timeline.png)

Trong ví dụ trên, tại t = 66 ta có D ≈ 0,175 và A ≈ 0,315. Đến t = 67,2, D vượt ngưỡng. Dùng mốc A < 0,4 có thể báo lúc t = 66. Dùng mốc chặt hơn A < 0,215 chỉ báo từ t = 67, quá muộn theo tiêu chí cần báo trước hơn một đơn vị. Đây là một đoạn minh họa chọn sau khi xem dữ liệu.

## Kiểm tra cảnh báo trên 48 quỹ đạo mới

Hai hàng đầu giữ ngưỡng điểm thuộc 2% cao nhất của tập khớp. Hai hàng sau là phép kiểm tra phụ đã chọn sau lần phân tích đầu và trước lần lặp. Mốc A < 0,4 lấy từ bài năm 2017. Mỗi dự báo sai được đếm riêng, kể cả khi nhiều lần báo sai liên tiếp cùng liên quan đến một đợt.

| Quy tắc | Số lần báo | D đã cao khi báo | D cao trong cửa sổ tương lai | Trúng đợt mới / 118 | Báo nhầm theo tiêu chí đợt mới |
|---|---:|---:|---:|---:|---:|
| Chỉ A, ngưỡng 2% | 314 | 310 | 314 | 0 | 314 |
| A và mức giảm năng lượng, ngưỡng 2% | 261 | 187 | 244 | 15 | 246 |
| A < 0,4 | 1.064 | 736 | 912 | 101 | 963 |
| A < 0,4 và D ≤ 0,20 | 328 | 0 | 225 | 101 | 227 |

Lọc bỏ các lần báo khi D đã cao giúp loại 736 cảnh báo. Việc giữ nguyên 101 lần trúng là hệ quả của định nghĩa nhãn. Nếu D đang cao thì không thể có 2 đơn vị yên tĩnh trước một đợt mới trong cửa sổ đang xét. Quy tắc sau lọc báo trước **85,6% số đợt**, nhưng chỉ **30,8% số lần báo** trúng đợt mới. Quy tắc này dùng thêm thông tin D hiện tại và mốc cảnh báo khác. Kết quả chưa cho phép so sánh công bằng hiệu quả vận hành giữa các mô hình ở cùng ngân sách báo nhầm.

## Thiết kế và tính độc lập

- Dòng chảy không nén được trong hình vuông tuần hoàn cạnh 2π, độ nhớt ν = 1/40. Lực theo chiều ngang bằng `[sin(4y) + ε sin(5y)] / √(1 + ε²)`, với ε bằng 0 hoặc 0,10. Hệ số chuẩn hóa giữ cường độ căn trung bình bình phương của ngoại lực như nhau. Công suất lực truyền vào dòng chảy vẫn có thể thay đổi.
- Tích phân phương trình độ xoáy bằng phương pháp giả phổ Fourier, lọc 2/3 và tích phân Runge–Kutta bậc ba với nhân tử tích phân cho phần tuyến tính. Lưới chính 64 × 64, bước 0,02. Mỗi điều kiện đầu ngẫu nhiên đã được chuẩn hóa về cùng động năng. Bỏ qua 150 đơn vị đầu rồi quan sát 500 đơn vị, cách nhau 0,1.
- D = ν nhân trung bình không gian của bình phương độ xoáy. A là độ lớn hệ số Fourier vận tốc tại (1,0). Cặp hai mode liên hợp tương ứng đóng góp A² vào động năng. Đặc trưng bổ sung là `A²(t−1) − A²(t)`, dương khi năng lượng cặp này giảm. Nó không xác định năng lượng chuyển đi đâu.
- Cả hai mô hình hồi quy logistic dùng cùng 6 quỹ đạo có lực ban đầu để khớp, tổng cộng 28 lần bắt đầu trong 2.988 cửa sổ. Ngưỡng phát báo được đặt riêng cho từng mô hình tại phân vị 98% điểm trên tập khớp. Tần suất báo và báo nhầm trên dữ liệu mới có thể khác nhau. AP dùng toàn bộ xếp hạng, độc lập với mốc 98% này.
- [Kế hoạch đầu](protocol.md) được viết sau một quỹ đạo chạy thử riêng, trước khi phân tích các quỹ đạo chính. Tập kiểm tra dùng 10 điều kiện đầu khác, mỗi điều kiện chạy ở cả hai mức lực. [Kế hoạch lặp](replication.md) được viết sau khi thấy kết quả đầu. Hệ số và ngưỡng giữ nguyên khi chuyển sang 48 điều kiện đầu chưa dùng, chỉ kiểm tra mức lực phụ 10%. Hai kế hoạch đều là ghi chép nội bộ.
- Khoảng 95% lấy phân vị 2,5 và 97,5 từ 2.000 mẫu bootstrap nguyên quỹ đạo, giữ cặp dự báo của hai mô hình. Các cửa sổ gần nhau có thể phụ thuộc mạnh. Khoảng này phản ánh biến động giữa các điều kiện đầu với bộ hệ số đã cho. Nó chưa tính bất định do khớp lại mô hình, sai số mô phỏng hoặc lựa chọn giả thuyết.

## Kiểm tra số và phạm vi kết luận

[Kiểm tra độc lập](checks.json) cho sai số cực đại 4,11 × 10⁻¹⁵ với nghiệm dòng song song có ngoại lực, 8,44 × 10⁻¹⁵ với hạng đối lưu giải tích và phần dư bảo toàn năng lượng do đối lưu dưới 10⁻¹⁶. Trên sáu ca ngắn tại t = 1, khi đổi lưới từ 64² sang 96² và bước từ 0,02 xuống 0,005, sai khác tương đối lớn nhất của trường độ xoáy là 0,083% theo chuẩn L². Khi chỉ giảm bước thời gian trên lưới 64², bậc hội tụ quan sát được xấp xỉ 3.

Ở bốn điều kiện đầu 300–303 chạy dài, D trung bình là 0,11284 trên lưới 64² và 0,11224 trên lưới 96² với bước thời gian giảm một nửa. Hai mức phân giải ghi nhận lần lượt 10 và 9 đợt mới. Mức tăng AP tương ứng là 0,0384 và 0,0379. Bốn quỹ đạo ở mỗi độ phân giải chưa đủ để xác nhận hội tụ thống kê của các đợt hiếm. Phép kiểm tra nhãn, tính độc lập với dữ liệu tương lai và các chỉ số đã chạy thành công trên 78 quỹ đạo chính. Quỹ đạo chạy thử không tính vào các kết quả này.

Đây là thí nghiệm số 2D trên một họ ngoại lực. Nó không cho phép suy ra kết quả về kỳ dị 3D, dự báo hiện tượng ngoài thực địa hay tính mới học thuật. Một kiểm tra chặt hơn sẽ thay đổi cả bước sóng và pha của thành phần phụ, dùng thêm nhiều điều kiện đầu ở lưới mịn và cố định ngân sách cảnh báo giữa các phương pháp.

Đã kiểm tra lại ba chênh lệch trên 32 quỹ đạo mới bằng [chương trình CUDA chạy trên ba GPU](gpu/README.md). Mỗi phép thử có 200.000 lượt lấy mẫu lại. Kết luận về dấu và độ bất định giữ nguyên.

## Chạy lại

Thư mục [runs](runs/) lưu từng chuỗi quan sát dưới dạng NumPy nén. Mỗi tệp có mảng `rows` gồm bốn cột D, A, động năng E và công suất ngoại lực P, kèm siêu dữ liệu. Không cần chạy lại mô phỏng nếu chỉ muốn kiểm tra phân tích. Đã dùng Python 3.12.10 trên CPU, các phiên bản thư viện nằm trong [requirements.txt](requirements.txt).

Chạy từ thư mục này để đọc dữ liệu đã lưu, tính lại báo cáo và kiểm tra.

```powershell
python -B verify.py
python -B analyze.py
python -B diagnose.py
python -B recheck.py
python -B audit.py
python -B sensitivity.py
python -B confirm_scores.py
python -B plots.py
```

Để tạo lại toàn bộ chuỗi số, chạy ba lệnh sau trước nhóm lệnh trên. Các lệnh ghi đè tệp có cùng tên. Có thể sao chép thư mục sang chỗ khác để giữ lại lần chạy gốc. Sai khác nhỏ giữa thư viện FFT và CPU có thể khiến các quỹ đạo hỗn loạn tách xa nhau sau thời gian dài.

```powershell
python -B simulate.py --workers 2
python -B repeat.py --workers 2
python -B confirm.py --workers 2
```

- [metrics.json](metrics.json) và [trajectories.csv](trajectories.csv) lưu hệ số, kết quả kiểm tra đầu và số liệu theo từng điều kiện đầu.
- [diagnostic.csv](diagnostic.csv) tách các lần dự báo D cao khỏi lần báo trước đợt mới.
- [replicate.json](replicate.json) và [replicate.csv](replicate.csv) lưu kết quả lặp độc lập và so sánh độ phân giải.
- [sensitivity.json](sensitivity.json) lưu phân tích bổ sung. [confirmation.json](confirmation.json) báo kết quả trên 32 quỹ đạo riêng theo [kế hoạch xác nhận](confirmation.md).
- [audit.py](audit.py) tính lại nhãn và AP theo công thức thứ hai, đồng thời kiểm tra việc thay đổi dữ liệu tương lai không làm thay đổi đặc trưng quá khứ.
