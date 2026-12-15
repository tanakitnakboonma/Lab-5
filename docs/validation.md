# Validation — JFET Analyzer

การตรวจสอบผลของโปรแกรมเทียบกับสมการที่คำนวณด้วยมือ
(Instructor reference cases J1–J6 จากใบงาน Lab 05)

- วันที่รัน: 15 ธันวาคม 2569
- เครื่อง: Windows, Python 3.12.7, matplotlib 3.11.1
- โฟลเดอร์: `jfet-analyzer/`
- วิธีรันทั้งหมด: `python -m src.cli demo`

> หลักฐานในเอกสารนี้มาจาก **ผลรันจริงของโปรแกรม** ไม่ได้ใช้ภาพกราฟ
> แทนการคำนวณ และทุกกรณีมี Expected ที่คำนวณมือก่อนเทียบ

---

## 1. สรุปผล (6/6 PASS)

| Case | Input / เงื่อนไข | Expected (คำนวณมือ) | Observed (โปรแกรม) | ผล |
|---|---|---|---|---|
| J1 | `IDSS = 8 mA`, `VP = −4 V`, `VGS = 0 V` | `ID = 8.000000 mA`, ACTIVE | `ID = 8.000000 mA`, ACTIVE | **PASS** |
| J2 | `IDSS = 8 mA`, `VP = −4 V`, `VGS = −4 V` | `ID = 0 mA`, CUTOFF | `ID = 0.000000 mA`, CUTOFF | **PASS** |
| J3 | `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V` | `ID = 2.000000 mA` | `ID = 2.000000 mA` | **PASS** |
| J4 | `VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V` | `IDQ = 2 mA`, `VGSQ = −2 V`, `VDSQ = 9 V`, SATURATION | `IDQ = 2.0000 mA`, `VGSQ = −2.0000 V`, `VDSQ = 9.0000 V`, SATURATION | **PASS** |
| J5 | เปลี่ยนเฉพาะ `VDD = 6 V` จาก J4 | Q-point เดิม แต่ `VDSQ = 0 V` และต้องมี Warning (ไม่ใช่ Saturation) | `IDQ = 2.0000 mA`, `VGSQ = −2.0000 V`, `VDSQ = 0.0000 V`, OHMIC + WARNING | **PASS** |
| J6 | `VP = +4 V` และ `VGS = +1 V` | ต้องถูกปฏิเสธทั้งคู่ | `ValueError` ทั้งคู่ | **PASS** |
| AC-07 | `IDSS = 4 mA`, `VP = −4 V`, `VGS = 0 V` | `ID = 4.000 mA` (ครึ่งหนึ่งของ J1) | `ID = 4.0000 mA` และกราฟเปลี่ยนจริง | **PASS** |

ผลรวมจาก `demo`: **Summary: 6/6 cases PASS**

---

## 2. การคำนวณอ้างอิงด้วยมือ

### 2.1 Transfer Model (J3)

สมการ Shockley (N-channel, `VP < 0`):

```
ID = IDSS (1 − VGS / VP)^2
```

แทนค่า `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V`:

```
ID = 8 (1 − (−2)/(−4))^2
   = 8 (1 − 0.5)^2
   = 8 × 0.25
   = 2.000 mA
```

โปรแกรมแสดง `ID = 2.000000 mA` → ตรงกัน (PASS)

### 2.2 Self-Bias Q-Point (J4)

เงื่อนไขวงจร: Gate ต่อกราวด์ผ่าน `RG` ทำให้ `IG ≈ 0` และ `VG ≈ 0`

```
VGS = −ID · RS = −ID × 1 kΩ        (ID เป็น mA → VGS เป็น V)
ID  = 8 (1 − VGS / (−4))^2
```

แทน `VGS = −ID`:

```
ID = 8 (1 − ID/4)^2
ID = 8 − 4·ID + 0.5·ID²
0.5·ID² − 5·ID + 8 = 0
ID² − 10·ID + 16 = 0
ID = (10 ± √(100 − 64)) / 2 = (10 ± 6) / 2
```

ได้สองราก: `ID = 8 mA` และ `ID = 2 mA`

**การเลือกรากทางฟิสิกส์ (Physical Root):**

| ราก | `VGS = −ID·RS` | อยู่ใน `−4 ≤ VGS ≤ 0` ? | สรุป |
|---|---|---|---|
| `ID = 8 mA` | `−8 V` | ไม่ (`VGS < VP`) | ทิ้ง — อุปกรณ์ Cutoff แล้วสมการไม่ใช้ |
| `ID = 2 mA` | `−2 V` | ใช่ | **ใช้ค่านี้** |

