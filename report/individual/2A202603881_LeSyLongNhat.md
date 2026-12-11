# Báo cáo Day 25 · Lập kế hoạch và điều khiển · Nhánh AV

- Họ tên: Lê Sỹ Long Nhật
- MSSV: 2A202603881
- Repo: https://github.com/LongNhat2kruoi/K5-L3-Track4-DAY25-LeSyLongNhat-2A202603881-AV
- Nhánh chính: AV. Bài thực hiện gồm các bonus MPC, safety filter và biểu đồ. Mức thử thách `tier` sẽ bổ sung sau khi có mã Key Coach.
- Nguồn số đo: `src/av/results.json` và `src/av/results/*.csv`. Tất cả kết quả là mô phỏng AI20K-AV-SIM; không phải thử nghiệm xe thật.

## Quy trình và tái lập

Kiểm chứng cuối: `pytest -q` đạt **25/25 test**, không skip; `verify.py --rerun` đạt **56/56 mục PASS**, gồm tái lập parking, quét trễ có MPC, tuning và eval có safety. PASS xác nhận triển khai và tính nhất quán/tái lập, không có nghĩa mọi ngưỡng hiệu quả rubric đều đạt. `git diff --check` không báo lỗi khoảng trắng.

Trong bài này, tôi chọn nhánh AV để khảo sát ảnh hưởng của trễ actuator đến bám đường. Phần triển khai nằm trong các khối TODO/bonus của `src/av/av_lab/solution.py`, giữ nguyên test, simulator, scaffold, runner, verifier, lưới quét và ngưỡng. Ba dự đoán được ghi bằng `run_lab.py predict` trước các thí nghiệm tương ứng. Tham số được chọn bằng 36 lượt trên 4 seed tuning tại trễ 0.1 s; không chọn lại theo seed eval.

Trong lần chạy đầu, `tune` và `park` chạy chồng thời gian, cùng đọc/ghi `results.json`, khiến các mục kết quả ghi đè nhau. Lệnh `eval` đầu tiên dừng vì thiếu mục `tune`, chưa chạy seed eval. Mục tuning nguyên vẹn do runner sinh được khôi phục từ bản lưu tạm bằng `run_lab.save`, gồm cả bộ đếm; số đo, dự đoán và nhật ký `runs.csv` được giữ nguyên. Sau đó toàn bộ thí nghiệm được chạy lại tuần tự bằng `all --mpc --safety`. Tôi ghi lại sự cố này vì thao tác khôi phục nằm ngoài quy trình CLI thông thường. Các số liệu dưới đây thuộc lần chạy tuần tự cuối, đã đối chiếu bằng `verify.py --rerun`.

Lệnh tái lập trong `src/av/`, dùng Python của `.venv` trên Windows:

```powershell
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe run_lab.py all --mpc --safety --mssv 2A202603881
.venv/Scripts/python.exe -m pip install matplotlib
.venv/Scripts/python.exe figures/plot.py
.venv/Scripts/python.exe verify.py --rerun
```

Trên bản clone đã có dự đoán, `all` giữ dự đoán và nối nhật ký. Nếu sửa `solution.py`, phải chạy lại toàn bộ, cập nhật báo cáo và kiểm tra; không dùng eval để chọn tham số. Môi trường thực nghiệm: Python 3.14.10, NumPy 2.5.5, pytest 9.2.0; matplotlib 3.11.2 chỉ dùng vẽ hình.

## 0. Dự đoán so với kết quả

