## Bài thực hiện của Lê Sỹ Long Nhật · 2A202603881

Nhánh AV đã có lời giải TODO 1–7, MPC và safety filter trong [solution.py](av_lab/solution.py). Kết quả gồm 3 lượt parking, 45 lượt quét trễ, 36 lượt tuning và 32 lượt eval có/không filter. Bộ test đạt 25/25; kiểm tra tái lập đạt 56/56 mục PASS.

Đọc [báo cáo cá nhân](../../report/individual/2A202603881_LeSyLongNhat.md) để xem dự đoán, bảng kết quả, các ngưỡng chưa đạt và giải thích cơ chế trễ. [Biểu đồ CTE](figures/delay_cte.png) và [biểu đồ safety filter](figures/safety_tradeoff.png) được vẽ từ CSV bằng [plot.py](figures/plot.py).

MSSV dùng cho mọi lệnh là `2A202603881`. Bonus `tier` chưa chạy vì chưa có mã lớp. Chạy các thí nghiệm tuần tự; không chạy đồng thời các lệnh ghi kết quả. Phần bên dưới là hướng dẫn gốc của lab.

---

<p align="center">
  <img src="../../docs/guide/assets/hero.svg" alt="Lập kế hoạch và điều khiển · Track 4 · Day 25" width="100%">
</p>

<p align="center">
  <img alt="Nhánh" src="https://img.shields.io/badge/nh%C3%A1nh-AV-2e548a?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-1a3355?style=flat-square">
  <img alt="TODO" src="https://img.shields.io/badge/TODO-7-c83538?style=flat-square">
  <img alt="Phần cứng" src="https://img.shields.io/badge/CPU-offline-2f8f5b?style=flat-square">
  <img alt="Nguồn" src="https://img.shields.io/badge/sim-AI20K--AV--SIM%20%C2%B7%20MIT-667085?style=flat-square">
</p>

<h3 align="center">Khi lệnh lái tới chậm 0,2 s,<br><em>luật lái nào còn giữ được xe trên làn, và vì sao?</em></h3>

# Day 25 · Lập kế hoạch và điều khiển · Nhánh xe tự hành (AV)

**K5 L3L4 · Track 4 · Day 25 (11/12/2026) · CS10 Kinematics, Motion Planning & Control · Bài nộp cá nhân.** Xem thêm: [checkpoint](CHECKPOINTS.md), [quy tắc](RULES.md), [hướng dẫn nộp](SUBMISSION.md), [rubric](RUBRIC.md).

Bạn tự viết các khối của một chồng điều khiển xe cổ điển:

- mô hình xe đạp;
- A* trên lưới cho bãi đỗ;
- quỹ đạo đổi làn bằng đa thức bậc 5;
- PID tốc độ;
- pure pursuit và Stanley;
- bộ giữ làn;
- controller cao tốc có đổi làn khi gặp xe chậm.

Mọi thứ chạy vòng kín trong **AI20K-AV-SIM** (tác giả: anh Mậu Dũng). Sau đó bạn đo ba điều:

| Thí nghiệm | Câu hỏi | Lệnh |
|---|---|---|
| **A** · Trễ actuator | Trễ 0 / 0,1 / 0,2 / 0,3 s × pure pursuit / Stanley × 15 / 23 / 30 m/s, đường trống: luật nào hỏng trước, ở tốc độ nào, vì sao? | `sweep-delay` |
| **B** · Controller | Chọn `k_lat × k_soft` trên 4 seed tuning ở trễ 0,1 s, rồi báo trên 4 seed eval ở **mọi** mức trễ, có xe khác | `tune`, `eval` |
| **C** · Đỗ xe | A* trên lưới chiếm chỗ có làm phồng vật cản, bo góc, bám đường ở 1,5 m/s | `park` |

```
quan sát (pose, Frenet, xe khác) → chọn làn → quỹ đạo bậc 5 → Stanley / pure pursuit + PID → [trễ actuator] → xe đạp 20 Hz
```

