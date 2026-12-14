# Thử dự báo từ 11 mẫu gần nhất

Từ thư mục này chạy `python -B forecast.py`. Không cần GPU, NumPy, XGBoost hay mạng. Chương trình đọc đúng hai mô hình cây đã lưu, kiểm tra mã băm, tính 37 đặc trưng từ 11 mẫu và áp ngưỡng đã đặt từ bộ hiệu chỉnh riêng. Giữ cấu trúc thư mục của gói dữ liệu.

[Ví dụ](example.csv) là đoạn từ t = 153 đến t = 154 của seed 4000, ngoại lực ε = 0,10 trên lưới 96². Chương trình không đọc tương lai. Dự báo cực đại sớm 0,19245 và cực đại muộn 0,26152 cho điểm 0,00755. Vì điểm vượt 0,00262, mô hình phát báo. Đợt mới thực tế bắt đầu ở t = 155,3. Đây là ví dụ minh họa đã biết kết quả, không dùng nó để ước lượng tỷ lệ đúng.

```sh
python -B forecast.py example.csv --model clean --noise 0
python -B forecast.py example.csv --model augmented --noise 0.05
```

Tham số noise chọn ngưỡng giả định mức nhiễu. Chương trình không tự thêm nhiễu vào tệp người dùng. Mỗi tệp có dòng tiêu đề time,D,A,E,P và đúng 11 dòng dữ liệu tăng dần cách 0,1 đơn vị, kết thúc tại thời điểm nguyên. D, A, E, P phải có cùng chuẩn hóa như [mô phỏng](../README.md). Mô hình clean hỗ trợ 0, 0.01 và 0.05. Mô hình augmented hỗ trợ thêm 0.10. Không so số báo bằng hai mô hình trong ví dụ trên vì ngưỡng khác nhau. Kết quả là quyết định theo ngân sách danh nghĩa 0,10 báo giả trên 100 thời điểm. Điểm không phải xác suất.

[Kiểm tra số học](verify.py) dùng NumPy để tạo lại các cửa sổ từ dữ liệu lưu. Chạy `python -B verify.py` để so mã suy luận thuần Python với dự báo XGBoost trên từng cửa sổ lấy mẫu. [Chi tiết](checks.json). Bộ đọc được viết riêng cho các tệp cây hồi quy có nhánh số của thí nghiệm, không phải bộ nạp mô hình đa dụng. Chỉ dùng cho nghiên cứu.

## Khi chưa biết mức nhiễu

Chạy `python -B adaptive.py example.csv`. [Quy tắc tự chọn](../adaptive/README.md) ước lượng mức nhiễu từ 11 mẫu và chọn giữa hai mô hình với ngưỡng riêng. Lệnh `python -B verify_adaptive.py` cần NumPy và dữ liệu lưu để kiểm tra lại 3.120 cửa sổ, gồm cả 731 lần báo. [Kết quả đối chiếu](adaptive-check.json).
