# jfet-analyzer — Lab 05 → Lab 06

> **Repository:** <https://github.com/tanakitnakboonma/Lab-5>
> **ผู้จัดทำ:** Tanakit Nakboonma (6806477) · ENG29 2121 Computer Programming for Electrical Engineers
> งานเดี่ยว · ภาค 2/2569

โปรเจกต์นี้เริ่มจาก **Lab 05** (JFET Transfer Characteristic + Self-Bias Q-Point แบบ CLI)
และต่อยอดเป็น **Lab 06: FET Bias & Q-Point Analyzer** ซึ่งเป็น Web App สำหรับวิเคราะห์
DC Q-point ของ **JFET, d-MOSFET และ e-MOSFET** ผ่านวงจร **Fixed, Self, Voltage-Divider
และ Drain-to-Gate Feedback Bias** ครบทั้ง 9 กรณี EE01–EE09

![หน้าเว็บ EE02 — JFET Self-Bias](docs/screenshots/ee02_fullpage.jpg)

---

## Lab 06 — FET Bias & Q-Point Analyzer (Web App)

### ความสามารถหลัก

- เลือกกรณีศึกษา **EE01–EE09** (case chips) หรือเลือกชนิด FET และวงจรไบอัสเองก็ได้
  โดยระบบกรองเฉพาะคู่ Device–Bias ที่รองรับ
- แสดง **I<sub>DQ</sub>, V<sub>GSQ</sub>, V<sub>DSQ</sub>, V<sub>DS(sat)</sub>**,
  Node Voltages **V<sub>G</sub>, V<sub>S</sub>, V<sub>D</sub>**, ชนิดอุปกรณ์, วงจรไบอัส
  และ **สถานะการทำงาน/Warning** (SATURATION / CUTOFF / OHMIC / INVALID)
- **Schematic** ของวงจรที่ใช้คำนวณจริง แยกสัญลักษณ์ JFET / d-MOSFET / e-MOSFET
  และวาง R<sub>D</sub>, R<sub>S</sub>, R<sub>1</sub>, R<sub>2</sub>, R<sub>G</sub> ตามวงจร
- **กราฟ Transfer Characteristic × Bias Line** (แกน V<sub>GS</sub>–I<sub>D</sub>)
  แสดงจุดตัด Q, โซน CUTOFF และแถบ `VGS > 0 not allowed` ของ JFET
- **กราฟ DC Drain Load Line** (แกน V<sub>DS</sub>–I<sub>D</sub>) พร้อมจุด Q และขอบเขต Saturation
- จุด Q บนกราฟเป็นสีน้ำเงิน `Q-point` เมื่อผลผ่าน Saturation และเปลี่ยนเป็นสีส้ม
  `Q (not validated)` เมื่อเป็น CUTOFF/OHMIC/INVALID เพื่อไม่ให้กราฟดูเหมือนยืนยันผลที่ใช้ไม่ได้
- **สมการและขั้นตอนแทนค่า** พร้อมหน่วย (V, mA, kΩ, mA/V²) ครบทุกขั้น
  และมีข้อตกลงอ้างอิงกราวด์ 0 V (`VGS = VG − VS`, `VDS = VD − VS`), ทิศทางกระแส
  และหลักการเลือกรากทางฟิสิกส์กำกับใต้หัวข้อสมการ
- **Parameter study (Sensitivity)**: เลือกพารามิเตอร์ที่จะ sweep (VDD, RD, VG, RS, R1, R2, RG,
  IDSS, VP, VT, K ตามความเกี่ยวข้องกับวงจร) แล้วได้ทั้งกราฟและตาราง Q-point ใหม่
  ที่คำนวณสดทุกแถว กราฟแยก marker `Valid Q` (จุดทึบ) / `Cutoff (ID=0)` (วงกลมกลวง) /
  `Not validated` (สี่เหลี่ยมสีส้ม) และเมื่อเปลี่ยนกรณี/Device/Bias ระบบจะรีเซ็ตพารามิเตอร์
  sweep เป็นค่าเริ่มต้นของวงจรใหม่ให้อัตโนมัติ