| TN | Dự đoán nguyên văn | Đối chiếu và giải thích |
|---|---|---|
| C | Dự đoán A* tìm được đường cả 3 bãi, nhưng có thể chỉ bám thành công 2/3: bán kính fillet 3 m nhỏ hơn bán kính quay tối thiểu 4.57 m, nên xe có thể cắt góc dù đường hợp lệ. | Thực tế thành công 3/3, độ cong max 0.336 1/m. Đúng về tìm đường, quá bi quan về khả năng bám: còn khoảng trống để xe lệch cung mà không va chạm. |
| A | Dự đoán Stanley hỏng trước pure pursuit ở 30 m/s và trễ 0.3 s: xe đi 9 m trong thời gian trễ, lớn hơn khoảng cách tâm tới trục trước 1.4 m, trong khi pure pursuit nhìn trước 15 m. MPC bù trễ sẽ giảm CTE so với MPC không bù ở trễ 0.2 s. | Stanley hỏng từ 0.2 s ở v_set 23 và 30 m/s; pure pursuit hỏng từ 0.3 s ở cả ba tốc độ. Đúng về thứ tự, sai về mốc hỏng đầu tiên: so khoảng hình học không đủ dự báo ngưỡng ổn định. MPC bù trễ hoàn thành 9/9 lượt có trễ. |
| B | Dự đoán controller hoàn thành 4/4 seed ở trễ 0 s với CTE rms trung vị dưới 0.30 m; tham số chọn ở trễ 0.1 s có CTE tăng và có thể mất hoàn thành ở 0.2 hoặc 0.3 s vì phản hồi Stanley sửa sai muộn. Safety filter giảm đỉnh gia tốc ngang nhưng có thể tăng CTE khi cắt lệnh lái. | Trễ 0 s: 3/4 hoàn thành, CTE trung vị 0.384 m; trễ 0.1 s: 4/4; trễ 0.2 và 0.3 s: 0/4. Sai về 4/4 và ngưỡng CTE tại 0 s; đúng về suy giảm ở trễ lớn. Tuning tại 0.1 s không bảo đảm tối ưu tại 0 s, vì diễn tiến gặp traffic thay đổi. |

## 1. Động học và đỗ xe (TN C)

Bán kính quay trục sau: `R = L / tan(δ_max) = 2.8 / tan(0.55) = 4.567 m`, độ cong tương ứng `0.219 1/m`. Fillet mặc định 3 m có độ cong lý tưởng `1/3 = 0.333 1/m`, đạt ngưỡng hình học 0.40 1/m nhưng vượt độ cong quay trục sau. Vì vậy đường qua kiểm tra hình học chưa đủ bảo đảm bám được chính xác. Động học TODO dùng tâm xe, góc trượt `β = atan(0.5 tan δ)` và Euler, trong khi engine dùng tích phân trung điểm.

A* dùng 8 hướng, heuristic Euclid và không cắt góc. Sau làm phồng lưới, rút gọn đường chỉ khi toàn bộ footprint và hai biên dịch 0.3 m đều trống, rồi fillet và lấy mẫu mỗi 0.25 m. Bộ bám có sẵn chạy ở 1.5 m/s. Xe có thể lệch khỏi cung danh định và vẫn hoàn thành nếu còn khoảng trống; không suy ra rằng bán kính 3 m là khả thi chính xác với mọi bãi.

| Seed | Hợp lệ | Độ cong max (1/m) | Độ dài (m) | Tới đích | Va chạm | CTE max (m) |
|---|---|---|---|---|---|---|
| 4753774584836396886 | True | 0.285 | 30.879 | True | False | 0.296 |
| 18432968083759926223 | True | 0.336 | 31.317 | True | False | 0.351 |
| 7620508797127967393 | True | 0.330 | 39.470 | True | False | 0.345 |

Cả 3 bãi hoàn thành ở tốc độ đặt 1.5 m/s; đường dài 30.879–39.470 m, CTE bám lớn nhất 0.351 m. Cả ba đạt ngưỡng độ cong 0.40 1/m.

## 2. Trễ actuator (TN A): cơ chế

