# Đối chiếu AP bằng CUDA trên workstation

Từ 32 quỹ đạo xác nhận, giữ nguyên mô hình và lấy mẫu lại nguyên quỹ đạo có hoàn lại 200.000 lần. Cùng chỉ số lượt lấy mẫu cho ba phép so sánh. Không có thêm dữ liệu vật lý mới. Cả ba chương trình chạy đồng thời, mỗi chương trình trên một GPU. Thứ tự thiết bị CUDA có thể khác thứ tự trong nvidia-smi.

| Thiết bị theo CUDA | Huấn luyện → đánh giá | Chênh lệch AP | Khoảng phân vị 95% |
|---|---|---:|---:|
| 0 · V100 | Tất cả → tất cả | +0,03383 | [+0,02049, +0,05297] |
| 1 · P100 | Tất cả → D ≤ 0,20 | −0,00526 | [−0,06361, +0,04798] |
| 2 · P100 | D ≤ 0,20 → D ≤ 0,20 | +0,01074 | [+0,00428, +0,01629] |

Mỗi hàng lấy AP của mô hình có thêm mức giảm năng lượng trừ AP chỉ dùng biên độ. Chênh lệch gốc khớp kết quả CPU trong vòng 10⁻¹¹. Các phân vị thay đổi nhẹ do bộ sinh số và số lần lấy mẫu khác. Các khoảng vẫn có điều kiện trên cùng sáu quỹ đạo học. Không cộng ba hàng thành 600.000 mẫu độc lập.

[prepare.py](prepare.py) tính số dự báo và số trúng theo từng quỹ đạo tại mỗi ngưỡng tương ứng 65 sự kiện. [paired.cu](paired.cu) dùng 32 trọng số cho mỗi lần lấy mẫu, tính AP ở độ chính xác kép. Lượt 0 đặt trọng số bằng 1 để đối chiếu. [results.csv](results.csv) ghi thứ tự CUDA, tên GPU, tệp đầu vào, số lượt, chênh lệch gốc và hai phân vị. Tệp tại máy Linux nằm trong `~/research/agent-room-20261213/bootstrap32`.

Chạy `python -B prepare.py` trong thư mục này sau khi có dữ liệu mô phỏng. Đưa ba tệp counts và paired.cu vào cùng thư mục trên workstation. Đã dùng nvcc 11.5, không yêu cầu PyTorch. Lệnh chạy lại trên Linux với cấu hình tương ứng như sau.

```bash
/usr/bin/nvcc -O3 -gencode arch=compute_60,code=sm_60 -gencode arch=compute_70,code=sm_70 paired.cu -o paired
for id in 0 1 2
do
    ./paired "$id" "counts$id.bin" > "out$id.csv" &
done
wait
cat out0.csv out1.csv out2.csv > results.csv
```