- **Model limits**: ปุ่มทดลอง Cutoff (EE07 VG = 1 V) และ Ohmic warning (EE02 VDD = 6 V)
  รวมถึงปฏิเสธ Input นอกขอบเขต (เช่น JFET VG = +1 V, VP = +1 V, วงจรที่ไม่รองรับ)
- กราฟทุกภาพเป็น **SVG ที่สร้างจากฝั่ง Python เอง** (`src/charts.py`, `src/schematic.py`)
  ไม่ใช้ JavaScript chart library

### วิธีติดตั้งและเปิดระบบ

ต้องใช้ Python 3.10 ขึ้นไป (พัฒนาและทดสอบบน Python 3.12.7)

```powershell
# จากโฟลเดอร์ jfet-analyzer/
python -m pip install -r requirements.txt
python -m src.webapp
```

แล้วเปิดเบราว์เซอร์ที่ **<http://127.0.0.1:5000>**

- หน้าเว็บหลัก: `GET /` (รองรับ query string เช่น `/?case=EE03` หรือ
  `/?case=EE08&device=emos&bias=divider&...`)
- JSON API สำหรับ live update: `GET /api/solve?case=EE03&...`
- Health check: `GET /health` → `{"status": "ok", "lab": "06", "cases": 9}`

**การใช้งาน:** คลิกปุ่ม EE01–EE09 เพื่อโหลดค่าอ้างอิง → แก้ค่าในช่องพารามิเตอร์ →
ผลลัพธ์ กราฟ สมการ และ Sensitivity จะอัปเดตอัตโนมัติ (หรือกดปุ่ม "คำนวณ Q-point")
ปุ่ม "รีเซ็ตกรณี" จะคืนค่าอ้างอิงของกรณีที่เลือก

### หน่วยที่ใช้

| ปริมาณ | หน่วย |
|---|---|
| กระแส (`IDSS`, `IDQ`, `ID`) | mA |
| แรงดัน (`VDD`, `VP`, `VT`, `VG`, `VGS`, `VDS`, `VG`, `VS`, `VD`) | V |
| ความต้านทาน (`RD`, `RS`, `R1`, `R2`, `RG`) | kΩ |
| ค่าคงที่ของ e-MOSFET (`K`) | mA/V² |

`mA × kΩ = V` จึงไม่ต้องแปลงหน่วยกลางทาง

### สมการและแบบจำลอง

```
JFET / d-MOSFET : ID = IDSS (1 − VGS/VP)^2      (VP < 0, VP ≤ VGS; JFET ต้อง VGS ≤ 0)
e-MOSFET        : ID = K (VGS − VT)^2           (VT > 0, VGS > VT)
                  VGS ≤ VT → Cutoff (ID = 0, ไม่ใช้ square law)

Fixed Bias      : VGS = VG
Self-Bias       : VG = 0, VGS = −ID·RS
Voltage Divider : VG = VDD·R2/(R1+R2), VGS = VG − ID·RS
Drain Feedback  : VG = VD = VDD − ID·RD (IG ≈ 0, Source grounded)

VS = ID·RS , VD = VDD − ID·RD , VDS = VD − VS
Saturation check: VDS ≥ VGS − VP  (JFET/d-MOSFET)  หรือ  VDS ≥ VGS − VT  (e-MOSFET)
```

ระบบแก้สมการ Intersection ด้วย **Bisection** บนช่วงรากทางฟิสิกส์ แล้วตรวจ Operating Region
ก่อนรายงานผลเสมอ ถ้าไม่ผ่านจะรายงาน `CUTOFF`, `OHMIC (triode)` หรือ `INVALID` พร้อม Warning
แทนการยืนยันว่าเป็น Q-point ที่ใช้ได้ (ER-02)

### ตารางกรณีอ้างอิง EE01–EE09 (ผลรันจริง)