| Cao tốc có xe khác (TN A, TN B) | Đoạn cong có xe tải đứng yên |
|---|---|
| <img src="../../docs/guide/assets/avsim-cutin.gif" alt="Camera bám sau xe ego trên cao tốc AI20K-AV-SIM, một xe từ làn trái cắt vào trước mặt" width="420"> | <img src="../../docs/guide/assets/avsim-truck.png" alt="Camera bám sau xe ego ở đoạn cua, xe tải đứng yên chắn làn giữa" width="420"> |
| Xe ego (giữa) gặp xe làn trái cắt vào. Đây là tình huống controller của bạn phải xử lý ở TODO 7 | Xe chậm hoặc đứng yên chắn làn: controller phải quyết định đổi làn và lập quỹ đạo bậc 5 |

Ảnh và clip quay từ trình xem của AI20K-AV-SIM (tác giả: anh Mậu Dũng), xe do bộ lái mẫu điều khiển ở trễ 0 chỉ để giới thiệu khung cảnh. Đây **không** phải kết quả thí nghiệm A hay B, và là **mô phỏng**.

Không tải dữ liệu, không cần mạng. Toàn bộ `python run_lab.py all` chạy khoảng 1–2 phút trên CPU laptop.

> [!IMPORTANT]
> - **Ghi dự đoán trước khi chạy.** `run_lab.py` không chạy thí nghiệm A, B hay C khi chưa có dự đoán tương ứng. Dự đoán không sửa được sau khi thí nghiệm đã có kết quả. Đoán sai vẫn được điểm, miễn là bạn giải thích được vì sao sai.
> - **Chọn trên seed tuning, báo trên seed eval.** `tune` chỉ dùng seed tuning. `eval` dùng đúng tham số `tune` đã chọn.
> - **Mọi câu xếp hạng phải nêu metric và điều kiện.** Ví dụ theo mẫu: "ở `<v>` m/s, trễ `<τ>` s, `<luật X>` có CTE rms ... m, còn `<luật Y>` ...". Câu "luật X tốt hơn" không có hai thứ đó nên không được điểm.
> - Lấy số đo thực nghiệm từ `results.json` và `results/*.csv` do code của bạn sinh ra. Với phép tính tay, ghi công thức và tham số đã dùng. Mọi kết quả là **mô phỏng**, không suy ra cho xe thật.

> Đây là tài liệu hỗ trợ học tập của Track 4. Các ngưỡng là khuyến nghị cho buổi lab, không phải yêu cầu đánh giá chính thức của chương trình.

## Lịch 3 giờ

```mermaid
flowchart LR
    S["0:00 Cài đặt<br/>check"] --> K["0:10 Xe đạp + A*<br/>TODO 1–2 · TN C"]
    K --> Q["0:45 Đổi làn, PID, luật lái<br/>TODO 3–6 · TN A"]
    Q --> B["1:30 Controller<br/>TODO 7 · TN B"]
    B --> D["2:15 Thảo luận 10′<br/>diffusion planner"]
    D --> R["2:25 Báo cáo<br/>verify.py --rerun"]
```

Mốc tự kiểm từng chặng nằm trong [CHECKPOINTS.md](CHECKPOINTS.md).

## Bước 0 · Cài đặt (10 phút)

