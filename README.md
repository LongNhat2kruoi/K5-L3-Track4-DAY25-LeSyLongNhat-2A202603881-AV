# Bài nộp Day 25 · Lê Sỹ Long Nhật · AV

- **MSSV:** 2A202603881 · **Lớp:** K5 L3 · **Track:** 4.
- **Nhánh thực hiện:** AV; bonus MPC, safety filter và biểu đồ. Chưa thực hiện nhánh Robot.
- **Báo cáo:** [Phân tích thí nghiệm và kết quả](report/individual/2A202603881_LeSyLongNhat.md).
- **Mã nguồn:** [solution.py](src/av/av_lab/solution.py).
- **Dữ liệu:** [results.json](src/av/results.json) · [các bảng CSV và nhật ký](src/av/results/).
- **Biểu đồ:** [CTE theo trễ](src/av/figures/delay_cte.png) · [Safety filter](src/av/figures/safety_tradeoff.png).

## Kết quả bài thực hành

| Nội dung | Kết quả |
|---|---|
| TODO 1–7 và hai hàm bonus | 25/25 test PASS, không skip |
| Kiểm tra tái lập | `verify.py --rerun`: 56/56 mục PASS |
| Đỗ xe | Thành công 3/3 bãi |
| Quét trễ có MPC | 45 lượt, đủ lưới bắt buộc |
| Tuning | 36 lượt; chọn `k_lat=2.5`, `k_soft=1.0` tại trễ 0.1 s |
| Eval có/không safety filter | 32 lượt trên seed eval |
| Controller không filter, v_set 23 m/s, trễ 0 s | Hoàn thành 3/4; CTE trung vị 0.384 m, jerk settled 11.162 m/s³ |
| Bonus thử thách theo mã lớp | Chưa chạy, chờ mã Key Coach |

Kết quả ở trễ 0 s chưa đạt đủ ngưỡng hiệu quả của rubric. PASS của verifier xác nhận tính nhất quán và tái lập, không đồng nghĩa đạt mọi ngưỡng chất lượng. Báo cáo ghi rõ giới hạn, lịch sử khôi phục file kết quả và nguồn hỗ trợ.

## Chạy lại bài nộp

Từ thư mục gốc repo, dùng PowerShell:

```powershell
cd src/av
py -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt matplotlib
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe verify.py --rerun
```

Để tạo lại kết quả và biểu đồ từ dự đoán đã lưu:

```powershell
.venv/Scripts/python.exe run_lab.py all --mpc --safety --mssv 2A202603881
.venv/Scripts/python.exe figures/plot.py
.venv/Scripts/python.exe verify.py --rerun
```

Chạy tuần tự các lệnh thí nghiệm vì cùng ghi `results.json`. Hướng dẫn và đề bài gốc được giữ bên dưới để đối chiếu.

---

<p align="center">
  <img src="docs/guide/assets/hero.svg" alt="Lập kế hoạch và điều khiển · Track 4 · Day 25" width="100%">
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-2e548a?style=flat-square">
  <img alt="Buổi" src="https://img.shields.io/badge/bu%E1%BB%95i-3%20gi%E1%BB%9D-1a3355?style=flat-square">
  <img alt="Phần cứng" src="https://img.shields.io/badge/CPU-offline%2C%20kh%C3%B4ng%20t%E1%BA%A3i%20d%E1%BB%AF%20li%E1%BB%87u-2f8f5b?style=flat-square">
  <img alt="Track" src="https://img.shields.io/badge/AI20K-Track%204%20%C2%B7%20Day%2025-667085?style=flat-square">
</p>

<h3 align="center">Lập kế hoạch đường đi và điều khiển:<br><em>khi lệnh tới chậm 0,2 s, controller nào còn bám được đường?</em></h3>

---