| Case | Device | Bias | Inputs (V, kΩ, mA, mA/V²) | IDQ (mA) | VGSQ (V) | VDSQ (V) | สถานะ |
|---|---|---|---|---|---|---|---|
| EE01 | JFET | Fixed | VDD=15, RD=2, IDSS=8, VP=−4, VG=−2 | 2.000 | −2.000 | 11.000 | SATURATION |
| EE02 | JFET | Self | VDD=15, RD=2, RS=1, IDSS=8, VP=−4 | 2.000 | −2.000 | 9.000 | SATURATION |
| EE03 | JFET | Divider | VDD=15, RD=1, RS=1, R1=400, R2=100, IDSS=8, VP=−4 | 4.127 | −1.127 | 6.746 | SATURATION |
| EE04 | d-MOSFET | Fixed | VDD=15, RD=0.5, IDSS=8, VP=−4, VG=+1 | 12.500 | 1.000 | 8.750 | SATURATION |
| EE05 | d-MOSFET | Self | VDD=15, RD=2, RS=1, IDSS=8, VP=−4 | 2.000 | −2.000 | 9.000 | SATURATION |
| EE06 | d-MOSFET | Divider | VDD=15, RD=0.5, RS=0.2, R1=400, R2=100, IDSS=8, VP=−4 | 11.266 | 0.747 | 7.114 | SATURATION |
| EE07 | e-MOSFET | Fixed | VDD=15, RD=2, VT=2, K=1, VG=+4 | 4.000 | 4.000 | 7.000 | SATURATION |
| EE08 | e-MOSFET | Divider | VDD=15, RD=2, RS=0.5, R1=200, R2=100, VT=2, K=0.5 | 2.000 | 4.000 | 10.000 | SATURATION |
| EE09 | e-MOSFET | Feedback | VDD=12, RD=2, VT=2, K=1 (RG จาก Drain ถึง Gate) | 4.000 | 4.000 | 4.000 | SATURATION |

- **EE01** เลือก `VG = −2 V` ซึ่งเป็น V<sub>GS</sub> ของ Q-point EE02 (อุปกรณ์ชุดเดียวกัน
  `IDSS = 8 mA, VP = −4 V`) → `ID = 2 mA` แต่ไม่มี RS จึงได้ `VDS = 11 V`
- **EE05** ใช้ค่าเดียวกับ EE02 ตามที่ใบงานแนะนำ เพราะ d-MOSFET ใช้ Shockley ในช่วง
  depletion เดียวกับ JFET

### หลักฐานและผลตรวจสอบ

รายละเอียดทั้งหมดอยู่ใน **[`docs/lab06_validation.md`](docs/lab06_validation.md)**
(การคำนวณมือ, การเลือก physical root, คำตอบคำถามการเรียนรู้ทั้ง 5 ข้อ, mapping rubric)

```powershell
python -m src.verify_lab06   # ตรวจ EE01–EE09 + cutoff + ohmic + sensitivity → ALL CHECKS PASS
python -m src.verify_web     # ตรวจหน้าเว็บ, /api/solve, /health, HTML/SVG → ALL WEB CHECKS PASS
python -m src.cli demo       # ตรวจ Lab 05 เดิม → 6/6 cases PASS
```