Hàng đợi FIFO nằm trong wrapper `av_lab/delay.py`, ngoài simulator. Với bước 0.05 s, trễ 0.3 s tương ứng 6 lệnh chờ. Tại tốc độ thực 30 m/s, xe đi `vτ = 30 × 0.3 = 9 m`; khoảng nhìn trước pure pursuit là `max(4, 0.5 × 30) = 15 m`, còn Stanley đo sai số tại trục trước cách tâm `L/2 = 1.4 m`. Tại 23 m/s và trễ 0.2 s, các khoảng tương ứng là 4.6 m và 11.5 m. Các tốc độ trong bảng là **v_set**; PI và giới hạn tốc độ cua làm tốc độ thực thay đổi nên phép nhân trên minh họa tại tốc độ được nêu, không phải quãng đi chính xác trong mọi đoạn cua.

Phản hồi Stanley phụ thuộc hướng và sai số ở trục trước; trễ làm lệnh sửa sai tiếp tục tác động sau khi xe đã vượt đường, gây dao động. Pure pursuit có mục tiêu phía trước nên phản hồi khác, nhưng nhìn trước dài hơn quãng trễ không phải chứng minh ổn định. Tăng gấp đôi look-ahead thường làm giảm độ nhạy sai số và tăng cắt góc; cần thí nghiệm tuning riêng để kết luận, chưa chạy phép thử đó ở đây.

So độ êm bằng `jerk_max_settled`, bỏ giây đầu. `jerk_max` toàn lượt còn chứa bước nhảy khi FIFO rỗng bắt đầu nhận lệnh, nên có thể phản ánh khởi động nhiều hơn khả năng bám. Không so CTE đơn độc để xếp hạng một lượt hỏng sớm với lượt hoàn thành, vì chiều dài quan sát khác nhau.

Mỗi ô là completed / CTE rms (m), đường trống; tại trễ 0 s hai hàng MPC dùng chung một lượt.

| Luật | v_set (m/s) | 0 s | 0.1 s | 0.2 s | 0.3 s |
|---|---|---|---|---|---|
| Pure pursuit | 15 | OK / 0.015 | OK / 0.015 | OK / 0.015 | Hỏng / 0.370 |
| Pure pursuit | 23 | OK / 0.023 | OK / 0.023 | OK / 0.023 | Hỏng / 0.443 |
| Pure pursuit | 30 | OK / 0.028 | OK / 0.027 | OK / 0.027 | Hỏng / 0.503 |
| Stanley | 15 | OK / 0.056 | OK / 0.056 | OK / 0.095 | Hỏng / 0.313 |
| Stanley | 23 | OK / 0.080 | OK / 0.081 | Hỏng / 0.390 | Hỏng / 0.314 |
| Stanley | 30 | OK / 0.094 | OK / 0.093 | Hỏng / 0.344 | Hỏng / 0.333 |
| MPC không bù | 15 | OK / 0.011 | OK / 0.011 | Hỏng / 0.287 | Hỏng / 0.273 |
| MPC không bù | 23 | OK / 0.013 | OK / 0.014 | Hỏng / 0.341 | Hỏng / 0.361 |
| MPC không bù | 30 | OK / 0.015 | OK / 0.017 | Hỏng / 0.376 | Hỏng / 0.388 |
| MPC bù trễ | 15 | OK / 0.011 | OK / 0.014 | OK / 0.017 | OK / 0.020 |
| MPC bù trễ | 23 | OK / 0.013 | OK / 0.018 | OK / 0.022 | OK / 0.027 |
| MPC bù trễ | 30 | OK / 0.015 | OK / 0.020 | OK / 0.025 | OK / 0.030 |

| v_set 23 m/s, trễ 0.2 s | CTE rms (m) | Jerk settled (m/s³) | Hoàn thành |
|---|---|---|---|
| Pure pursuit | 0.023 | 1.263 | True |
| Stanley | 0.390 | 544.046 | False |
| MPC không bù | 0.341 | 241.392 | False |
| MPC bù | 0.022 | 10.682 | True |