Fork và clone theo [Bước 0 ở README gốc](../../README.md#bắt-đầu). Từ gốc fork, chạy khối cài đặt theo hệ điều hành. Sau khi cài xong, chạy các lệnh Python của bài bên trong `src/av/`.

### Bash trên macOS hoặc Linux

```bash
cd src/av
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_lab.py check --mssv 2xxxxxxx
```

### Windows PowerShell

```powershell
cd src/av
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_lab.py check --mssv 2xxxxxxx
```

Trên PowerShell, dùng `.\.venv\Scripts\python.exe` thay cho `python` ở các lệnh tiếp theo nếu bạn chưa kích hoạt môi trường. Nếu đầu ra tiếng Việt lỗi khi lưu log, đặt `$env:PYTHONUTF8 = "1"` trong terminal rồi chạy lại.

`check` in phiên bản Python, numpy và từng TODO đã chạy được hay chưa. Trên bản đề, mọi TODO có nhãn `[todo]` là đúng. Thay `2xxxxxxx` bằng MSSV của bạn. **Dùng cùng một MSSV cho mọi lệnh**, vì seed của bạn sinh từ MSSV.

## Danh sách TODO

Mọi TODO nằm trong `av_lab/solution.py`, giữa `# BEGIN TODO n` và `# END TODO n`. Có 13 khối code cho 7 TODO và 2 khối bonus. Docstring của mỗi hàm ghi công thức, đơn vị và kiểu trả về.

| TODO | Hàm | Việc cần làm | Test |
|---|---|---|---|
| 1 | `bicycle_step`, `turning_radius` | Mô hình xe đạp tham chiếu trọng tâm: `β = atan(l_r tan δ / L)`, tích phân Euler 1 bước, tốc độ không âm. Bán kính quay `L / tan δ`, giữ dấu, `inf` khi `δ = 0` | `python -m pytest -k todo1` |
| 2 | `astar`, `plan_parking` | A* 8 hướng, chi phí 1 / √2, heuristic Euclid, không cắt góc qua ô bị chặn. `plan_parking`: làm phồng vật cản (`inflate`, given), chạy A*, bỏ điểm thừa khi đường thẳng tắt vẫn trống, bo góc bằng cung bán kính `radius` (`fillet`, given), lấy mẫu lại mỗi 0,25 m | `python -m pytest -k todo2` |
| 3 | `quintic_lane_change`, `min_duration` | Đa thức bậc 5 `d(t)` từ `(d0, ḋ0, 0)` tới `(d1, 0, 0)` trong `T` giây, `s = s0 + v t`, đổi sang x-y bằng `road.to_xy`. `min_duration`: `T` nhỏ nhất để gia tốc ngang ≤ `a_lat_max` và jerk ngang ≤ `j_lat_max` | `python -m pytest -k todo3` |
| 4 | `pid_step` | PID rời rạc: đạo hàm theo sai số (không đạo hàm bước đầu), kẹp đầu ra, chống bão hoà tích phân | `python -m pytest -k todo4` |
| 5 | `pure_pursuit`, `stanley` | Pure pursuit `δ = atan(2 L sin α / l_d)`. Stanley `δ = e_ψ + atan(k e / (k_soft + v))`, sai số đo tại **trục trước** | `python -m pytest -k todo5` |
| 6 | `LaneKeeper.__call__` | Giữ làn xuất phát: điểm nhìn trước (pure pursuit) hoặc điểm gần nhất ở trục trước (Stanley), cộng feed-forward độ cong, PI tốc độ với giới hạn tốc độ vào cua | `python -m pytest -k todo6` |
| 7 | `Controller.__call__` (3 khối) | Khi nào đổi làn (xe chậm chắn trước và làn đích an toàn, về làn phải khi trống), kế hoạch ngang bằng `quintic_lane_change` với `T = max(t_lc, min_duration(...))`, bám bằng Stanley trên `d` đã lập kế hoạch cộng feed-forward | `python -m pytest -k todo7` |
| Bonus | `mpc_step` | MPC ngang tuyến tính, giải bằng gradient chiếu có giới hạn góc lái và tốc độ đổi góc lái | `python -m pytest -k mpc` |
| Bonus | `safety_filter` | Kẹp gia tốc ngang `v² tan δ / L ≤ a_lat_max`. Phanh khi TTC < `ttc_min` với mức giảm tốc dừng được sự áp sát trước `d0` | `python -m pytest -k safety` |

`av_lab/scaffold.py` (given) lo phần nhận thức xe khác (`perceive`, `lead_gap`, `lane_is_safe`) và lệnh tốc độ có giới hạn jerk (`speed_command`). Bạn chỉ viết hành vi.

Chạy toàn bộ test: `python -m pytest -q`. Test bonus tự `skip` khi bạn chưa làm bonus.

## Bước 1 · Xe đạp và đỗ xe (35 phút) · TN C

1. Làm TODO 1, chạy `python -m pytest -k todo1`. Tính tay bán kính quay ở góc lái tối đa: `L = 2,8 m`, `δ_max = 0,55 rad`. So nó với bán kính bo góc mặc định `radius = 3 m` của `plan_parking` và giới hạn độ cong 0,40 1/m của `check_path`: xe có quay kịp cung bo đó không? Lượt bám đường (`follow`) sẽ trả lời.
2. Làm TODO 2, chạy `python -m pytest -k todo2`.
3. Ghi dự đoán rồi chạy thí nghiệm C:

   ```bash
   python run_lab.py predict C "Mình đoán ... vì ..." --mssv 2xxxxxxx
   python run_lab.py park --mssv 2xxxxxxx
   ```

   `park` chạy 3 bãi đỗ của bạn. Mỗi bãi in ra đường đi có hợp lệ không (không va chạm, tới đích), độ dài, độ cong lớn nhất (đạt nếu ≤ 0,40 1/m) và kết quả bám đường (pure pursuit có sẵn, 1,5 m/s). Một bãi tính là thành công khi đường hợp lệ, xe tới đích và không va chạm. Kết quả ghi vào `results/parking.csv`.

Gợi ý dự đoán C: biên làm phồng vật cản (`margin`) lớn thì đường an toàn hơn nhưng dễ không tìm được đường. Với bãi của bạn thì sao?

<p align="center">
  <img src="../../docs/guide/assets/avsim-parking.png" alt="Bãi đỗ trong AI20K-AV-SIM nhìn từ trên: xe ở điểm xuất phát, ô đích và các xe đang đỗ" width="640">
  <br><sub>Một bãi đỗ trong AI20K-AV-SIM, nhìn từ trên: xe ở điểm xuất phát, chưa có đường đi. A* của bạn phải tìm đường tới ô đích mà không chạm xe đang đỗ.</sub>
</p>

## Bước 2 · Đổi làn, PID, luật lái (45 phút) · TN A

1. Làm TODO 3, 4, 5, 6. Chạy `python -m pytest -k "todo3 or todo4 or todo5 or todo6"`.
2. Ghi dự đoán **có cơ chế**, rồi chạy thí nghiệm A:

   ```bash
   python run_lab.py predict A "Mình đoán ... hỏng trước ở ... m/s, trễ ... s, vì ..." --mssv 2xxxxxxx
   python run_lab.py sweep-delay --mssv 2xxxxxxx
   ```

   `sweep-delay` chạy 2 luật × 3 tốc độ × 4 mức trễ = 24 lượt trên đường trống, in bảng `completed / CTE rms / jerk_max_settled` và ghi `results/delay_sweep.csv`.

**Trễ actuator được thêm như thế nào.** AV-SIM gốc không có trễ. `av_lab/delay.py` đặt một hàng đợi FIFO `n = round(τ / 0,05)` bước giữa luật lái của bạn và xe: lệnh tính ở bước `k` chỉ tác dụng ở bước `k + n`. Simulator không bị sửa. Câu hỏi cần trả lời trong báo cáo:

- Trong thời gian trễ `τ`, ở tốc độ `v`, xe đi được bao xa? So quãng đó với các khoảng cách hình học mà mỗi luật lái dùng (xem lại công thức ở TODO 5).
- Trễ làm luật lái phản ứng với sai số của quá khứ. Khi nào sửa sai muộn thành dao động lớn dần?

**Đọc jerk cho đúng.** Khi có trễ, `n` bước đầu xe chạy không lái (hàng đợi còn rỗng), rồi lệnh đầu tiên tới như một bước nhảy. Vì vậy `jerk_max` của cả lượt chạy luôn khoảng 36–40 m/s³ với **mọi** luật lái. Hãy so độ êm bằng `jerk_max_settled`, tức jerk lớn nhất sau khi bỏ 1 giây đầu.

## Bước 3 · Controller cao tốc (45 phút) · TN B

1. Làm TODO 7, chạy `python -m pytest -k todo7`. Muốn xem một lượt chạy riêng thì gọi `av_lab.experiments.episode("controller", seed)` trong Python: hàm trả về một dòng số đo.
2. Ghi dự đoán rồi chạy thí nghiệm B:

   ```bash
   python run_lab.py predict B "Mình đoán tham số chọn ở trễ 0,1 s sẽ ... ở trễ 0,2 s vì ..." --mssv 2xxxxxxx
   python run_lab.py tune --mssv 2xxxxxxx
   python run_lab.py eval --mssv 2xxxxxxx
   ```

   - `tune` quét `k_lat ∈ {0,8; 1,5; 2,5}` × `k_soft ∈ {1; 2; 4}` trên 4 seed tuning ở trễ 0,1 s. Nó chọn theo thứ tự: ít lượt hỏng nhất, rồi CTE rms trung vị nhỏ nhất, rồi tiến độ trung bình lớn nhất.
   - `eval` chạy tham số đã chọn trên 4 seed eval ở cả 4 mức trễ.
   - Kết quả: `results/tune.csv`, `results/eval.csv`, và `eval.quality` trong `results.json` (trung vị ở trễ 0 so với ngưỡng chất lượng của rubric).

Câu hỏi: tham số tốt nhất ở trễ 0,1 s có còn tốt ở trễ 0,2 s không? Nếu không, nêu cơ chế, không chỉ nêu con số.

<p align="center">
  <img src="../../docs/guide/assets/avsim-course.png" alt="Toàn cảnh cao tốc nhìn từ trên trong AI20K-AV-SIM, xe làn trái cắt vào trước xe ego" width="640">
  <br><sub>Nhìn từ trên: xe làn trái cắt vào trước xe ego. Controller của bạn chạy trên đúng khung cảnh này, có thêm hàng đợi trễ actuator.</sub>
</p>

### Chạy lại thí nghiệm

Nếu đã sửa `solution.py` sau khi chạy thí nghiệm, tạo lại cả kết quả đỗ xe, quét trễ, tuning và eval. Khi đã ghi đủ ba dự đoán, chạy trong thư mục `src/av/` với MSSV của bạn.

```sh
python run_lab.py all --mssv 2xxxxxxx
```

- Nếu bài có bonus MPC hoặc safety filter, thêm cờ `--mpc` hoặc `--safety` tương ứng vào lệnh `all`. Nếu làm cả hai, thêm cả hai cờ.
- Nếu bài có bonus `tier`, chạy lại lệnh `tier` sau `all` với mã lớp và `--v-set` đã dùng.
- Giữ dự đoán và `results/runs.csv`. Ghi lý do chạy lại ở mục Controller cao tốc, cập nhật số đo trong báo cáo rồi [kiểm tra trước khi nộp](SUBMISSION.md#kiểm-tra-trước-khi-nộp).

## Thảo luận 10 phút · diffusion planner (2:15)

Không code. Đọc [READING.md](../../docs/READING.md), mục 1, và thảo luận theo nhóm: planner học từ dữ liệu vẫn cần một controller bám quỹ đạo, nên kết quả thí nghiệm A của bạn có thay đổi không? Trả lời ngắn trong mục "Giới hạn" của báo cáo.

## Câu hỏi báo cáo

Chép [mẫu AV](../../report/individual/AV-template.md) thành `report/individual/<MSSV>_<HoTen>.md` ở gốc repo. Mỗi câu trả lời dẫn số từ file kết quả.

1. **Động học và đỗ xe (TN C).** Bán kính quay tính tay ở `δ_max`. Số bãi đỗ thành công, độ dài đường, độ cong lớn nhất. Dự đoán C đúng hay sai.
2. **Trễ actuator (TN A).** Bảng luật × tốc độ × trễ với `completed` và CTE rms. Luật nào hỏng trước, ở tốc độ và mức trễ nào. **Cơ chế**: quãng `v·τ` so với khoảng nhìn trước và điểm đo sai số. Dự đoán A đúng hay sai.
3. **Controller (TN B).** Tham số chọn trên seed tuning. Số đo trên seed eval ở trễ 0 so với ngưỡng (CTE rms ≤ 0,30 m, `jerk_max_settled` ≤ 8 m/s³, gia tốc ngang ≤ 3,0 m/s²). Điều gì xảy ra ở trễ 0,2 và 0,3 s, và vì sao. Dự đoán B đúng hay sai.
4. **Giới hạn.** Ba giới hạn cụ thể của kết luận, trong đó có "chỉ là mô phỏng", "một seed đường cho TN A", và câu trả lời thảo luận diffusion planner.
5. **Bonus (nếu làm).** MPC, có và không có bù trễ. Safety filter: an toàn đổi lấy gì, dẫn `jerk_max_settled` và CTE rms có và không có filter.

## Bonus (tối đa +10, tổng tối đa 100)

| Bonus | Điểm | Cách chạy |
|---|---|---|
| **MPC** (`mpc_step`) | +3 | `python run_lab.py sweep-delay --mpc --mssv ...` thêm MPC vào TN A, cả bản không bù trễ và bản dự đoán trước qua hàng đợi (`comp_delay = τ`). Báo cáo so với pure pursuit và Stanley ở cùng tốc độ và mức trễ |
| **Safety filter** (`safety_filter`) | +3 | `python run_lab.py eval --safety --mssv ...` chạy thêm controller có filter ở mọi mức trễ. Đây là bản đơn giản. Cách làm chặt chẽ (CBF-QP) chỉ để đọc, xem [READING.md](../../docs/READING.md) mục 2 |
| **Mức thử thách** của anh Dũng | +3 / +6 / +8 / +10 | `python run_lab.py tier --eval-code <mã do Key Coach phát> --v-set 23 --mssv ...`. Bảng điều kiện bên dưới |
| Trình bày | +2 | Biểu đồ vẽ từ `results/*.csv` (CTE theo trễ, mỗi luật một đường), có nhãn trục và đơn vị |

Mức thử thách chạy controller (tham số đã chọn ở `tune`) ở trễ 0 trên 4 kịch bản chung cho cả lớp, sinh từ mã của Key Coach. Điều kiện bắt buộc cho mọi mức: hoàn thành 4/4, không va chạm, khoảng cách nhỏ nhất ≥ 1 m, tốc độ lớn nhất ≤ 30,5 m/s. Bạn được chọn `--v-set` ≤ 30 m/s. Các ngưỡng dưới đây là trung vị trên 4 kịch bản:

| Mức | Bonus | Thời gian (s) | jerk_max (m/s³) | Gia tốc ngang (m/s²) | CTE rms (m) |
|---|---|---|---|---|---|
| Thách thức mở | +10 | ≤ 35,5 | ≤ 4 | ≤ 3,0 | ≤ 0,40 |
| Boss++ | +8 | ≤ 38 | ≤ 6 | ≤ 3,0 | ≤ 0,40 |
| Boss | +6 | ≤ 44 | ≤ 9 | không xét | ≤ 0,40 |
| Challenge | +3 | ≤ 50 | ≤ 12 | không xét | ≤ 0,50 |

Đi nhanh hơn giúp đạt mức thời gian, nhưng làm jerk và gia tốc ngang khó giữ hơn. Ghi rõ `--v-set` đã dùng vào báo cáo.

Các bonus cộng dồn nhưng tổng bonus tối đa +10.

Nếu đã chạy `tier`, trước khi nộp dùng `python verify.py --rerun --eval-code MA_LOP` với mã Key Coach đã phát.

## Lệnh tóm tắt

Chạy từng lệnh từ `src/av/` khi đã làm xong TODO tương ứng. Thay `2xxxxxxx` bằng MSSV và viết dự đoán của bạn trong dấu ngoặc kép trước mỗi thí nghiệm.

```sh
python run_lab.py check --mssv 2xxxxxxx
python run_lab.py predict C "Dự đoán của bạn cho TN C" --mssv 2xxxxxxx
python run_lab.py park --mssv 2xxxxxxx
python run_lab.py predict A "Dự đoán của bạn cho TN A" --mssv 2xxxxxxx
python run_lab.py sweep-delay --mssv 2xxxxxxx
python run_lab.py predict B "Dự đoán của bạn cho TN B" --mssv 2xxxxxxx
python run_lab.py tune --mssv 2xxxxxxx
python run_lab.py eval --mssv 2xxxxxxx
python -m pytest -q
```

Sau khi điền báo cáo, chọn lệnh kiểm theo bài nộp.

- Bài không chạy `tier` dùng `python verify.py --rerun`.
- Bài đã chạy `tier` dùng `python verify.py --rerun --eval-code MA_LOP`. Thay `MA_LOP` bằng mã Key Coach đã phát.

Xem [cách chạy lại](#chạy-lại-thí-nghiệm) nếu sửa code sau khi đã sinh kết quả và [các lệnh bonus](#bonus-tối-đa-10-tổng-tối-đa-100) nếu làm thêm.

Lệnh dự đoán và các lượt chạy thí nghiệm được ghi vào `results/runs.csv` (thời điểm, lệnh, commit git, kết quả). Coach dùng file này để xem thứ tự bạn đã chạy.

## Bản đồ thư mục

```text
src/av/
  av_lab/
    solution.py      TODO 1–7 và 2 bonus (file bạn sửa)
    scaffold.py      nhận thức xe khác, lệnh tốc độ có giới hạn jerk (given)
    delay.py         trễ actuator bọc ngoài simulator (given)
    experiments.py   episode, sweep_delay, tune_controller, eval_controller (given)
  avsim/             AI20K-AV-SIM của anh Mậu Dũng, MIT, giữ nguyên
  run_lab.py         chạy thí nghiệm, ghi results.json và results/*.csv (given)
  tests/test_todos.py
  verify.py          kiểm bài trước khi nộp (given)
  LICENSE, NOTICE    giấy phép và ghi công AV-SIM
```

## Nguồn

- AI20K-AV-SIM, tác giả anh Nguyễn Mậu Dũng, MIT licence, commit `e1486df`. Xem [NOTICE](NOTICE).
- Coulter 1992 (pure pursuit); Thrun và cộng sự 2006 (Stanley); Snider 2009 (so sánh các luật lái); Werling và cộng sự 2010 (đa thức bậc 5 trong hệ Frenet); Ames và cộng sự 2017, 2019 (CBF-QP); Janner 2022, Chi 2023, Yang 2024, Zheng 2025 (diffusion planner). Danh mục đầy đủ trong [READING.md](../../docs/READING.md).

## Góp ý bài lab (30 giây)

- **L3:** mở [Form góp ý K5](https://docs.google.com/forms/d/e/1FAIpQLSd8Mh7YkGEn-hnaePgbli4KqJ8-rkzCrFOIjr3YyCcrDs1UHA/viewform), chọn **Track 4** và **L3 · Day25**.
- **L4:** gửi góp ý qua kênh lớp, ghi **L4 · Day25 · Track 4 · Planning & Control · AV**.