| การตรวจ | หลักฐาน |
|---|---|
| Coverage EE01–EE09 | ตารางด้านบน + ภาพ `ee01_result.jpg`, `ee04_charts.jpg`, `ee05_result.jpg`, `ee06_result.jpg`, `ee07_charts.jpg`, `ee08_result.jpg`, `ee09_charts.jpg` |
| Equation Consistency | เอกสารข้อ 2: คำนวณมือ EE02 (JFET), EE03 (JFET divider), EE04/EE06 (d-MOSFET), EE07/EE08/EE09 (e-MOSFET) เทียบกับผลโปรแกรม + ภาพ `ee03_equations.jpg` |
| Graphical Q-point | ภาพ `ee02_fullpage.jpg` (Q สีน้ำเงิน `Q-point` บน Transfer × Bias และ Load Line), `ee03_charts.jpg`, `ee08_charts.jpg`, `ee09_charts.jpg`; กรณี Cutoff/Ohmic ใช้จุดสีส้ม `Q (not validated)` (`ee07_cutoff_charts.jpg`, `ee02_ohmic_charts.jpg`) |
| Sensitivity | ภาพ `ee03_sensitivity.jpg`, `ee07_sensitivity.jpg` (Valid Q vs Not validated), `ee02_ohmic_sensitivity.jpg`, `ee07_cutoff_sensitivity.jpg`; EE03 RS 0.5→2 kΩ ให้ IDQ 6.686→2.404 mA; EE08 VT 1.4→2.6 V ให้ IDQ 2.621→1.424 mA; EE07 VG 3→4.5 V ให้ IDQ 1.0→6.25 mA และ VG 5 V เป็น INVALID (VDS = −3 V); RG ไม่เปลี่ยน Q |
| Model Limits | ภาพ `ee07_cutoff.jpg` + `ee07_cutoff_charts.jpg` + `ee07_cutoff_sensitivity.jpg` (EE07 VG=1 V → CUTOFF + Warning), `ee02_ohmic_warning.jpg` + `ee02_ohmic_charts.jpg` + `ee02_ohmic_sensitivity.jpg` (EE02 VDD=6 V → OHMIC warning), `input_check_er02.jpg` (EE01 VG=+1 V ถูกปฏิเสธ) |

#### ภาพหน้าจอจาก Web UI จริง (`docs/screenshots/`)

| ภาพ | คำอธิบาย |
|---|---|
| ![inputs](docs/screenshots/ee01_inputs.jpg) | หน้าเลือกกรณีและฟอร์มพารามิเตอร์ |
| ![ee03 charts](docs/screenshots/ee03_charts.jpg) | EE03 JFET Divider: Transfer × Bias Line และ DC Load Line |
| ![ee06 result](docs/screenshots/ee06_result.jpg) | EE06 d-MOSFET Divider: Q-point, Node Voltages, Note และ Schematic |
| ![ee07 cutoff](docs/screenshots/ee07_cutoff.jpg) | Model limit: EE07 VG = 1 V → CUTOFF + Warning |
| ![ee07 cutoff charts](docs/screenshots/ee07_cutoff_charts.jpg) | Model limit (Cutoff): กราฟแสดงจุดสีส้ม `Q (not validated)` |
| ![ee07 cutoff sensitivity](docs/screenshots/ee07_cutoff_sensitivity.jpg) | Model limit (Cutoff): Sensitivity แสดง `Cutoff (ID=0)` |
| ![ee07 sensitivity](docs/screenshots/ee07_sensitivity.jpg) | EE07: Sensitivity ของ VG แสดง `Valid Q` และ `Not validated` (VG = 5 V) |
| ![ee02 ohmic](docs/screenshots/ee02_ohmic_warning.jpg) | Model limit: EE02 VDD = 6 V → OHMIC (triode) + Warning |
| ![ee02 ohmic charts](docs/screenshots/ee02_ohmic_charts.jpg) | Model limit (Ohmic): กราฟแสดงจุดสีส้ม `Q (not validated)` และโซน OHMIC |
| ![ee02 ohmic sensitivity](docs/screenshots/ee02_ohmic_sensitivity.jpg) | Model limit (Ohmic): Sensitivity แสดง `Not validated` |
| ![ee03 equations](docs/screenshots/ee03_equations.jpg) | ข้อตกลงอ้างอิงกราวด์ 0 V/หน่วย/หลักการเลือกราก + ขั้นตอนแทนค่าสมการครบ 7 ขั้น |
| ![ee03 sensitivity](docs/screenshots/ee03_sensitivity.jpg) | กราฟ Sensitivity ของ IDQ ต่อ RS |

### Mapping กับ Rubric (10 คะแนน)