Ở v_set 23 m/s, trễ 0.2 s, MPC bù trễ có CTE thấp hơn MPC không bù và hoàn thành toàn tuyến; tuy nhiên jerk settled cao hơn pure pursuit. Không xem CTE của lượt hỏng là bằng chứng bám ổn định.

## 3. Controller cao tốc (TN B): thiết kế

Controller chỉ đổi làn khi làn ứng viên qua kiểm tra khoảng trống dự báo; khi thuận lợi, trở lại làn phải. Không lập kế hoạch mới trong khi đang đổi làn, có cooldown 2 s sau khi kết thúc. Quỹ đạo bậc 5 khớp vị trí/vận tốc/gia tốc biên; `T = max(4.5, min_duration(D))`.

Với chuyển làn nghỉ–nghỉ, `T_min = max(sqrt(10 |D|/(sqrt(3) a_max)), (60 |D|/j_max)^(1/3))`. Khi D = 3.7 m, a_max = 2 m/s², j_max = 4 m/s³, hai cận xấp xỉ 3.268 và 3.814 s, nên chọn T = 4.5 s. Nếu vận tốc ngang ban đầu khác 0, cận này không còn bảo đảm chính xác đỉnh gia tốc/jerk của toàn đa thức; đó là giới hạn của cấu trúc bài.

Bám ngang bằng Stanley trên tham chiếu ở trục trước, cộng hướng của quỹ đạo đổi làn và feed-forward độ cong. Scaffold xử lý perception memory, ACC, tốc độ cua và giới hạn jerk dọc. PID độc lập kẹp tích phân vào `[-i_limit, i_limit]`, kẹp lệnh đầu ra và bỏ đạo hàm ở bước đầu; đây là chống wind-up bằng giới hạn tích phân, không phải back-calculation.

Tham số chọn: **k_lat = 2.5, k_soft = 1.0**, v_set 23 m/s, trễ tuning 0.1 s. Tất cả ô hoàn thành 4/4; runner chọn CTE trung vị nhỏ nhất theo số chưa làm tròn.

| k_lat | k_soft | Hoàn thành | CTE rms trung vị (m) |
|---|---|---|---|
| 0.8 | 1.0 | 4/4 | 0.257720 |
| 0.8 | 2.0 | 4/4 | 0.259484 |
| 0.8 | 4.0 | 4/4 | 0.263292 |
| 1.5 | 1.0 | 4/4 | 0.245581 |
| 1.5 | 2.0 | 4/4 | 0.246152 |
| 1.5 | 4.0 | 4/4 | 0.247371 |
| 2.5 | 1.0 | 4/4 | 0.242503 |
| 2.5 | 2.0 | 4/4 | 0.242724 |
| 2.5 | 4.0 | 4/4 | 0.243199 |

Seed tuning: 13392220746565824893, 18359351817363711220, 15404657122292917487, 11989536355050209547.

Seed eval: 5666240080601845507, 6672921703772973624, 4711020256112885543, 13283269572796874279.

Ở v_set 23 m/s, trễ 0 s, không filter, trung vị trên 4 seed eval:

| Metric | Đo được | Ngưỡng | Đạt |
|---|---|---|---|
| Hoàn thành | 3/4 | 4/4 | False |
| cte_rms | 0.384 | ≤ 0.30 m | False |
| jerk_max_settled | 11.162 | ≤ 8 m/s³ | False |
| lat_acc_max | 1.145 | ≤ 3.0 m/s² | True |
| Thời gian hoàn thành | 68.800 s | Không đặt | — |

Chưa đạt toàn bộ tiêu chí hiệu quả: ở trễ 0 s chỉ đạt ngưỡng gia tốc ngang, chưa đạt 4/4 hoàn thành, CTE và jerk. Không chỉnh lại controller theo eval. Thời gian trung vị bỏ giá trị null của lượt hỏng; CTE và jerk tính cả lượt hỏng.

## 4. Giới hạn và thảo luận