**Day 25 (11/12/2026) · CS10 Kinematics, Motion Planning & Control · Bài nộp cá nhân.** Chọn **AV** hoặc **Robot** làm nhánh chính. **Hoàn thành cả hai nhánh sẽ được cộng điểm.** Xem [quy định điểm cộng](RUBRIC.md#điểm-cộng-khi-hoàn-thành-cả-hai-nhánh).

Hai nhánh có cùng mục tiêu:

- tự viết động học, planner và luật bám đường;
- chạy vòng kín trong mô phỏng;
- chọn thiết lập trên seed tuning và báo số trên seed eval;
- giải thích bằng số đo vì sao một thiết lập thắng hay thua.

Cả hai nhánh chạy offline trên CPU laptop, chỉ cần `numpy` và `pytest`.

| Nhánh Robot · A* + pure pursuit, IK | Nhánh AV · xe trên cao tốc AI20K-AV-SIM |
|---|---|
| <img src="docs/guide/assets/robot-nav-3d.gif" alt="TurtleBot3 trong MuJoCo 3D quét LiDAR, đi theo đường A* bằng pure pursuit tới ô đích xanh" width="420"> | <img src="docs/guide/assets/avsim-cutin.gif" alt="AV-SIM camera bám theo: xe phía trước chen vào làn, khoảng cách tụt còn 1,8 m" width="420"> |
| <img src="docs/guide/assets/robot-arm-ik.gif" alt="Tay Franka Panda trong MuJoCo 3D dùng động học ngược bám waypoint, gắp khối đỏ đặt vào ô xanh" width="420"> | <img src="docs/guide/assets/avsim-truck.png" alt="Trình xem AV-SIM camera bám theo: xe tải dừng giữa làn ở khúc cua" width="420"> |
| Cùng thuật toán bạn viết, chạy trên robot 3D: A* trên lưới làm phồng, pure pursuit, LiDAR 90 tia (tua nhanh 4×); tay 7 khớp bám waypoint bằng IK | Đường cao tốc có xe khác chen làn và một xe tải dừng ở khúc cua. Xe chở LiDAR, bạn viết luật lái |

Clip robot quay từ bản 3D MuJoCo trong repo mô phỏng robot `track4-sim-resources` của Track 4; bài lab nhánh Robot chạy bản numpy 2D (robot vi sai, tay 2 khâu) cùng thuật toán. Ảnh và clip AV quay từ trình xem của AI20K-AV-SIM (tác giả: anh Mậu Dũng). Mọi hình là **mô phỏng**, chỉ minh hoạ cảnh, không phải kết quả thí nghiệm.

## Chọn nhánh

| | Nhánh Robot · robot vi sai trong phòng 2D | Nhánh AV · xe trên cao tốc AI20K-AV-SIM |
|---|---|---|
| Thư mục | [`src/robot/`](src/robot/README.md) | [`src/av/`](src/av/README.md) |
| Nội dung | IK/FK tay 2 khâu, lưới chiếm chỗ từ LiDAR, A*, RRT*, làm mượt đường, pure pursuit cho robot vi sai | Mô hình xe đạp, A* đỗ xe, đổi làn bằng đa thức bậc 5, PID, pure pursuit, Stanley, controller cao tốc đầy đủ có xe khác |
| Thí nghiệm chính | A. Ma trận planner × look-ahead. B. Bản đồ pha look-ahead × độ rộng hành lang (**câu hỏi mở**) | A. Trễ actuator 0–0,3 s × luật lái × tốc độ. B. Controller chỉnh ở trễ 0,1 s rồi báo ở mọi mức trễ. C. Đỗ xe |
| Số TODO | 7 (10 khối code) | 7 (13 khối code) |
| Bonus | Tự dựng bản đồ từ LiDAR có nhiễu, lập lại kế hoạch khi gặp vật cản | MPC, safety filter, các mức thử thách (Challenge, Boss, Boss++, Thách thức mở) của anh Dũng |
| Nguồn mã | Mô phỏng numpy viết riêng cho lab | AI20K-AV-SIM (tác giả: anh Mậu Dũng), MIT licence, xem [`src/av/NOTICE`](src/av/NOTICE) |
| Rubric | 100: 30 TODO qua test · 15 thí nghiệm · 15 tái lập và quy trình · 40 báo cáo, bonus +10 (tối đa 100) | 100: 35 hiệu quả · 20 dự đoán · 20 chẩn đoán · 15 bảo vệ miệng · 10 tái lập, bonus +10 (tối đa 100) |
| Tên repo nộp | `K5-<Level>-Track4-DAY25-HoVaTen-MSSV-ROBOT` | `K5-<Level>-Track4-DAY25-HoVaTen-MSSV-AV` |

Gợi ý chọn:

- Thích robot trong nhà, tay máy và planner lấy mẫu thì chọn **Robot**.
- Thích xe, cao tốc và các luật lái kinh điển thì chọn **AV**.

Không nhánh nào dễ hơn hẳn.

> Đây là tài liệu hỗ trợ học tập của Track 4. Các con số và ngưỡng là khuyến nghị cho buổi lab, không phải yêu cầu đánh giá chính thức của chương trình. Mọi kết quả là kết quả **mô phỏng**, không suy ra cho xe hay robot thật.

## Bắt đầu

1. Fork [repo đề Day 25](https://github.com/VinUni-AI20k/K5-L3L4-Track4-Day25-Planning-Control), để fork **Public** và đặt tên theo [mẫu của nhánh chính](SUBMISSION.md#tên-repo). Thay `<Level>` bằng `L3` hoặc `L4` theo lớp của bạn.
2. Clone từ URL HTTPS của fork. Thay `TAI_KHOAN` và `TEN_FORK` bằng tài khoản và tên fork đã đặt.

   ```sh
   git clone https://github.com/TAI_KHOAN/TEN_FORK.git
   cd TEN_FORK
   ```

3. Từ thư mục gốc fork, mở [hướng dẫn Robot](src/robot/README.md#bước-0--cài-đặt-10-phút) hoặc [hướng dẫn AV](src/av/README.md#bước-0--cài-đặt-10-phút) để vào thư mục nhánh và cài môi trường. Có thể mở [guide HTML](docs/guide/index.html) bằng trình duyệt ngay trên máy.

## Lịch buổi học (3 giờ)

**Nhánh Robot**

```mermaid
flowchart LR
    S["0:00 Cài đặt<br/>check"] --> K["0:10 Tay 2 khâu + lưới<br/>TODO 1–2"]
    K --> P["0:40 A*, RRT*, làm mượt<br/>TODO 3–5"]
    P --> C["1:25 Bám đường<br/>TODO 6–7"]
    C --> A["TN A · Ma trận<br/>predict A → matrix"]
    A --> B["2:00 TN B · Bản đồ pha<br/>predict B → phase"]
    B --> D["2:15 Thảo luận 10′<br/>diffusion planner"]
    D --> R["2:25 Báo cáo<br/>verify.py --rerun"]
```

**Nhánh AV**

```mermaid
flowchart LR
    S["0:00 Cài đặt<br/>check"] --> K["0:10 Xe đạp + A* đỗ xe<br/>TODO 1–2, TN C"]
    K --> Q["0:45 Đổi làn, PID, luật lái<br/>TODO 3–6, TN A"]
    Q --> B["1:30 Controller<br/>TODO 7, TN B"]
    B --> D["2:15 Thảo luận 10′<br/>diffusion planner"]
    D --> R["2:25 Báo cáo<br/>verify.py --rerun"]
```

Xem [checkpoint của nhánh bạn chọn](CHECKPOINTS.md).

## Tài liệu từng nhánh

| | Robot | AV |
|---|---|---|
| Hướng dẫn | [README](src/robot/README.md) | [README](src/av/README.md) |
| Checkpoint 3 giờ | [CHECKPOINTS](src/robot/CHECKPOINTS.md) | [CHECKPOINTS](src/av/CHECKPOINTS.md) |
| Rubric | [RUBRIC](src/robot/RUBRIC.md) | [RUBRIC](src/av/RUBRIC.md) |
| Nộp bài | [SUBMISSION](src/robot/SUBMISSION.md) | [SUBMISSION](src/av/SUBMISSION.md) |
| Quy tắc riêng | [RULES](src/robot/RULES.md) | [RULES](src/av/RULES.md) |
| Đọc thêm (không code) | [READING](docs/READING.md): diffusion planner, CBF-QP safety filter | |

## Luật chơi

Bản đầy đủ: [quy tắc chung](RULES.md) và quy tắc riêng của nhánh.

> [!IMPORTANT]
> - **Seed cá nhân theo MSSV.** Mọi lệnh chạy thí nghiệm nhận `--mssv`. Seed tuning và seed eval sinh từ MSSV của bạn, nên bài của mỗi người khác nhau.
> - **Chọn trên seed tuning, báo trên seed eval.** Dùng seed eval để chọn tham số thì số đo lạc quan hơn thực tế, và bài bị giới hạn ở 60 điểm.
> - **Mọi xếp hạng phải ghi rõ theo metric nào và ở tốc độ (hoặc mức trễ) nào.** Câu "Stanley tốt hơn" thiếu cả hai, nên không được tính điểm.
> - **Lấy số đo thực nghiệm từ file kết quả do code nộp sinh ra.** Với phép tính tay, ghi công thức và tham số đã dùng. Không sửa tay file kết quả, không sửa hay xoá test, không sửa `verify.py` hay các file ghi "given", không đổi lưới quét bắt buộc.
> - Không commit token, mật khẩu hay khoá API.

## Nộp bài

Nộp bài của nhánh chính theo [hướng dẫn nộp](SUBMISSION.md). Nếu hoàn thành cả hai nhánh, giữ nhánh phụ trong cùng fork, chạy `python verify.py --rerun` trong thư mục của cả hai nhánh và thêm mục `# Nhánh phụ` vào cuối cùng tệp báo cáo. Xem [quy định điểm cộng](RUBRIC.md#điểm-cộng-khi-hoàn-thành-cả-hai-nhánh).

## Bản đồ repo

```text
README.md              trang này
CHECKPOINTS.md         các mốc thực hành của hai nhánh
RUBRIC.md              tiêu chí chấm
RULES.md               quy tắc chung
SUBMISSION.md          tên fork, các tệp cần nộp và hạn nộp
src/av/                nhánh AV, làm TODO trong av_lab/solution.py
src/robot/             nhánh Robot, làm TODO trong robot_lab/solution.py
report/individual/     mẫu báo cáo AV và Robot
docs/                  guide HTML và bài đọc thảo luận
```

<details>
<summary><b>Lỗi thường gặp</b></summary>

| Triệu chứng | Nguyên nhân | Cách gỡ |
|---|---|---|
| `No such file or directory: requirements.txt` | chạy ở thư mục gốc | `cd src/robot` hoặc `cd src/av` trước |
| PowerShell chặn `Activate.ps1` | chính sách chạy script của Windows | dùng thẳng `.\.venv\Scripts\python.exe` thay cho `python` |
| Test TODO báo `NotImplementedError` | chưa làm TODO đó | bình thường trên starter, làm xong TODO thì test chuyển PASS |
| `ModuleNotFoundError: robot_lab` / `av_lab` / `avsim` | chạy script từ sai thư mục | mọi lệnh chạy từ trong `src/robot/` hoặc `src/av/` |
| Báo thiếu dự đoán | chưa ghi dự đoán cho thí nghiệm sắp chạy | Ghi `predict` cho đúng thí nghiệm theo [hướng dẫn AV](src/av/README.md#lệnh-tóm-tắt) hoặc [hướng dẫn Robot](src/robot/README.md#lệnh-tóm-tắt), rồi chạy thí nghiệm đó. |
| `verify.py` báo `solution_sha` lệch | code đã đổi sau khi sinh kết quả | Tạo lại kết quả bằng [hướng dẫn AV](src/av/README.md#chạy-lại-thí-nghiệm) hoặc [hướng dẫn Robot](src/robot/SUBMISSION.md#chạy-lại-sau-khi-sửa-code), rồi kiểm lại theo hướng dẫn nộp của nhánh. |
| Xe AV không hoàn thành ở một số mức trễ | nếu mọi test đều PASS thì có thể không phải lỗi code, mà là hiện tượng bài muốn bạn đo | ghi vào báo cáo kèm số đo và cơ chế bạn đề xuất |

</details>

## Ghi công

- **Nhánh AV:** gói `src/av/avsim/` lấy nguyên từ **AI20K-AV-SIM (tác giả: anh Nguyễn Mậu Dũng)**, MIT licence, "Copyright (c) 2026 av-sim contributors", commit `e1486df`. Xem [`src/av/LICENSE`](src/av/LICENSE) và [`src/av/NOTICE`](src/av/NOTICE). Cấu trúc rubric 35/20/20/15/10 và các mức thử thách bonus cũng lấy từ lab Ngày 10 của anh Dũng. Trễ actuator được bọc bên ngoài (`av_lab/delay.py`), không sửa AV-SIM.
- **Nhánh Robot:** mô phỏng robot vi sai, LiDAR 2D và tay 2 khâu (`src/robot/robot_lab/world.py`) viết riêng cho lab bằng numpy. Clip quay từ repo mô phỏng robot `track4-sim-resources` của Track 4, do **Trần Đình Minh Vương (CAIR, lead mảng làm dữ liệu cho Imitation learning from Demonstrations)** phát triển. Quy tắc seed cá nhân giống `avsim.seeds.student_seed`.

VinUniversity · AI20K · Track 4.

## Góp ý bài lab (30 giây)

- **L3:** mở [Form góp ý K5](https://docs.google.com/forms/d/e/1FAIpQLSd8Mh7YkGEn-hnaePgbli4KqJ8-rkzCrFOIjr3YyCcrDs1UHA/viewform), chọn **Track 4** và **L3 · Day25**.
- **L4:** gửi góp ý qua kênh lớp, ghi **L4 · Day25 · Track 4 · Planning & Control**.