| เกณฑ์ | คะแนน | หลักฐาน |
|---|---|---|
| Device & Bias Coverage | 2 | EE01–EE09 ครบ 3 ตระกูล FET × 4 วิธีไบอัสใน `src/cases.py` และ UI |
| Q-point Equations & Units | 3 | Bisection + region check + สมการแทนค่าพร้อมหน่วย + Node Voltages; ตรวจมือใน `docs/lab06_validation.md` ข้อ 2 |
| Engineering Graphs | 2 | Transfer × Bias Line, DC Drain Load Line, Sensitivity จาก Q เดียวกัน (`src/charts.py`) + สถานะ `Q-point` / `Q (not validated)` และ marker `Valid Q` / `Cutoff` / `Not validated` |
| Parameter Study & Model Validity | 2 | Parameter study สดทุกแถว (รีเซ็ต sweep อัตโนมัติเมื่อเปลี่ยนวงจร) + Cutoff/Ohmic/Invalid + Warning (`docs/lab06_validation.md` ข้อ 4–6) |
| Demonstration & Engineering Explanation | 1 | วิธีรัน + ภาพหน้าจอจริง + `verify_lab06`/`verify_web` ผ่าน + คำตอบคำถามการเรียนรู้ 5 ข้อ |

### โครงสร้างไฟล์ (Lab 06 เพิ่มจาก Lab 05)

```text
jfet-analyzer/
├── README.md
├── requirements.txt          # Flask + matplotlib
├── src/
│   ├── fet_model.py          # Device/Bias/QPoint model, Bisection, region check, สมการ
│   ├── cases.py              # ค่าอ้างอิง EE01–EE09 + SUPPORTED
│   ├── charts.py             # SVG: Transfer × Bias, Load Line, Sensitivity
│   ├── schematic.py          # SVG schematic แยก JFET / d-MOSFET / e-MOSFET
│   ├── webapp.py             # Flask routes: /, /api/solve, /health
│   ├── verify_lab06.py       # ตรวจ EE01–EE09, model limits, sensitivity direction
│   ├── verify_web.py         # ตรวจ Web UI/API/HTML/SVG ผ่าน Flask test client
│   ├── jfet_model.py         # (Lab 05) Transfer model + กราฟ matplotlib
│   ├── self_bias.py          # (Lab 05) Self-Bias Q-point + region check
│   ├── acceptance.py         # (Lab 05) Cases J1–J6
│   └── cli.py                # (Lab 05) CLI
├── templates/
│   ├── index.html            # หน้าเว็บหลัก (ฟอร์ม + initial result)
│   └── _result.html          # partial: การ์ด Q, กราฟ, สมการ, Sensitivity
├── static/
│   ├── style.css
│   └── app.js                # live update, case chips, field visibility, sweep selector
├── docs/
│   ├── lab06_validation.md   # หลักฐาน Lab 06 (Coverage/Equations/Graphs/Sensitivity/Limits/Q&A)
│   ├── screenshots/          # ภาพหน้าจอจริงจาก Web UI
│   ├── ideas.md              # (Lab 05) ไอเดียก่อน AI + AI review
│   ├── design.md             # (Lab 05) Requirements, Contract, Architecture
│   └── validation.md         # (Lab 05) Expected vs Observed และการคำนวณมือ
└── outputs/                  # (Lab 05) กราฟ matplotlib
```

### ข้อจำกัดที่ควรทราบ

- เป็นแบบจำลอง DC อุดมคติ ไม่รวม AC, cap, อุณหภูมิ, breakdown, channel-length modulation
- JFET: `VP ≤ VGS ≤ 0` เท่านั้น; `VGS > 0` ถูกปฏิเสธ
- d-MOSFET: ใช้ Shockley ได้ทั้ง depletion/enhancement (`VGS > VP`)
- e-MOSFET: นำกระแสเมื่อ `VGS > VT`; `VGS ≤ VT` เป็น Cutoff
- `RG` ไม่เปลี่ยน Q-point ในอุดมคติเพราะ `IG ≈ 0` (มีไว้ครบวงจรและแสดงใน schematic)
- ไม่รองรับ JFET/d-MOSFET กับ Drain Feedback และ e-MOSFET กับ Self-Bias (นอก EE01–EE09)
- Sensitivity sweep ค่าที่ทำให้ไม่มี physical root / หลุด region จะแสดง `NO ROOT` / `CUTOFF` / `INVALID`