1. Chỉ là mô phỏng xe đạp động học; chưa mô hình hóa đầy đủ ma sát lốp, trượt động lực học, nhiễu cảm biến thực hay hỏng actuator. Giới hạn gia tốc ngang tức thời không tạo bảo đảm an toàn xe thật.
2. TN A chỉ dùng seed tuning đầu tiên trên một hình học đường trống; trong simulator, đường không có traffic còn giống nhau giữa các seed. Bốn seed eval TN B không đủ suy ra độ tin cậy thống kê trên mọi đường và mật độ xe; các trung vị ở đây không phải khoảng tin cậy.
3. Chỉ quét bốn trễ cố định 0/0.1/0.2/0.3 s và ba tốc độ đặt 15/23/30 m/s. Chưa thử jitter, trễ biến thiên hay sai số ước lượng trễ. MPC tuyến tính và bộ bù trong harness không khớp hoàn toàn mô hình tâm xe phi tuyến. CTE đo tới tâm làn gần nhất nên bao gồm cả dịch ngang chủ động khi đổi làn.

Diffusion planner: nếu vẫn gửi đúng quỹ đạo, tốc độ và dùng cùng controller/actuator thì thay cách sinh quỹ đạo không tự xóa tác động trễ trong TN A. Nếu planner sinh quỹ đạo có độ cong hay phân bố tốc độ khác, các số đo có thể đổi và phải chạy lại, không thể chuyển nguyên bảng xếp hạng. Trước khi thực thi cần kiểm tra footprint/va chạm, độ cong, gia tốc, jerk, điều kiện đầu và khả năng bám với trễ; guidance của planner không tự chứng minh các ràng buộc đó.

Safety filter đơn giản kẹp góc lái theo `atan(a_lat_max L/v²)` và phanh khi TTC nhỏ hơn 3 s. Nó không biết lệnh đang chờ trong FIFO; vì vậy ở trễ 0.2 s vẫn có thể tác động quá muộn. CBF thiết kế cho hệ không trễ cũng không tự giữ được bảo đảm khi đưa vào hệ có trễ mà không bổ sung mô hình/dự báo phù hợp.

## 5. Bonus và hình minh họa

### Đối chiếu các bonus không cần mã lớp

| Bonus | Điểm theo rubric | Triển khai và bằng chứng |
|---|---|---|
| MPC | +3 | `mpc_step` trong `src/av/av_lab/solution.py`; kết quả `sweep-delay --mpc` trong `results.json` và `results/delay_sweep.csv`. Bảng TN A ở mục 2 so sánh MPC có/không bù trễ với pure pursuit và Stanley tại cùng tốc độ và mức trễ. |
| Safety filter | +3 | `safety_filter` trong cùng file lời giải; kết quả `eval --safety` trong `results.json` và `results/eval.csv`. Bảng bên dưới đối chiếu CTE rms, jerk settled và tỉ lệ hoàn thành có/không filter. |
| Biểu đồ | +2 | `src/av/figures/plot.py` đọc trực tiếp CSV, sinh `delay_cte.png` và `safety_tradeoff.png`; có nhãn trục, đơn vị, chú thích, mỗi ảnh dưới 500 KB. |

Ba mục trên không cần API key hoặc mã Key Coach. Tổng điểm bonus đề xuất là +8, phụ thuộc Coach đánh giá điều kiện rubric; tổng điểm nhánh không vượt 100. Mã lớp chỉ cần cho bonus thử thách `tier`.

### MPC và biểu đồ

MPC dự đoán sai số theo mô hình ngang tuyến tính, viết thành hàm mục tiêu bậc hai, dùng 60 vòng gradient với bước `1/λ_max(H)`, sau mỗi vòng kẹp góc và giới hạn biến thiên tuần tự. Phép kẹp tuần tự bảo đảm lệnh khả thi nhưng không phải phép chiếu Euclid chính xác lên toàn bộ đa diện; không tuyên bố đã tìm nghiệm QP tối ưu. Warm start từ lời giải trước do harness cung cấp. Bản bù trễ dự đoán trạng thái qua hàng đợi lệnh trước khi gọi cùng bộ giải.