ตรวจต่อ:

```
VDS = VDD − ID (RD + RS) = 15 − 2 (2 + 1) = 9 V
VGS − VP = −2 − (−4) = 2 V
9 V ≥ 2 V  →  Saturation  ✔
```

โปรแกรมรายงาน `IDQ = 2.0000 mA`, `VGSQ = −2.0000 V`, `VDSQ = 9.0000 V`,
`SATURATION` → ตรงกับการคำนวณมือ (PASS)

---

## 3. ผลรันจริง (คัดลอกจาก Terminal)

### 3.1 J1 — `VGS = 0 V`

```text
N-channel JFET transfer point
Input  : IDSS = 8 mA, VP = -4 V, VGS = 0 V
Status : ACTIVE
ID     : 8.000000 mA
Check  : IDSS*(1 - VGS/VP)^2 = 8*(1.0000)^2 = 8.000000 mA
```

### 3.2 J2 — `VGS = VP` (Cutoff)

```text
N-channel JFET transfer point
Input  : IDSS = 8 mA, VP = -4 V, VGS = -4 V
Status : CUTOFF
ID     : 0.000000 mA
Check  : VGS <= VP, so the channel is pinched off (ID ~ 0 mA).
```

### 3.3 J4 — Self-Bias ปกติ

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

ตรวจไขว้: `VG − VGS = 0 − (−2) = 2 V = VS = ID·RS = 2 mA × 1 kΩ` ✔

### 3.4 J5 — `VDD = 6 V` ต้องได้ Warning

```text
  VG   =    0.000 V
  VS   =    2.000 V
  VD   =    2.000 V
  IDQ  =   2.0000 mA
  VGSQ =   -2.000 V
  VDSQ =    0.000 V

Saturation limit : VDS >= VGS - VP = 2.000 V
Region           : OHMIC (triode)
Result           : WARNING - model not applicable at this bias.
WARNING: VDS = 0.000 V < VGS - VP = 2.000 V: the JFET is in the ohmic
region, so the Shockley/self-bias Q-point is NOT valid (model not applicable).
```

**สรุป J5:** สมการทั้งสองยังให้ราก `ID = 2 mA` เท่าเดิม แต่เมื่อ `VDD` ลดลง
`VDS` เหลือ 0 V ซึ่งน้อยกว่า `VGS − VP = 2 V` อุปกรณ์จึงอยู่ใน Ohmic Region
โปรแกรม **ไม่รายงานว่าเป็น Q-point ที่ใช้ได้** แต่ขึ้น Warning ตามที่ออกแบบ
(ตรงกับ NFR-02 / AC-05)

### 3.5 J6 — Input ผิดแบบจำลอง

```text
ERROR: VGS = 1 V is outside the model range (VP <= VGS <= 0).
Forward gate bias is not covered by Lab 05.

ERROR: VP must be < 0 V for an N-channel JFET (got 0 V).
This project defines VP = VGS(off).
```

ทั้งสองกรณีจบด้วย exit code `2` และไม่มีตัวเลขผลลัพธ์ถูกพิมพ์ออกมา

### 3.6 AC-07 — เปลี่ยน `IDSS` แล้วกราฟเปลี่ยนจริง

```text
Inputs : IDSS = 4 mA, VP = -4 V
...
    -2.000     1.0000   ACTIVE
     0.000     4.0000   ACTIVE
Saved plot: outputs/transfer_curve_4mA.png
```

`ID` ที่ทุกจุดเป็นครึ่งหนึ่งของกรณี `IDSS = 8 mA` และไฟล์
`outputs/transfer_curve_4mA.png` ถูกสร้างใหม่จริง

---

## 4. ข้อจำกัดที่บันทึกไว้

1. เป็นแบบจำลอง DC อุดมคติ (Shockley) ไม่รวมความต้านทานภายใน,
   อุณหภูมิ, Capacitance และ Breakdown
2. ใช้ได้เฉพาะ N-channel JFET และ `VP < 0`
3. `VGS > 0` (Forward gate bias) อยู่นอก Scope และถูกปฏิเสธ
4. ใน Ohmic Region โปรแกรมยังแก้สมการได้ แต่ผลไม่ใช่ Q-point ที่เชื่อถือได้
   จึงต้องอ่าน Warning ประกอบเสมอ
