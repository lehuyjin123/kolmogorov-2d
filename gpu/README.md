# CUDA cross-check of average precision

We resampled the 32 confirmation trajectories with replacement 200,000 times using fixed fits and shared draw indices across three comparisons. Each program ran concurrently on its own GPU. CUDA device order can differ from nvidia-smi.

| CUDA device | Training → evaluation | AP gain | 95% percentile interval |
|---|---|---:|---:|
| 0 · V100 | All → all | +0.03383 | [+0.02049, +0.05297] |
| 1 · P100 | All → D ≤ 0.20 | −0.00526 | [−0.06361, +0.04798] |
| 2 · P100 | D ≤ 0.20 → D ≤ 0.20 | +0.01074 | [+0.00428, +0.01629] |

Each row subtracts amplitude-only AP from AP with energy loss. Original differences agree with CPU estimates within 10⁻¹¹. Percentiles vary slightly with generator and draw count. All intervals condition on six training trajectories. The three rows share draws and add no new physical observations.

[Preparation](prepare.py) counts decisions and hits per trajectory at thresholds for 65 events. [The kernel](paired.cu) computes double-precision AP using 32 weights per draw. Draw zero uses unit weights. [Results](results.csv) include CUDA order, GPU, input, draw count, original difference and percentiles. The original Linux directory was `~/research/agent-room-20261213/bootstrap32`.

With simulation data available, run `python -B prepare.py` here. Copy the three counts files and paired.cu into one Linux directory. We used nvcc 11.5 without PyTorch.

```bash
/usr/bin/nvcc -O3 -gencode arch=compute_60,code=sm_60 -gencode arch=compute_70,code=sm_70 paired.cu -o paired
for id in 0 1 2
do
    ./paired "$id" "counts$id.bin" > "out$id.csv" &
done
wait
cat out0.csv out1.csv out2.csv > results.csv
```
