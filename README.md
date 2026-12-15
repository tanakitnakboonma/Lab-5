# jfet-analyzer

> Repository: [github.com/tanakitnakboonma/Lab-5](https://github.com/tanakitnakboonma/Lab-5)

N-channel JFET **Transfer Characteristic** และ **DC Self-Bias Q-Point**
ด้วยแบบจำลอง Shockley (อุดมคติ) — โครงงานเดี่ยว Lab 05, ENG29 2121

โปรแกรมรับพารามิเตอร์ของอุปกรณ์/วงจร แล้วสร้างกราฟ `ID (mA)` vs `VGS (V)`,
แก้สมการ Self-Bias ด้วย Bisection, รายงาน Q-point พร้อมตรวจว่า
แบบจำลอง Saturation ยังใช้ได้หรือไม่

![Transfer curve](outputs/transfer_curve.png)

![Q-point](outputs/qpoint.png)

## ความต้องการของระบบ

- Python 3.10 ขึ้นไป
- `matplotlib` (dependency เดียว)

```bash
python -m pip install -r requirements.txt
```

## วิธีใช้

รันจากโฟลเดอร์ `jfet-analyzer/`

### 1) Transfer Curve + กราฟ

```bash
python -m src.cli transfer --idss 8 --vp -4 --out outputs/transfer_curve.png
```

```text
N-channel JFET transfer model (Shockley)
Inputs : IDSS = 8 mA, VP = -4 V
Range  : VP <= VGS <= 0 V   (VGS <= VP is cutoff)

   VGS (V)    ID (mA)   Status
   -------    -------   ------
    -4.000     0.0000   CUTOFF
    -2.000     2.0000   ACTIVE
     0.000     8.0000   ACTIVE

Saved plot: outputs/transfer_curve.png
```

### 2) กระแส Drain ที่ `VGS` เดียว

```bash
python -m src.cli point --idss 8 --vp -4 --vgs -2
```

```text
N-channel JFET transfer point
Input  : IDSS = 8 mA, VP = -4 V, VGS = -2 V
Status : ACTIVE
ID     : 2.000000 mA
Check  : IDSS*(1 - VGS/VP)^2 = 8*(0.5000)^2 = 2.000000 mA
```

### 3) Self-Bias Q-Point

```bash
python -m src.cli bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4 \
  --plot outputs/qpoint.png
```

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

กรณี `VDD` ต่ำเกินไป โปรแกรมจะขึ้น Warning แทนการรายงานว่าสำเร็จ:

```bash
python -m src.cli bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

```text
  VDSQ =    0.000 V
Saturation limit : VDS >= VGS - VP = 2.000 V
Region           : OHMIC (triode)
Result           : WARNING - model not applicable at this bias.
WARNING: VDS = 0.000 V < VGS - VP = 2.000 V: ...
```

### 4) ตรวจ Acceptance Cases J1–J6

```bash
python -m src.cli demo
```

```text
Summary: 6/6 cases PASS
```

## หน่วยที่ใช้

| ปริมาณ | หน่วย |
|---|---|
| กระแส (`IDSS`, `ID`) | mA |
| แรงดัน (`VP`, `VGS`, `VDD`, `VDS`) | V |
| ความต้านทาน (`RD`, `RS`) | kΩ |

`mA × kΩ = V` จึงไม่ต้องแปลงหน่วยกลางทาง แต่ต้องป้อนค่าตามหน่วยนี้เท่านั้น

## แบบจำลองและข้อจำกัด

```
ID = IDSS (1 − VGS/VP)^2      เมื่อ VP ≤ VGS ≤ 0
ID = 0                        เมื่อ VGS ≤ VP   (Cutoff)
```

Self-Bias: `VG ≈ 0`, `VGS = −ID·RS`, `VDS = VDD − ID(RD + RS)`
Q-point ใช้ได้เมื่อ `VDS ≥ VGS − VP` (Saturation) มิฉะนั้นโปรแกรมจะแจ้ง Warning

- N-channel JFET เท่านั้น และกำหนด `VP = VGS(off) < 0`
- `VGS > 0` อยู่นอกขอบเขต (ถูกปฏิเสธ)
- ไม่รวม AC, อุณหภูมิ, Breakdown, MOSFET, SPICE และ Web UI

## โครงสร้างโปรเจกต์

```text
jfet-analyzer/
├── README.md
├── requirements.txt
├── src/
│   ├── jfet_model.py    # Transfer model + กราฟ
│   ├── self_bias.py     # Q-point + Operating-region check
│   ├── acceptance.py    # Cases J1–J6
│   └── cli.py           # Command line interface
├── docs/
│   ├── ideas.md         # ไอเดียก่อน AI + AI review
│   ├── design.md        # Requirements, Contract, Architecture
│   └── validation.md    # Expected vs Observed และการคำนวณมือ
└── outputs/
    ├── transfer_curve.png
    ├── transfer_curve_4mA.png
    └── qpoint.png
```

## Validation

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

## การส่งงาน (GitHub)

สร้าง Repository ใหม่ (**ไม่ใช่ Repo BJT เดิม**) แล้วรันจากโฟลเดอร์นี้:

```bash
git init
git branch -M main
git add .
git commit -m "lab5: jfet design and verification"
git rev-parse HEAD
git remote add origin https://github.com/YOUR_USERNAME/jfet-analyzer.git
git push -u origin main
```

นำ URL ของ Repository และค่า SHA จาก `git rev-parse HEAD` ไปส่งใน Moodle

## เอกสารประกอบ

- [`docs/ideas.md`](docs/ideas.md) — แนวคิดและ Scope ก่อนใช้ AI + ข้อเสนอของ AI
- [`docs/design.md`](docs/design.md) — FR/NFR/Acceptance Criteria, I/O Contract, Data Flow
- [`docs/validation.md`](docs/validation.md) — หลักฐานการตรวจสอบ

---

ENG29 2121 · Lab 05 · Individual Project · ภาค 2/2569