---

## Lab 05 — JFET Transfer Characteristic & Self-Bias Q-Point (CLI เดิม ยังใช้งานได้)

ส่วนนี้คือโค้ด Lab 05 เดิมที่ถูกเก็บไว้และยังผ่านการตรวจ 6/6 cases (ถูกนำมาใช้เป็นฐาน
ของ `src/fet_model.py` และหน้าตา UI ใน Lab 06)

### วิธีใช้ CLI

รันจากโฟลเดอร์ `jfet-analyzer/`

```powershell
# 1) Transfer Curve + กราฟ
python -m src.cli transfer --idss 8 --vp -4 --out outputs/transfer_curve.png

# 2) กระแส Drain ที่ VGS เดียว
python -m src.cli point --idss 8 --vp -4 --vgs -2

# 3) Self-Bias Q-Point
python -m src.cli bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4 --plot outputs/qpoint.png

# 4) ตรวจ Acceptance Cases J1–J6
python -m src.cli demo
```

ตัวอย่างผล `bias` ปกติ:

```text
N-channel JFET self-bias Q-point
Inputs : VDD = 15 V, RD = 2 kOhm, RS = 1 kOhm, IDSS = 8 mA, VP = -4 V
Model  : VG = 0 (IG ~ 0), VGS = -ID*RS, ID = IDSS*(1 - VGS/VP)^2

  VG   =    0.000 V
  VS   =    2.000 V
  VD   =   11.000 V
  IDQ  =   2.0000 mA
  VGSQ =   -2.000 V
  VDSQ =    9.000 V

Saturation limit : VDS >= VGS - VP = 2.000 V
Region           : SATURATION
Result           : VALID - the Shockley saturation model applies.
```

กรณี `VDD` ต่ำเกินไป (เช่น `--vdd 6`) จะได้ `OHMIC (triode)` + `WARNING` แทนการรายงานว่าสำเร็จ

### Validation Lab 05

ผลรันจริงและวิธีคำนวณมืออยู่ใน [`docs/validation.md`](docs/validation.md)
สรุป: **6/6 cases PASS** (J1–J3 Transfer Model, J4–J5 Self-Bias/Region, J6 Validation)

| Case | ผล |
|---|---|
| J1 `VGS = 0` | PASS — `ID = 8 mA` |
| J2 `VGS = VP` | PASS — `ID = 0`, CUTOFF |
| J3 `VGS = −2 V` | PASS — `ID = 2 mA` |
| J4 Self-Bias 15 V | PASS — `2 mA / −2 V / 9 V`, SATURATION |
| J5 Self-Bias 6 V | PASS — Q-point เดิม + WARNING (Ohmic) |
| J6 Input ผิด | PASS — `ValueError` ทั้งสองกรณี |

### เอกสารประกอบ

- [`docs/lab06_validation.md`](docs/lab06_validation.md) — **Lab 06**: Coverage, Equation
  Consistency, Graphical Q-point, Sensitivity, Model Limits, คำตอบคำถามการเรียนรู้ 5 ข้อ
- [`docs/ideas.md`](docs/ideas.md) — แนวคิดและ Scope ก่อนใช้ AI + ข้อเสนอของ AI (Lab 05)
- [`docs/design.md`](docs/design.md) — FR/NFR/Acceptance Criteria, I/O Contract, Data Flow (Lab 05)
- [`docs/validation.md`](docs/validation.md) — หลักฐานการตรวจสอบ Lab 05

## การส่งงาน

- Repository URL: **<https://github.com/tanakitnakboonma/Lab-5>** (branch `main`)
- วิธีเปิดระบบ: `python -m pip install -r requirements.txt` แล้ว `python -m src.webapp`
  → เปิด <http://127.0.0.1:5000>
- Commit SHA ล่าสุดดูได้จาก `git rev-parse HEAD` หรือหน้า Commits ของ Repository

---

ENG29 2121 · Lab 05 & Lab 06 · Individual Project · Tanakit Nakboonma (6806477) · ภาค 2/2569