![CTE theo trễ, đường trống](../../src/av/figures/delay_cte.png)

![Đánh đổi safety filter, có traffic](../../src/av/figures/safety_tradeoff.png)

Hình được tạo trực tiếp từ CSV bằng `src/av/figures/plot.py`, có trục/đơn vị/chú thích và dưới 500 KB mỗi ảnh. Dấu x trên hình đầu là lượt không hoàn thành. Hình thứ hai lấy trung vị trên cả 4 seed, kể cả lượt hỏng; phải đọc cùng số lượt hoàn thành ở bảng.

Không chạy `tier`, không tự tạo mã lớp và không nhận mức Challenge/Boss/Boss++/Thách thức mở. Khi có mã chính thức, chạy `run_lab.py tier --eval-code MA_LOP --v-set 23 --mssv 2A202603881`, sau đó `verify.py --rerun --eval-code MA_LOP` và bổ sung kết quả. Ba bonus đã thực hiện có tổng mức điểm đề xuất theo rubric là +8; điểm thực tế do Coach chấm.

### Đối chiếu safety filter

Với traffic, v_set 23 m/s; các số liên tục là trung vị trên cả 4 seed, kể cả lượt hỏng.

| Bộ điều khiển | Trễ (s) | Hoàn thành | Tiến độ (0–1) | CTE rms (m) | Jerk settled (m/s³) | Gia tốc ngang max (m/s²) |
|---|---|---|---|---|---|---|
| Không filter | 0 | 3/4 | 1.000 | 0.384 | 11.162 | 1.145 |
| Không filter | 0.1 | 4/4 | 1.000 | 0.307 | 10.521 | 1.313 |
| Không filter | 0.2 | 0/4 | 0.079 | 1.037 | 490.938 | 102.330 |
| Không filter | 0.3 | 0/4 | 0.057 | 1.004 | 506.024 | 106.188 |
| Có filter | 0 | 3/4 | 1.000 | 0.384 | 20.490 | 1.146 |
| Có filter | 0.1 | 4/4 | 1.000 | 0.307 | 10.611 | 1.324 |
| Có filter | 0.2 | 3/4 | 1.000 | 0.319 | 57.308 | 3.208 |
| Có filter | 0.3 | 4/4 | 1.000 | 0.416 | 59.234 | 3.306 |

Ở trễ 0 s, filter không tăng số lượt hoàn thành (vẫn 3/4), jerk tăng từ 11.162 lên 20.490 m/s³; phanh TTC có thể tạo bước thay đổi gia tốc. Ở trễ 0.2 s, filter tăng hoàn thành từ 0/4 lên 3/4, CTE giảm từ 1.037 xuống 0.319 m và jerk từ 490.938 xuống 57.308 m/s³. Ở trễ 0.3 s, filter hoàn thành 4/4 nhưng CTE 0.416 m và jerk 59.234 m/s³ vẫn lớn: kẹp lệnh không đồng nghĩa bám êm. Gia tốc ngang thực vượt 3 m/s² do trễ và sự khác biệt giữa mô hình đo của engine với công thức tức thời của filter.

Lượt không hoàn thành ở trễ 0 s, không filter:

| Seed | Lý do | Va chạm | Tiến độ | Khoảng cách min (m) |
|---|---|---|---|---|
| 6672921703772973624 | timeout | False | 0.697 | 1.376 |

Lịch sử cuối: parking=2, delay_sweep=2, tune=2, eval=1. SHA solution: `cce0183260ba`. Số đo được làm tròn từ dữ liệu máy sinh, không sửa dữ liệu nguồn.

## Ghi nhận hỗ trợ

Bài có sử dụng Codex để hỗ trợ triển khai bonus. Tài liệu tham khảo gồm docstring, scaffold, tests và `docs/READING.md` trong repo.

