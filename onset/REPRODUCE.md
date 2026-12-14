# Kiểm tra và chạy lại

Tất cả lệnh bắt đầu từ thư mục onset, trừ khi có ghi đổi thư mục. Giữ bản dữ liệu gốc riêng nếu tích phân lại. Các tệp .npz chỉ chứa mảng và siêu dữ liệu, đọc với allow_pickle=False. Không cần GPU nếu chỉ chấm lại các kết quả đã lưu.

## Kiểm tra nhanh

```sh
python -B audit.py
python -B figures.py
```

[audit.py](audit.py) đọc các chuỗi của cả hai giai đoạn, xác minh SHA-256, tìm lần vượt từ chính chuỗi D, kiểm tra lại thời gian quyết định, U, V, nhãn và số báo. So sánh 73 điểm AP và 40 điểm AP có trọng số với scikit-learn, tính độc lập trọng số bootstrap theo cả hai chiều và so từng kết quả. Các hình lấy từ chính mảng và bảng CSV. [audit.json](audit.json) lưu sai số lớn nhất.

## Chấm lại

Môi trường workstation dùng Python 3, NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2, XGBoost 3.2.0 và Linux. Dùng thư mục riêng cho phiên bản khác. Bộ giải và mô hình cây có thể cho khác biệt số khi đổi thư viện. Kiểm tra độc lập bằng scikit-learn cũng đã chạy trên Windows. Dùng Matplotlib để tạo hình.

```sh
python3 -B test_new.py
cd replication
python3 -B repeat_fit.py --score-only --workers 4
```

Muốn khớp lại, chạy `python3 -B fit.py` trước test_new.py và bỏ cờ --score-only khi chạy repeat_fit.py. Các lệnh huấn luyện sử dụng CPU. Các mô hình ban đầu lưu ở [models](models/) với mã băm trong [locked.json](locked.json). Tám lần học lại lưu điểm dự báo từng mẫu thay vì lưu thêm 40 mô hình. Lệnh chấm lại sẽ ghi đè các bảng tương ứng.

## Tạo lại mô phỏng

Dùng bản sao cây thư mục, không có các tệp dữ liệu sẽ được sinh lại. Trước hết biên dịch bộ giải solver theo [hướng dẫn lưới 64²](../scale/README.md). Tạo hoặc giữ lại ba lô fit của thí nghiệm ban đầu. Chạy trên Linux với một V100 và hai P100 hoặc điều chỉnh kiến trúc CUDA và chỉ số thiết bị theo phần cứng. Từ thư mục onset chạy theo thứ tự dưới đây. simulate_new.py biên dịch bộ giải fine mà generate.py dùng lại. generate.py gọi nvidia-smi để kiểm tra nhiệt độ giữa các lô.

```sh
python3 -B simulate_new.py
python3 -B fit.py
python3 -B test_new.py
cd replication
python3 -B generate.py
python3 -B repeat_fit.py --workers 4
cd ..
python3 -B audit.py
python3 -B figures.py
```

## Bản đồ dữ liệu

- set_EE_i.npz là một lô trong tập kiểm tra đầu. EE là ε nhân 100, i là số GPU. block_gg_i.npz trong replication chứa tám nhóm học gg = 00…07 và bốn nhóm kiểm tra 08…11. Trường seeds cho thứ tự điều kiện đầu. obs có dạng [32,5001,4] theo thứ tự D, A, E, P, mẫu cách nhau 0,1 đơn vị.
- pred_EE.npz lưu thời điểm t nguyên, group từ 0 đến 95 tương ứng seed 4000 + group, các nhãn, U và V thật và điểm từng mô hình. Cột all dùng cả bốn đại lượng, D dùng riêng lịch sử D. Điểm binary là logit.
- replication/predictions_i.npz chứa dự đoán của bộ học i trên tất cả các thời điểm đủ điều kiện. Trường seed đã là seed tuyệt đối. tags ghi tên từng hàng của scores và thresholds. Báo khi điểm lớn hơn ngưỡng. Cột group của metrics.csv trong replication đánh số từ 0, nhãn trong hình từ 1.
- replication/crossed.npz có ap theo thứ tự bộ học × mô hình × lượt và combined theo lượt × mô hình. Dòng 0 là điểm gốc, tiếp theo là 5.000 mẫu lại. [Hàm draws](replication/repeat_fit.py) sinh lại trọng số theo seed 2612136000.
- Trong các tệp JSON, bộ ba ước lượng và khoảng luôn ghi theo thứ tự điểm, cận 2,5%, cận 97,5%. Khoảng do lấy mẫu lại chỉ phản ánh mô hình lấy mẫu và điều kiện mô phỏng đã chọn.

## Các phép kiểm tra tiếp theo

- [Hiệu chỉnh ngưỡng với nhiễu](calibration/README.md) có thêm 576 quỹ đạo. Kiểm tra bằng `python -B calibration/check.py`.
- [Huấn luyện với nhiễu](noise_training/README.md) có thêm 576 quỹ đạo. Kiểm tra bằng `python -B noise_training/check.py`.
- [Chạy thử mô hình](demo/README.md) chỉ dùng Python tiêu chuẩn. Lệnh kiểm tra `python -B demo/verify.py` cần NumPy.
- [Bản thảo](../../output/pdf/Forecasting-burst-onset.pdf) được dựng từ [paper.py](paper.py) bằng ReportLab 5.1.3 và kiểm tra bằng pypdf 7.3.1 trên Windows có Calibri, Georgia và Consolas. Chạy `python -B paper.py` với cây thư mục đầy đủ. Số trong phần diễn giải được viết theo lần chạy gốc. Không tự động dùng nội dung đó cho một bộ dữ liệu mới.
