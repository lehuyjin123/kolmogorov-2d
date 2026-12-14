# Kế hoạch lặp độc lập

Đặt sau khi phân tích 26 quỹ đạo đầu và trước khi chạy các seed mới. Mục tiêu là tách độ bất định do ít sự kiện khỏi nhận xét ban đầu. Kế hoạch này cục bộ, chưa đăng ký công khai.

* Chạy riêng ε = 0,10, 48 seed mới từ 300 đến 347. Giữ nguyên Re, 64², Δt, thời gian bỏ qua, độ dài, cách đặt nhãn và mô hình đã khớp ở tập 100–105. Không gộp với 200–209. Đọc lại đúng hệ số và ngưỡng từ metrics.json. Chỉ số chính vẫn là AP của A và mức giảm A² trừ AP của A, 2.000 lần bootstrap theo quỹ đạo. Giữ báo cáo số lần phát hiện đợt mới và báo nhầm ở ngưỡng 2% ban đầu.
* Kiểm tra phụ do quan sát trễ ở lần đầu. Dùng quy tắc A(t) < 0,4 gợi từ bài năm 2017 và phiên bản thêm điều kiện D(t) ≤ 0,20. Đếm đợt mới bắt được, báo nhầm, số lần báo lúc D đã cao và số lần D cao trong cửa sổ đích. Điều kiện loại cảnh báo khi D đã cao không thể làm giảm số lần bắt được đợt mới do định nghĩa khoảng yên tĩnh 2 đơn vị. Câu hỏi thực nghiệm là lọc được bao nhiêu và cần bao nhiêu lần báo cho mỗi đợt mới.
* Chạy thêm 4 seed 300–303 ở 96² với Δt = 0,01 cho đối chiếu phụ với đúng 4 seed ấy ở 64². Báo trung bình D, số đợt và AP, không so khớp đường đi từng thời điểm sau thời gian dài. Đây là kiểm tra độ nhạy quy mô nhỏ, không phải chứng minh hội tụ thống kê.
