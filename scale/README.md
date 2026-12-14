# Khi nào nên học cách cảnh báo?

**Mô hình có thể xếp hạng kém hơn sau khi nhận thêm thông tin nếu ta huấn luyện nó ở cả những lúc không bao giờ phát cảnh báo.** Đây là kết quả trên một mô phỏng 2D. Để tách hiệu ứng của việc chọn mẫu khỏi hiệu ứng của tín hiệu mới, chúng tôi thay đổi thời điểm huấn luyện và giữ nguyên từng thời điểm kiểm tra.

## Thiết kế và chỉ tiêu chính

[Kế hoạch trước khi chạy](protocol.md) · [Kết quả đầy đủ](results.json) · [Kiểm tra độc lập](audit.json) · [Xác nhận trên lưới mịn](refinement/README.md)

Từ 96 quỹ đạo học có ngoại lực gốc, khớp hai mô hình logistic có phạt L2. Cả hai dùng biên độ A của mode (1,0). Mô hình thứ hai biết thêm L = A²(t−1) − A²(t). L có thể âm. Đây là độ giảm của phần năng lượng thuộc cặp mode tương ứng, không phải độ giảm của toàn bộ năng lượng dòng chảy.

Mỗi quỹ đạo có 498 thời điểm quyết định. Mốc dương là lúc có đợt tiêu tán mới trong (t+1, t+2], định nghĩa bởi lần đầu D > 0,20 sau 20 mẫu liên tiếp D ≤ 0,20 cách nhau 0,1. Do đó D(t) > 0,20 loại trừ nhãn dương theo định nghĩa. Nếu có thể quan sát D ngay lúc ra quyết định, ta có thể bỏ qua những thời điểm này. Không dùng tương lai để lọc. Tập học có 298 đợt trong 47.808 quyết định, còn 45.440 quyết định sau lọc.

**Kết quả ở ε = 0,10.** Có 96 quỹ đạo kiểm tra mới với 261 đợt. Trong số 47.808 thời điểm quyết định, 45.446 thời điểm đủ điều kiện. Chỉ tiêu chính ở hàng cuối.

| Lúc khớp | Lúc chấm | AP chỉ A | AP với A và L | Chênh AP và khoảng 95% |
|---|---|---:|---:|---:|
| Tất cả | Tất cả | 0,04910 | 0,07346 | +0,02435 [0,01665, 0,04198] |
| Tất cả | D ≤ 0,20 | 0,24911 | 0,20207 | −0,04704 [−0,07311, −0,01648] |
| D ≤ 0,20 | D ≤ 0,20 | 0,24911 | 0,25936 | **+0,01025 [0,00445, 0,01605]** |

AP là trung bình độ chính xác tại các hạng chứa một lần dương tính, xếp theo điểm rủi ro giảm dần. Không thể diễn giải chênh lệch AP là tỷ lệ số đợt được cứu thêm. Không so trực tiếp mức AP của hàng đầu với hai hàng sau vì tập âm tính khác nhau. Hai hàng cuối so được trực tiếp. Chỉ việc khớp lại mô hình hai biến trên các thời điểm phù hợp đã tăng AP **0,05729** [0,02744, 0,08077] trên cùng tập chấm. Đây là phép so bổ sung.

Mỗi khoảng dùng 2.000 lần lấy mẫu lại có hoàn lại theo quỹ đạo, lấy lại cả tập huấn luyện và kiểm tra, khớp lại mô hình và giữ cùng mẫu cho hai vế của hiệu. [Dữ liệu từng lượt](bootstrap.npz) có sáu cột, tên ghi trong mảng labels. Khi nhiều bản sao của một quỹ đạo trùng điểm, tính một bước precision–recall với trọng số bằng số bản sao.

## Tại sao lại khác?

Vì hàm logistic đơn điệu, hai mô hình hai biến có thể xếp hạng bằng điểm −A + cL. Từ hệ số quy về đơn vị gốc, c = 4,842 khi học toàn thời gian và c = 0,470 khi chỉ học lúc D ≤ 0,20. Chênh lệch hơn mười lần cho thấy cách chọn mẫu có thể thay đổi mức ưu tiên của từng tín hiệu. Với một biến, cả hai mô hình luôn xếp A nhỏ trước nên cột AP chỉ A giống hệt giữa hai hàng cuối. Các hệ số mô tả cách xếp hạng, chưa giải thích cơ chế vật lý.

- Ở ngoại lực gốc, cùng 96 seed kiểm tra cho 312 đợt. Khớp và chấm khi D ≤ 0,20 cho mức tăng +0,00497 [0,00107, 0,00821]. Chỉ lọc lúc chấm cho mức giảm −0,06507 [−0,08810, −0,03944].
- Khi mô hình nền đã dùng A, D và D(t) − D(t−1), thêm L thay đổi AP +0,00284 ở ε = 0,10 và −0,00220 ở ε = 0. Lợi ích nhỏ và không nhất quán với mốc đối chiếu này.
- Dùng lại đúng sáu quỹ đạo học từ lần chạy CPU ban đầu, ở ε = 0,10 và lọc cả lúc khớp lẫn chấm, mức tăng là +0,00755. Không gộp với dữ liệu học mới.
- Mỗi mẫu là một điều kiện đầu ngẫu nhiên của cùng phương trình. Việc lấy mẫu lại ước lượng bất định theo cách sinh điều kiện đầu ấy. Không bao gồm sai số mô hình vật lý, chọn đặc trưng, lựa chọn ngưỡng hay thay đổi chế độ dòng chảy.

## Tái lập

Hai P100 và một V100 xử lý chín lô 32 quỹ đạo. Tính với cuFFT số thực 64 bit, lưới 64², bước 0,02, bỏ 150 và ghi 500 đơn vị thời gian. So D, A, E, P trên 4 seed × 2 ngoại lực × 11 mẫu đầu với CPU cho mỗi GPU. Sai số tuyệt đối lớn nhất 1,37 × 10⁻¹⁵ trở xuống. Sai lệch cân bằng năng lượng tích phân lớn nhất dưới 4,85 × 10⁻⁶. Kiểm tra ngắn không đảm bảo hai quỹ đạo hỗn loạn khớp từng điểm mãi về sau.

Trong thư mục này, dùng Python với NumPy ≥ 2.0 và SciPy. Để chỉ kiểm tra trên dữ liệu kèm theo, chạy hai dòng đầu. Hai dòng sau đây dùng để chạy lại bootstrap rồi kiểm tra các khoảng.

```sh
python -B evaluate.py --verify-only
python -B audit_scale.py
python -B evaluate.py --workers 14
python -B audit_scale.py
```

[audit_scale.py](audit_scale.py) tính nhãn trực tiếp, so cả bốn đặc trưng và khớp lại bằng Newton với tìm bước giảm hàm mất mát. So với BFGS và cách tính AP trong báo cáo, sai khác lớn nhất của 30 điểm AP là 1,12 × 10⁻¹⁶ trở xuống trên dữ liệu gốc.

Muốn tạo lại các chuỗi, dùng bản sao thư mục mới không có các tệp fit_?.npz, test_?.npz, base_?.npz. Giữ nguyên sáu tệp học cũ ở ../runs. Trên Linux có ba GPU và bộ công cụ phù hợp, chạy từ thư mục scale. Thay mã kiến trúc và số thiết bị nếu máy khác. Kết quả dài có thể khác do số học dấu phẩy động. Dùng tệp kiểm tra mới cho dữ liệu tạo lại.

```sh
nvcc -O3 -gencode arch=compute_60,code=sm_60 -gencode arch=compute_70,code=sm_70 solver.cu -lcufft -o solver
python3 -B launch.py
sha256sum fit_?.npz test_?.npz base_?.npz > batch.sha256
python3 -B evaluate.py --workers 14
```

