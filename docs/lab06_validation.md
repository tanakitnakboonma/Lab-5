# Lab 06 Validation — FET Bias & Q-Point Analyzer

เอกสารนี้บันทึก **หลักฐานทางวิศวกรรม electronics** ของ Web App ที่พัฒนาต่อยอดจาก
Repository Lab 05 (`jfet-analyzer`) ตามใบงาน Lab 06 (ENG29 2121)

- Repository: <https://github.com/tanakitnakboonma/Lab-5>
- ผู้จัดทำ: Tanakit Nakboonma (6806477) — งานเดี่ยว
- วันที่ตรวจ: 22 ธันวาคม 2569
- สภาพแวดล้อม: Windows, Python 3.12.7, Flask 3.1.3, matplotlib 3.11.1
- วิธีรันระบบ: `python -m src.webapp` แล้วเปิด <http://127.0.0.1:5000>
- วิธีตรวจอัตโนมัติ: `python -m src.verify_lab06` และ `python -m src.verify_web`
- ภาพหน้าจอทั้งหมดในเอกสารนี้ capture จาก Web UI จริงที่รันบน Flask
  (ไม่ใช่ภาพ mockup) และอยู่ในโฟลเดอร์ [`screenshots/`](screenshots/)

> หลักการของเอกสาร: ทุกค่า Expected คำนวณมือจากสมการในใบงานก่อน แล้วจึงเทียบกับ
> ค่าที่โปรแกรมและ Web UI รายงานจริง (ER-06)

---

## 1. Coverage — EE01–EE09 ครบทั้ง 3 ตระกูล FET และ 4 วิธีไบอัส

ตารางนี้คือผลรันจริงจาก `python -m src.verify_lab06` และจาก Web UI
(`GET /?case=EE0x` → `/api/solve`) ทุกกรณีเป็น `SATURATION` และ `valid = True`

| Case | Device | Bias | ค่าอ้างอิง (V, kΩ, mA, mA/V²) | I<sub>DQ</sub> (mA) | V<sub>GSQ</sub> (V) | V<sub>DSQ</sub> (V) | V<sub>G</sub> / V<sub>S</sub> / V<sub>D</sub> (V) | V<sub>DS</sub> ≥ V<sub>GS</sub> − V<sub>P/T</sub> (V) | สถานะ | ภาพจริง |
|---|---|---|---|---|---|---|---|---|---|---|
| EE01 | JFET | Fixed | VDD=15, RD=2, IDSS=8, VP=−4, VG=−2 | 2.000 | −2.000 | 11.000 | −2.000 / 0.000 / 11.000 | 2.000 | SATURATION | [ee01_result.jpg](screenshots/ee01_result.jpg) |
| EE02 | JFET | Self | VDD=15, RD=2, RS=1, IDSS=8, VP=−4 | 2.000 | −2.000 | 9.000 | 0.000 / 2.000 / 11.000 | 2.000 | SATURATION | [ee02_fullpage.jpg](screenshots/ee02_fullpage.jpg) |
| EE03 | JFET | Divider | VDD=15, RD=1, RS=1, R1=400, R2=100, IDSS=8, VP=−4 | 4.127 | −1.127 | 6.746 | 3.000 / 4.127 / 10.873 | 2.873 | SATURATION | [ee03_charts.jpg](screenshots/ee03_charts.jpg) |
| EE04 | d-MOSFET | Fixed | VDD=15, RD=0.5, IDSS=8, VP=−4, VG=+1 | 12.500 | 1.000 | 8.750 | 1.000 / 0.000 / 8.750 | 5.000 | SATURATION | [ee04_charts.jpg](screenshots/ee04_charts.jpg) |
| EE05 | d-MOSFET | Self | VDD=15, RD=2, RS=1, IDSS=8, VP=−4 | 2.000 | −2.000 | 9.000 | 0.000 / 2.000 / 11.000 | 2.000 | SATURATION | [ee05_result.jpg](screenshots/ee05_result.jpg) |
| EE06 | d-MOSFET | Divider | VDD=15, RD=0.5, RS=0.2, R1=400, R2=100, IDSS=8, VP=−4 | 11.266 | 0.747 | 7.114 | 3.000 / 2.253 / 9.367 | 4.747 | SATURATION | [ee06_result.jpg](screenshots/ee06_result.jpg) |
| EE07 | e-MOSFET | Fixed | VDD=15, RD=2, VT=2, K=1, VG=+4 | 4.000 | 4.000 | 7.000 | 4.000 / 0.000 / 7.000 | 2.000 | SATURATION | [ee07_charts.jpg](screenshots/ee07_charts.jpg) |
| EE08 | e-MOSFET | Divider | VDD=15, RD=2, RS=0.5, R1=200, R2=100, VT=2, K=0.5 | 2.000 | 4.000 | 10.000 | 5.000 / 1.000 / 11.000 | 2.000 | SATURATION | [ee08_result.jpg](screenshots/ee08_result.jpg) |
| EE09 | e-MOSFET | Feedback | VDD=12, RD=2, VT=2, K=1 (Gate ต่อ Drain ผ่าน RG) | 4.000 | 4.000 | 4.000 | 4.000 / 0.000 / 4.000 | 2.000 | SATURATION | [ee09_charts.jpg](screenshots/ee09_charts.jpg) |

**หมายเหตุการเลือกค่า EE01 และ EE05** (กรณีที่ใบงานให้เลือกเอง)

- **EE01 (JFET Fixed Bias):** เลือก `VGS = VG = −2 V` ซึ่งเป็นค่าเดียวกับ Q-point ของ
  EE02 (Self-Bias) ที่ยอมรับได้ในขอบเขต `VP ≤ VGS ≤ 0` เพราะ `IDSS`, `VP` ชุดเดียวกัน
  (`8 mA`, `−4 V`) จึงได้ `ID = 2 mA` เท่ากัน แต่ EE01 ไม่มี RS ดังนั้น `VS = 0 V`,
  `VD = VDD − ID·RD = 15 − 2(2) = 11 V` และ `VDS = 11 V` มากกว่าขีดจำกัด 2 V
  จึงเป็น Saturation ที่สมบูรณ์
- **EE05 (d-MOSFET Self-Bias):** ใช้ค่าเดียวกับ EE02 (`VDD=15, RD=2, RS=1, IDSS=8, VP=−4`)
  ตามที่ใบงานแนะนำ เพราะ d-MOSFET ใช้สมการ Shockley เดียวกับ JFET ในช่วง depletion
  (`VP ≤ VGS ≤ 0`) ดังนั้น `VGSQ = −2 V`, `IDQ = 2 mA`, `VDSQ = 9 V` โดยมีเงื่อนไข
  ตรวจ region เดียวกัน

### 1.1 แผนที่ Device × Bias ที่ระบบรองรับ

| Device | Fixed | Self | Voltage Divider | Drain-to-Gate Feedback |
|---|---|---|---|---|
| JFET | EE01 ✅ | EE02 ✅ | EE03 ✅ | ไม่รองรับ (ไม่ใช่กรณีใน EE01–EE09) |
| d-MOSFET | EE04 ✅ | EE05 ✅ | EE06 ✅ | ไม่รองรับ |
| e-MOSFET | EE07 ✅ | ไม่รองรับ (Gate ที่ 0 V เปิดอุปกรณ์ไม่ได้) | EE08 ✅ | EE09 ✅ |

Web UI บังคับขอบเขตนี้สองชั้น: `static/app.js` ปิดตัวเลือก bias ที่ไม่รองรับเมื่อเปลี่ยน
FET type และ `src/fet_model.py` (`SUPPORTED`) ตรวจซ้ำฝั่งเซิร์ฟเวอร์ ถ้าส่งค่าที่ไม่รองรับ
ผ่าน URL ระบบจะตอบ error โดยไม่คำนวณ Q-point

---

## 2. Equation Consistency — ตรวจสมการด้วยมือเทียบกับโปรแกรม

สมการที่ใช้ (หน่วย V, mA, kΩ, K ใน mA/V² ทำให้ `mA × kΩ = V` โดยไม่ต้องแปลงหน่วย)

```
JFET / d-MOSFET :  ID = IDSS (1 − VGS/VP)^2 ,  VP < 0 , ใช้เมื่อ VP ≤ VGS (และ JFET ต้อง VGS ≤ 0)
e-MOSFET        :  ID = K (VGS − VT)^2     ,  VT > 0 , ใช้เมื่อ VGS > VT ; VGS ≤ VT → Cutoff

Fixed Bias      :  VGS = VG                       (Source ต่อกราวด์)
Self-Bias       :  VG = 0 ,  VGS = −ID·RS
Voltage Divider :  VG = VDD·R2/(R1+R2) ,  VGS = VG − ID·RS
Drain Feedback  :  IG ≈ 0 → VG = VD = VDD − ID·RD (Source ต่อกราวด์)

Node / Region   :  VS = ID·RS ,  VD = VDD − ID·RD ,  VDS = VD − VS = VDD − ID(RD+RS)
                   JFET/d-MOSFET : VDS ≥ VGS − VP
                   e-MOSFET      : VDS ≥ VGS − VT
```

ระบบแก้สมการ intersection ด้วย **Bisection** บนช่วงรากทางฟิสิกส์ (ไม่ใช้สูตร quadratic
โดยตรง) ดังนั้นรากที่อยู่นอกช่วง `0 ≤ ID ≤ IDSS` หรือ `VGS` นอกขอบเขตอุปกรณ์จะไม่ถูกเลือก
และทุกครั้งจะตรวจ region หลังแก้สมการก่อนรายงานผล

### 2.1 ตัวอย่างที่ 1 — JFET Self-Bias (EE02)

Input: `VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V`

สมการไบอัส: `VGS = −ID·RS = −ID(1) = −ID`

```
ID = 8 (1 − VGS/(−4))^2
   = 8 (1 + VGS/4)^2
แทน VGS = −ID :  ID = 8 (1 − ID/4)^2 = 8 − 4·ID + 0.5·ID²
   → 0.5·ID² − 5·ID + 8 = 0  →  ID² − 10·ID + 16 = 0
   → (ID − 2)(ID − 8) = 0  →  ID = 2 mA หรือ 8 mA
```

| ราก | `VGS = −ID·RS` | อยู่ในช่วง `−4 ≤ VGS ≤ 0`? | สรุป |
|---|---|---|---|
| 8 mA | −8 V | ไม่ (`VGS < VP`) | ทิ้ง — อุปกรณ์ Cutoff สมการ Shockley ไม่ใช้ |
| 2 mA | −2 V | ใช่ | **Physical root** |

```
ID  = 8 (1 − (−2)/(−4))^2 = 8 (0.5)^2 = 2.000 mA
VGS = −(2.000)(1.000) = −2.000 V
VS  = ID·RS = 2.000 V
VD  = VDD − ID·RD = 15.000 − (2.000)(2.000) = 11.000 V
VDS = VD − VS = 11.000 − 2.000 = 9.000 V
VGS − VP = −2.000 − (−4.000) = 2.000 V  →  VDS = 9.000 ≥ 2.000 V → SATURATION
```

**โปรแกรมรายงาน:** `IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V, VG = 0.000 V,
VS = 2.000 V, VD = 11.000 V, SATURATION` → **ตรงกับมือ (PASS)**

### 2.2 ตัวอย่างที่ 2 — JFET Voltage-Divider Bias (EE03)

Input: `VDD = 15 V, RD = 1 kΩ, RS = 1 kΩ, R1 = 400 kΩ, R2 = 100 kΩ, IDSS = 8 mA, VP = −4 V`

```
VG = VDD·R2/(R1+R2) = 15 × 100/(400+100) = 3.000 V
VGS = VG − ID·RS = 3 − ID
ID = 8 (1 − (3 − ID)/(−4))^2 = 8 ((7 − ID)/4)^2 = 0.5(7 − ID)^2
   → 0.5·ID² − 8·ID + 24.5 = 0  →  ID² − 16·ID + 49 = 0
   → ID = (16 ± √(256 − 196))/2 = 8 ± √15 = 8 ± 3.873
   → ID = 11.873 mA หรือ 4.127 mA
```

| ราก | `VGS = 3 − ID` | อยู่ในช่วง `−4 ≤ VGS ≤ 0`? | สรุป |
|---|---|---|---|
| 11.873 mA | −8.873 V | ไม่ (`VGS < VP`) | ทิ้ง |
| 4.127 mA | −1.127 V | ใช่ | **Physical root** |

```
ID  = 8 (1 − (−1.127)/(−4))^2 = 8 (0.71825)^2 = 4.127 mA
VGS = 3.000 − (4.127)(1.000) = −1.127 V   (สังเกตว่า VGS ≠ VG = 3 V เพราะมี RS)
VS  = ID·RS = 4.127 V
VD  = VDD − ID·RD = 15.000 − (4.127)(1.000) = 10.873 V
VDS = VD − VS = 6.746 V
VGS − VP = −1.127 − (−4.000) = 2.873 V  →  6.746 ≥ 2.873 V → SATURATION
```

**โปรแกรมรายงาน:** `IDQ = 4.127 mA, VGSQ = −1.127 V, VDSQ = 6.746 V, VG = 3.000 V,
VS = 4.127 V, VD = 10.873 V, SATURATION` → **ตรงกับมือ (PASS)**

### 2.3 ตัวอย่างที่ 3 — d-MOSFET Fixed Bias (EE04) และ Divider Bias (EE06)

**EE04:** Input: `VDD = 15 V, RD = 0.5 kΩ, IDSS = 8 mA, VP = −4 V, VG = +1 V`

```
VGS = VG = +1.000 V   (Source ต่อกราวด์; d-MOSFET ทำงานใน enhancement mode ได้)
ID  = 8 (1 − (1)/(−4))^2 = 8 (1.25)^2 = 12.500 mA
VD  = 15 − (12.500)(0.500) = 8.750 V , VS = 0 V , VDS = 8.750 V
VGS − VP = 1 − (−4) = 5.000 V  →  8.750 ≥ 5.000 V → SATURATION
```

**โปรแกรมรายงาน:** `12.500 mA / 1.000 V / 8.750 V, SATURATION` **PASS**
(UI ยังแสดง Note ว่าเป็น d-MOSFET ที่ `VGS > 0` ซึ่งเป็น enhancement mode ภายในขอบเขต Shockley)

**EE06:** Input: `VDD = 15 V, RD = 0.5 kΩ, RS = 0.2 kΩ, R1 = 400 kΩ, R2 = 100 kΩ, IDSS = 8 mA, VP = −4 V`

```
VG = 15 × 100/(400+100) = 3.000 V
VGS = 3 − 0.2·ID
ID = 8 (1 − (3 − 0.2·ID)/(−4))^2 = 0.5 (7 − 0.2·ID)^2
   → 0.02·ID² − 2.4·ID + 24.5 = 0  →  ID² − 120·ID + 1225 = 0
   → ID = (120 ± √(14400 − 4900))/2 = (120 ± 97.468)/2
   → ID = 108.734 mA หรือ 11.266 mA
```

| ราก | `VGS = 3 − 0.2·ID` | อยู่ในช่วงที่แบบจำลองใช้ได้? | สรุป |
|---|---|---|---|
| 108.734 mA | −18.747 V | ไม่ (`VGS < VP`) | ทิ้ง |
| 11.266 mA | +0.747 V | ใช่ | **Physical root** |

```
ID  = 8 (1 − 0.7468/(−4))^2 = 11.266 mA
VGS = 3.000 − (11.266)(0.200) = 0.747 V
VS  = (11.266)(0.200) = 2.253 V
VD  = 15.000 − (11.266)(0.500) = 9.367 V
VDS = 9.367 − 2.253 = 7.114 V
VGS − VP = 0.747 + 4.000 = 4.747 V  →  7.114 ≥ 4.747 V → SATURATION
```

**โปรแกรมรายงาน:** `IDQ = 11.266 mA, VGSQ = 0.747 V, VDSQ = 7.114 V, VG = 3.000 V,
VS = 2.253 V, VD = 9.367 V, SATURATION` → **ตรงกับมือ (PASS)**

### 2.4 ตัวอย่างที่ 4 — e-MOSFET Fixed (EE07), Divider (EE08) และ Drain Feedback (EE09)

**EE07:** Input: `VDD = 15 V, RD = 2 kΩ, VT = 2 V, K = 1 mA/V², VG = +4 V`

```
VGS = VG = 4.000 V (> VT = 2 V จึงนำกระแส)
ID  = K(VGS − VT)^2 = 1.000 (4.000 − 2.000)^2 = 4.000 mA
VD  = 15 − (4.000)(2.000) = 7.000 V , VS = 0 V , VDS = 7.000 V
VGS − VT = 2.000 V  →  7.000 ≥ 2.000 V → SATURATION
```

**โปรแกรมรายงาน:** `4.000 mA / 4.000 V / 7.000 V, SATURATION` **PASS**

**EE08:** Input: `VDD = 15 V, RD = 2 kΩ, RS = 0.5 kΩ, R1 = 200 kΩ, R2 = 100 kΩ, VT = 2 V, K = 0.5 mA/V²`

```
VG  = 15 × 100/(200+100) = 5.000 V
VGS = VG − ID·RS = 5 − 0.5·ID
ID  = 0.5 (5 − 0.5·ID − 2)^2 = 0.5 (3 − 0.5·ID)^2
    → 0.125·ID² − 2.5·ID + 4.5 = 0  →  ID² − 20·ID + 36 = 0
    → (ID − 2)(ID − 18) = 0  →  ID = 2 mA หรือ 18 mA
```

| ราก | `VGS = 5 − 0.5·ID` | เงื่อนไข `VGS > VT = 2 V`? | สรุป |
|---|---|---|---|
| 18 mA | −4.000 V | ไม่ (อุปกรณ์ Cutoff) | ทิ้ง |
| 2 mA | +4.000 V | ใช่ | **Physical root** |

```
ID  = 0.500 (4.000 − 2.000)^2 = 2.000 mA
VGS = 5.000 − (2.000)(0.500) = 4.000 V
VS  = (2.000)(0.500) = 1.000 V
VD  = 15.000 − (2.000)(2.000) = 11.000 V
VDS = 11.000 − 1.000 = 10.000 V
VGS − VT = 4.000 − 2.000 = 2.000 V  →  10.000 ≥ 2.000 V → SATURATION
```

**โปรแกรมรายงาน:** `IDQ = 2.000 mA, VGSQ = 4.000 V, VDSQ = 10.000 V, VG = 5.000 V,
VS = 1.000 V, VD = 11.000 V, SATURATION` → **ตรงกับมือ (PASS)**

**EE09:** Input: `VDD = 12 V, RD = 2 kΩ, VT = 2 V, K = 1 mA/V²` (Gate ต่อ Drain ผ่าน RG, IG ≈ 0)

```
VG  = VD = VDD − ID·RD = 12 − 2·ID
VGS = VG − VS = VD − 0 = 12 − 2·ID
ID  = 1 (VGS − 2)^2 = (12 − 2·ID − 2)^2 = (10 − 2·ID)^2
    → 4·ID² − 41·ID + 100 = 0
    → ID = (41 ± √(1681 − 1600))/8 = (41 ± 9)/8
    → ID = 50/8 = 6.25 mA หรือ 32/8 = 4.00 mA
```

| ราก | `VGS = VD = 12 − 2·ID` | เงื่อนไข `VGS > VT = 2 V`? | สรุป |
|---|---|---|---|
| 6.25 mA | −0.5 V | ไม่ (อุปกรณ์ Cutoff) | ทิ้ง |
| 4.00 mA | +4.0 V | ใช่ | **Physical root** |

```
ID  = 1.000 (4.000 − 2.000)^2 = 4.000 mA
VGS = VD = 12.000 − (4.000)(2.000) = 4.000 V
VS  = 0.000 V
VDS = 4.000 − 0.000 = 4.000 V
VGS − VT = 2.000 V  →  4.000 ≥ 2.000 V → SATURATION
```

**โปรแกรมรายงาน:** `IDQ = 4.000 mA, VGSQ = 4.000 V, VDSQ = 4.000 V, VG = 4.000 V,
VS = 0.000 V, VD = 4.000 V, SATURATION` → **ตรงกับมือ (PASS)**

### 2.5 สรุปความสอดคล้องของสมการทั้ง 9 กรณี

- `src/verify_lab06.py` ตรวจซ้ำ **ทุกกรณี** ว่า `ID` จากสมการอุปกรณ์, `VGS` จากสมการไบอัส,
  `VD`, `VS`, `VDS` ตรงกับค่าที่ solver รายงานภายใน `5×10⁻⁴` และ region เป็น `SATURATION`
- สมการอุปกรณ์ที่แสดงใน UI เปลี่ยนตามชนิด FET จริง: JFET/d-MOSFET ใช้ Shockley,
  e-MOSFET ใช้ `K(VGS − VT)²` และกรณี Cutoff จะไม่นำสมการกำลังสองมาแทนค่าเป็นกระแส
- หน่วยกำกับทุกขั้นตอน (V, mA, kΩ) และแสดง Node Voltages `VG`, `VS`, `VD` ครบ (ER-03)
- ใต้หัวข้อสมการใน UI แสดงข้อตกลงอ้างอิงกราวด์ 0 V (`VGS = VG − VS`, `VDS = VD − VS`),
  ทิศทางกระแส `ID` (Drain → Source), หน่วย และหลักการเลือกรากทางฟิสิกส์
  (`VP ≤ VGS ≤ 0` สำหรับ JFET, `VGS > VP` สำหรับ d-MOSFET, `VGS > VT` สำหรับ e-MOSFET)
  กำกับไว้ก่อนขั้นตอนตัวเลข เพื่อให้ตีความเครื่องหมายและหน่วยของทุกสมการได้ตรงกัน

ภาพหลักฐานสมการและขั้นตอนแทนค่าจาก UI: [ee03_equations.jpg](screenshots/ee03_equations.jpg)

---

## 3. Graphical Q-point — จุดตัด Transfer × Bias Line และ DC Drain Load Line

กราฟทั้งสองสร้างจาก **ชุด Input และผล Q-point เดียวกัน** กับการ์ดตัวเลข (ER-03, ER-04)
โดย `src/charts.py` สร้าง SVG โดยตรง (ไม่ใช้ JavaScript chart library)

### 3.1 Transfer Characteristic × Bias Line

- แกน X = `VGS (V)`, แกน Y = `ID (mA)`
- เส้นสีเขียว = Device Transfer ตามชนิดอุปกรณ์
- เส้นสีน้ำตาล = Bias Line ของวงจรที่เลือก (Fixed = เส้นตั้ง, Self/Divider/Feedback = เส้นเอียง)
- จุด `Q` ถูก plot ที่ `(VGSQ, IDQ)` จาก solver พร้อมเส้นประไปยังแกนทั้งสอง

| กรณี | Transfer curve | Bias line | จุดตัด Q ที่อ่านจากกราฟ | ผลคำนวณ |
|---|---|---|---|---|
| EE02 | `ID = 8(1 − VGS/(−4))²`, VGS ∈ [−4, 0] | `VGS = −ID·1` → `ID = −VGS` | (−2.00 V, 2.00 mA) | `VGSQ = −2.000 V, IDQ = 2.000 mA` |
| EE03 | `ID = 8(1 − VGS/(−4))²` | `VGS = 3 − ID·1` → `ID = 3 − VGS` | (−1.13 V, 4.13 mA) | `VGSQ = −1.127 V, IDQ = 4.127 mA` |
| EE09 | `ID = 1(VGS − 2)²`, VGS > 2 V | `VGS = 12 − 2·ID` → `ID = (12 − VGS)/2` | (4.00 V, 4.00 mA) | `VGSQ = 4.000 V, IDQ = 4.000 mA` |
| EE07 | `ID = 1(VGS − 2)²` | `VGS = VG = 4 V` (เส้นตั้ง) | (4.00 V, 4.00 mA) | `VGSQ = 4.000 V, IDQ = 4.000 mA` |

บริเวณที่แบบจำลองไม่ใช้จะถูกแรงา: `VGS ≤ VP` (JFET/d-MOSFET) หรือ `VGS ≤ VT` (e-MOSFET)
เป็นโซน CUTOFF และสำหรับ JFET บริเวณ `VGS > 0` จะแสดงแถบสีอ่อนพร้อมข้อความ
`VGS > 0 not allowed` เพราะ Gate ถูก forward-bias ไม่ได้

**สถานะของจุด Q บนกราฟ:** จุด `Q` เป็นสีน้ำเงินพร้อม legend `Q-point` เมื่อผลผ่านการตรวจ
Operating Region (`SATURATION`) แต่ถ้าผลเป็น `CUTOFF`, `OHMIC (triode)` หรือ `INVALID`
จุดจะเปลี่ยนเป็นสีส้มพร้อม legend `Q (not validated)` เพื่อไม่ให้กราฟสื่อว่าผลนั้นเป็น
Q-point ที่ใช้งานได้ (สอดคล้องกับ Warning ในการ์ดตัวเลขด้านบน — ER-02, ER-04)

### 3.2 DC Drain Load Line

- แกน X = `VDS (V)`, แกน Y = `ID (mA)`
- เส้นสีน้ำเงิน = `VDS = VDD − ID(RD + RS)` → จุดตัดแกนที่ `(VDS = VDD, ID = 0)` และ
  `(VDS = 0, ID = VDD/(RD+RS))`
- เส้นประสีน้ำตาล = ขอบเขต Saturation `VDS = VGS − VP/VT` (โซน OHMIC อยู่ทางซ้าย)
- จุด `Q` ถูก plot ที่ `(VDSQ, IDQ)` จาก solver และต้องอยู่บนเส้นโหลดจริง

| กรณี | สมการ Load Line | จุดตัดแกน | ตรวจว่า Q อยู่บนเส้น | ผลคำนวณ |
|---|---|---|---|---|
| EE02 | `VDS = 15 − 3·ID` | (15 V, 0) และ (0 V, 5 mA) | `15 − 3(2.000) = 9.000 V = VDSQ` | `VDSQ = 9.000 V, IDQ = 2.000 mA` |
| EE03 | `VDS = 15 − 2·ID` | (15 V, 0) และ (0 V, 7.5 mA) | `15 − 2(4.127) = 6.746 V = VDSQ` | `VDSQ = 6.746 V, IDQ = 4.127 mA` |
| EE08 | `VDS = 15 − 2.5·ID` | (15 V, 0) และ (0 V, 6 mA) | `15 − 2.5(2.000) = 10.000 V = VDSQ` | `VDSQ = 10.000 V, IDQ = 2.000 mA` |
| EE09 | `VDS = 12 − 2·ID` | (12 V, 0) และ (0 V, 6 mA) | `12 − 2(4.000) = 4.000 V = VDSQ` | `VDSQ = 4.000 V, IDQ = 4.000 mA` |

จุด `Q` บนกราฟโหลดไลน์คือ `(VDSQ, IDQ)` ที่ได้จากสมการ Shockley/Square-law + Bias Line
หลังจากนั้นจึงนำ `IDQ` ไปคำนวณ `VDSQ = VDD − IDQ(RD+RS)` แล้ว plot บนเส้นโหลด
ไม่ใช่การนำเส้น Shockley ไปตัดกับเส้น Drain Load Line โดยตรง (ตาม ER-04)

### 3.3 ภาพหลักฐานกราฟจริง

| ภาพ | สิ่งที่เห็น |
|---|---|
| [ee02_fullpage.jpg](screenshots/ee02_fullpage.jpg) | EE02 JFET Self-Bias: กราฟ Transfer × Bias ตัดที่ Q(−2 V, 2 mA), Load Line ผ่าน Q(9 V, 2 mA), สมการ และ Sensitivity |
| [ee03_charts.jpg](screenshots/ee03_charts.jpg) | EE03 JFET Divider: Bias Line `VG = 3 V` ชันลง ตัด Shockley ที่ Q(−1.13 V, 4.13 mA), Load Line ผ่าน Q(6.75 V, 4.13 mA) |
| [ee04_charts.jpg](screenshots/ee04_charts.jpg) | EE04 d-MOSFET Fixed: Bias Line เส้นตั้งที่ VGS = +1 V ตัด Shockley ที่ Q(1 V, 12.5 mA), Load Line ผ่าน Q(8.75 V, 12.5 mA) |
| [ee07_charts.jpg](screenshots/ee07_charts.jpg) | EE07 e-MOSFET Fixed: เส้นตั้ง VGS = 4 V ตัด Square-law ที่ Q(4 V, 4 mA), Load Line ผ่าน Q(7 V, 4 mA) |
| [ee08_charts.jpg](screenshots/ee08_charts.jpg) | EE08 e-MOSFET Divider: Bias Line `VG = 5 V` ตัด Square-law ที่ Q(4 V, 2 mA), Load Line ผ่าน Q(10 V, 2 mA) |
| [ee09_charts.jpg](screenshots/ee09_charts.jpg) | EE09 e-MOSFET Feedback: Bias Line `VGS = VD = 12 − 2·ID` ตัด Square-law ที่ Q(4 V, 4 mA), Load Line ผ่าน Q(4 V, 4 mA) |
| [ee07_cutoff_charts.jpg](screenshots/ee07_cutoff_charts.jpg) | Model limit (Cutoff): EE07 VG = 1 V → จุด Q เป็นสีส้ม `Q (not validated)` ทั้งบน Transfer × Bias และ Load Line |
| [ee02_ohmic_charts.jpg](screenshots/ee02_ohmic_charts.jpg) | Model limit (Ohmic): EE02 VDD = 6 V → จุด Q เป็นสีส้ม `Q (not validated)` และเห็นโซน OHMIC ชัดเจนบน Load Line |

ในกราฟ Transfer ของ EE03 จะเห็นแถบสีเทา `CUTOFF: VGS ≤ VP` ทางซ้าย (VGS ≤ −4 V)
และแถบสีชมพู `VGS > 0 not allowed` ทางขวา (VGS > 0) ทำให้เห็นชัดว่าทำไมราก
`ID = 11.873 mA` (ซึ่งให้ VGS = −8.87 V) จึงถูกทิ้ง

---

## 4. Sensitivity — เปลี่ยนพารามิเตอร์แล้ว Q และกราฟเปลี่ยนตามหลักการ

Web UI มีส่วน **Parameter study** ให้เลือกพารามิเตอร์ที่จะ sweep ได้จากชุดที่เกี่ยวข้องกับ
วงจรปัจจุบัน (VDD, RD, VG, RS, R1, R2, RG, IDSS, VP สำหรับ JFET/d-MOSFET และ VT, K
สำหรับ e-MOSFET) ทุกแถวในตารางและกราฟเกิดจากการ **แก้สมการ Q-point ใหม่จริง** ด้วย
`sweep()` ไม่ได้ interpolate หรือใช้ค่าเดิม (ER-01) การเปลี่ยนช่อง Input ใด ๆ จะเรียก
`/api/solve` แล้วอัปเดต Q-point, กราฟ, สมการ และ Sensitivity พร้อมกัน

ค่าที่ใช้ sweep: ความต้านทาน/แรงดันSupply = 0.5×, 0.75×, 1×, 1.25×, 1.5×, 1.75×, 2× ของค่าปัจจุบัน;
`VG` = ±0.5 V และ ±1 V; `VT` = ±0.3 V และ ±0.6 V; `VP` = ±12.5% และ ±25%

### 4.1 เปลี่ยน `RS` — JFET Voltage Divider (EE03)

| RS (kΩ) | IDQ (mA) | VGSQ (V) | VDSQ (V) | สถานะ |
|---|---|---|---|---|
| 0.500 | 6.686 | −0.343 | 4.971 | SATURATION |
| 0.750 | 5.082 | −0.812 | 6.106 | SATURATION |
| 1.000 | 4.127 | −1.127 | 6.746 | SATURATION |
| 1.250 | 3.487 | −1.359 | 7.154 | SATURATION |
| 1.500 | 3.026 | −1.540 | 7.434 | SATURATION |
| 1.750 | 2.678 | −1.686 | 7.637 | SATURATION |
| 2.000 | 2.404 | −1.807 | 7.789 | SATURATION |

**ตีความ:** Bias Line คือ `VGS = VG − ID·RS = 3 − ID·RS` เมื่อ `RS` เพิ่ม ความชัน
`−1/RS` ในแกน VGS–ID ชันขึ้น (เส้นหมุนลง) จุดตัดเลื่อนไปทางซ้ายล่างบนเส้น Shockley
ทำให้ `IDQ` ลดลงจาก 6.686 → 2.404 mA และ `VGSQ` ลดลง (ลบมากขึ้น) จาก −0.343 → −1.807 V
ส่วน `VDSQ` เพิ่มขึ้นเพราะกระแสลดลง → แรงดันตกคร่อม `RD` น้อยลง (`VD` สูงขึ้น) ขณะที่
`VS = ID·RS` ยังเพิ่มขึ้นเล็กน้อย (0.343 → 1.807 V) — ตรงกับหลัก DC negative feedback
ของ Source resistor ที่ช่วย stabilize Q-point แต่ถ้า `RS` มากเกินไป Q จะเข้าใกล้ Cutoff

กราฟและตารางจริง: [ee03_sensitivity.jpg](screenshots/ee03_sensitivity.jpg)

### 4.2 เปลี่ยน `RS` — JFET Self-Bias (EE02) และ e-MOSFET Divider (EE08)

| EE02: RS (kΩ) | IDQ (mA) | | EE08: RS (kΩ) | IDQ (mA) | VGSQ (V) |
|---|---|---|---|---|---|
| 0.500 | 3.056 | | 0.250 | 2.702 | 4.325 |
| 1.000 | 2.000 | | 0.500 | 2.000 | 4.000 |
| 2.000 | 1.219 | | 1.000 | 1.354 | 3.646 |

- **EE02:** `VGS = −ID·RS` เป็นเส้นตรงผ่านจุดกำเนิด ความชัน `−1/RS` ชันขึ้นตาม `RS`
  → `IDQ` ลดลง (3.056 → 2.000 → 1.219 mA) และ `VGSQ` ลบมากขึ้น
- **EE08:** `VGS = 5 − 0.5·ID` ของ e-MOSFET มี `RS` เพิ่มขึ้น → `VS = ID·RS` มากขึ้น
  ทำให้ `VGSQ` ลดลง (4.325 → 3.646 V) และ `IDQ = K(VGS − 2)²` ลดลง (2.702 → 1.354 mA)
  โดยยังอยู่เหนือ `VT = 2 V` จึงยังเป็น Saturation

### 4.3 เปลี่ยน `VT` — e-MOSFET Voltage Divider (EE08)

| VT (V) | IDQ (mA) | VGSQ (V) | VDSQ (V) |
|---|---|---|---|
| 1.400 | 2.621 | 3.690 | 8.448 |
| 1.700 | 2.305 | 3.847 | 9.236 |
| 2.000 | 2.000 | 4.000 | 10.000 |
| 2.300 | 1.706 | 4.147 | 10.735 |
| 2.600 | 1.424 | 4.288 | 11.439 |

**ตีความ:** `VT` สูงขึ้นทำให้ overdrive `(VGS − VT)` ลดลงที่ `VGS` ใด ๆ กราฟ Square-law
เลื่อนไปทางขวา/แคบลง (เริ่มนำกระแสที่ VGS สูงขึ้น) จุดตัดกับ Bias Line จึงเลื่อนไปทางซ้าย
→ `IDQ` ลดลงจาก 2.621 → 1.424 mA, `VGSQ` เพิ่มขึ้นเล็กน้อย (เพราะกระแสลดลง → `VS = ID·RS`
ลดลง → `VGS = VG − VS` สูงขึ้น) และ `VDSQ` เพิ่มขึ้น — แสดงว่า e-MOSFET ไวต่อ `VT`
มาก (threshold เป็นพารามิเตอร์สำคัญของอุปกรณ์ enhancement)

### 4.4 เปลี่ยน `VG` — e-MOSFET Fixed (EE07) และเปลี่ยน `RS` ของ d-MOSFET Divider (EE06)

| EE07: VG (V) | IDQ (mA) | VGSQ (V) | VDSQ (V) | สถานะ |
|---|---|---|---|---|
| 3.000 | 1.000 | 3.000 | 13.000 | SATURATION |
| 3.500 | 2.250 | 3.500 | 10.500 | SATURATION |
| 4.000 | 4.000 | 4.000 | 7.000 | SATURATION |
| 4.500 | 6.250 | 4.500 | 2.500 | SATURATION |
| 5.000 | 9.000 | 5.000 | −3.000 | **INVALID** (VDS < 0) |

**ตีความ:** Fixed Bias มี `VGS = VG` เส้น Bias เป็นเส้นตั้งที่ `VG` เมื่อเพิ่ม `VG`
จุดตัดเลื่อนขึ้นตาม Square-law (`ID = (VG − 2)²`) แบบไม่เป็นเชิงเส้น — `VG` เพิ่ม 0.5 V
แต่ `IDQ` เพิ่มขึ้นมากขึ้นเรื่อย ๆ (1.00 → 2.25 → 4.00 → 6.25 mA) ที่ `VG = 5 V`
สมการให้ `ID = 9 mA` แต่ `VD = 15 − 9(2) = −3 V` เป็นไปไม่ได้ในวงจรจริง ระบบจึงติดป้าย
`INVALID` ไม่ถือเป็น Q-point ที่ใช้ได้ (ดูข้อ 5)

**EE06 (d-MOSFET Divider) เมื่อเปลี่ยน `RS`:**

| RS (kΩ) | IDQ (mA) | VGSQ (V) | VDSQ (V) | สถานะ |
|---|---|---|---|---|
| 0.100 | 15.081 | +1.492 | 5.952 | SATURATION |
| 0.150 | 12.859 | +1.071 | 6.642 | SATURATION |
| 0.200 | 11.266 | +0.747 | 7.114 | SATURATION |
| 0.300 | 9.107 | +0.268 | 7.714 | SATURATION |
| 0.400 | 7.693 | −0.077 | 8.076 | SATURATION |

จุดน่าสนใจ: ที่ `RS ≈ 0.38 kΩ` ค่า `VGSQ` เปลี่ยนจากบวก (enhancement mode) เป็นลบ
(depletion mode) ภายในตระกูล d-MOSFET เดียวกันได้อย่างต่อเนื่อง เพราะ Shockley model
ครอบคลุมทั้งสองฝั่งของ `VGS = 0` (ตราบที่ `VGS > VP`) — แสดงความต่างจาก JFET ที่ `VGS > 0`
จะถูกปฏิเสธ

### 4.5 เปลี่ยน `RG` — ไม่เปลี่ยน Q-point ในอุดมคติ

`sweep = RG` บน EE02 (500 → 2000 kΩ) ให้ `IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V`
ทุกแถว กราฟเป็นเส้นตรงราบ และ UI แสดงข้อความอธิบายว่า
"RG ไม่เปลี่ยน Q-point ในแบบจำลอง DC อุดมคติ เพราะ IG ≈ 0"
(จริง ๆ แล้ว `RG` มีผลต่อ input impedance/การโหลด AC และการลด ripple ของ gate ในวงจรจริง
แต่ไม่อยู่ในสมการ DC อุดมคติ)

### 4.6 การแสดงผลบนกราฟ Sensitivity และการรีเซ็ตพารามิเตอร์ Sweep

- กราฟ Sensitivity ใช้ marker แยกสถานะของแต่ละแถว: **จุดทึบสีน้ำเงิน = Valid Q**,
  **วงกลมกลวงสีส้ม = Cutoff (ID = 0)**, **สี่เหลี่ยมข้าวหลามตัดสีส้ม = Not validated**
  (Ohmic/Invalid) เส้นกราฟลากเฉพาะช่วงที่เป็น Valid Q เท่านั้น
- ตัวอย่าง EE07 (`VG` sweep): `VG = 3.0 → 4.5 V` เป็น Valid Q (1.000 → 6.250 mA)
  ส่วน `VG = 5.0 V` (VDS = −3 V) แสดงเป็นสี่เหลี่ยมสีส้ม `Not validated`
  — ภาพ [ee07_sensitivity.jpg](screenshots/ee07_sensitivity.jpg)
- ตัวอย่าง EE07 ที่ `VG = 1 V` (Cutoff): ทุกแถวของ `VG` sweep เป็น `CUTOFF` และกราฟแสดง
  วงกลมกลวงสีส้ม `Cutoff (ID=0)` ทั้งหมด — ภาพ
  [ee07_cutoff_sensitivity.jpg](screenshots/ee07_cutoff_sensitivity.jpg)
- ตัวอย่าง EE02 ที่ `VDD = 6 V` (Ohmic): ทุกแถวของ `RS` sweep เป็น `OHMIC` และกราฟแสดง
  สี่เหลี่ยมสีส้ม `Not validated` — ภาพ
  [ee02_ohmic_sensitivity.jpg](screenshots/ee02_ohmic_sensitivity.jpg)
- เมื่อเปลี่ยนกรณีศึกษา Device หรือ Bias ผ่าน UI ระบบจะล้างค่า `sweep` เดิมและใช้ค่าเริ่มต้น
  ของวงจรใหม่โดยอัตโนมัติ (เช่น EE08 ขณะ sweep `VT` → คลิก EE07 จะกลับเป็น sweep `VG`)
  ป้องกันการส่งพารามิเตอร์ sweep ของอุปกรณ์อีกตระกูลหนึ่งค้างไปยังอีกวงจร
  และการเปลี่ยนเฉพาะ `sweep` จะไม่ทำให้ปุ่มกรณีศึกษาที่เลือกอยู่หลุด active

---

## 5. Model Limits — Cutoff, Operating Region และ Input ที่ไม่รองรับ

ระบบไม่รายงาน Q-point ที่ใช้ได้เมื่อสมการไม่อยู่ในขอบเขต (ER-02) พร้อมอธิบายเหตุผลในหน้า UI

### 5.1 Cutoff — EE07 ปรับ `VG = 1 V` (ต่ำกว่า `VT = 2 V`)

ภาพ: [ee07_cutoff.jpg](screenshots/ee07_cutoff.jpg) (การ์ด Q + Warning) ·
[ee07_cutoff_charts.jpg](screenshots/ee07_cutoff_charts.jpg) (กราฟ Transfer/Load Line ที่จุด Q เป็น `Q (not validated)`) ·
[ee07_cutoff_sensitivity.jpg](screenshots/ee07_cutoff_sensitivity.jpg) (Sensitivity แสดง `Cutoff (ID=0)`)

```
VGS = 1.000 V ≤ VT = 2.000 V  →  CUTOFF
IDQ = 0.000 mA , VDSQ = 15.000 V (ไม่มีกระแส → ไม่มีแรงดันตกคร่อม RD)
สถานะ: CUTOFF (ไม่ใช่ Q-point ที่นำกระแส)
Warning: "Device is cut off: VGS = 1.000 V is at or below VT = 2.000 V,
          so ID ~ 0 mA and there is no active Q-point."
VDS(sat) แสดงเป็น n/a
```

**อธิบายทางวิศวกรรม:** e-MOSFET เป็นอุปกรณ์ normally-off ต้องมี `VGS > VT` จึงจะเกิด
inversion layer และนำกระแสตาม `ID = K(VGS − VT)²` เมื่อ `VG = 1 V` ต่ำกว่า `VT = 2 V`
อุปกรณ์จึงไม่นำกระแส (`ID ≈ 0`) ระบบไม่นำสมการ Square-law มาแทนค่าเป็นกระแส
(ซึ่งจะได้ `0.5 mA` อย่างผิด ๆ ถ้าใช้สูตรตรง ๆ) แต่รายงาน Cutoff และไม่อนุญาตให้ตีความ
เป็น active Q-point — ตรงกับ ER-02

กรณีขอบ: `VG = 2 V` (= `VT` พอดี) ก็รายงาน `CUTOFF` (`VGS ≤ VT`) เช่นกัน
กรณี EE09 ปรับ `VDD = 2 V` (เท่ากับ `VT`) ก็ได้ `CUTOFF` เช่นเดียวกัน

### 5.2 Operating Region ไม่ครอบคลุม — EE02 ปรับ `VDD = 6 V` (Ohmic warning)

ภาพ: [ee02_ohmic_warning.jpg](screenshots/ee02_ohmic_warning.jpg) (การ์ด Q + Warning) ·
[ee02_ohmic_charts.jpg](screenshots/ee02_ohmic_charts.jpg) (กราฟที่จุด Q เป็น `Q (not validated)` และเห็นโซน OHMIC) ·
[ee02_ohmic_sensitivity.jpg](screenshots/ee02_ohmic_sensitivity.jpg) (Sensitivity แสดง `Not validated`)

```
IDQ = 2.000 mA , VGSQ = −2.000 V , VDSQ = 0.000 V
VGS − VP = 2.000 V  →  VDS = 0.000 V < 2.000 V
สถานะ: OHMIC (triode)
Warning: "VDS = 0.000 V < VGS - VP = 2.000 V: the device is in the ohmic (triode)
          region, so the saturation model is NOT valid for this Q-point."
```

**อธิบายทางวิศวกรรม:** สมการ Shockley และ Self-Bias ยังแก้ได้ราก `ID = 2 mA`
แต่เมื่อ `VDD` ลดจาก 15 V เหลือ 6 V จะได้
`VDS = VDD − ID(RD + RS) = 6 − 2(2 + 1) = 0 V` ซึ่งน้อยกว่า `VGS − VP = 2 V`
อุปกรณ์จึงอยู่ใน Ohmic/Triode region ไม่ใช่ Saturation สมการ Shockley ในรูปที่ใช้
ไม่ valid อีกต่อไป (กระแสจริงจะต่ำกว่า 2 mA) โปรแกรมจึงไม่ประกาศ `SATURATION`
แต่รายงาน `OHMIC (triode)` พร้อม Warning และแสดงกราฟ/สมการที่ระบุว่าผลนี้ยังไม่รับรอง
(ตัวอย่างเดียวกับ Lab 05 J5 แต่ตอนนี้แสดงใน Web UI)

### 5.3 Input Invalid / นอกขอบเขต — ถูกปฏิเสธก่อนคำนวณ

ภาพ: [input_check_er02.jpg](screenshots/input_check_er02.jpg)

| สิ่งที่ป้อน | ผลลัพธ์จากระบบ | เหตุผล |
|---|---|---|
| EE01 JFET Fixed `VG = +1 V` | Error: `JFET gate is forward-biased (VGS = 1 V). Only VP <= VGS <= 0 is covered.` | JFET N-channel ไม่ใช้ VGS > 0 ในแบบจำลองนี้ Gate จะ forward-bias |
| `VP = +1 V` (JFET/d-MOSFET) | Error: `VP must be < 0 V for an N-channel device (got 1).` | นิยาม `VP = VGS(off) < 0` สำหรับ N-channel |
| EE03 `R1 = 0` | Error: `Voltage divider needs R1 > 0 and R2 > 0 kOhm.` | หารด้วย `R1 + R2 = 0` ไม่ได้ / วงจร divider ไม่สมบูรณ์ |
| JFET + Drain Feedback (ผ่าน URL) | Error ภาษาไทย: JFET ไม่รองรับ Drain-to-Gate Feedback ในขอบเขต EE01–EE09 | นอกเหนือจากตาราง EE01–EE09 |
| `VDD = 6 V` บน EE02 | ไม่ใช่ error แต่เป็น `OHMIC (triode)` + Warning | สมการแก้ได้แต่แบบจำลอง Saturation ไม่ครอบคลุม (ข้อ 5.2) |
| EE07 `VG = 5 V` (ใน Sensitivity) | แถว `INVALID` (VDS = −3 V) | สมการให้ ID = 9 mA แต่ขัด KVL ของวงจร (`VD < 0`) |

เมื่อเกิด error ระบบจะ **ไม่แสดงผลลัพธ์เดิมซ้ำ** แต่แสดงกล่อง `MODEL LIMIT / INPUT CHECK`
พร้อมเหตุผลและคำแนะนำให้แก้ค่า (ER-02) และในตาราง Sensitivity แถวที่ไม่มี physical root
จะแสดง `NO ROOT` / `CUTOFF` / `INVALID` ตามสภาพจริง ขณะที่กราฟ Sensitivity แสดง marker
คนละแบบสำหรับ `Valid Q` / `Cutoff (ID=0)` / `Not validated` (ดูข้อ 4.6) และกราฟ
Transfer/Load Line เปลี่ยนจุด Q เป็นสีส้ม `Q (not validated)` เมื่อผลไม่ผ่านการตรวจ region
เพื่อให้ทั้งตัวเลข กราฟ ตาราง และสถานะสื่อความหมายเดียวกันเสมอ (ER-02, ER-03, ER-04)

---

## 6. วิธีรันและหลักฐานการตรวจอัตโนมัติ

```powershell
# 1) ติดตั้ง dependency
python -m pip install -r requirements.txt

# 2) รัน Web App
python -m src.webapp
# เปิด http://127.0.0.1:5000

# 3) ตรวจ EE01–EE09 + Model limits + Sensitivity direction (ไม่ต้องเปิดเบราว์เซอร์)
python -m src.verify_lab06

# 4) ตรวจ Web UI/API/HTML/SVG ผ่าน Flask test client
python -m src.verify_web

# 5) ตรวจ Lab 05 เดิม (ต้องไม่พัง)
python -m src.cli demo
```

ผลรันจริง (22 ธ.ค. 2569):

```text
python -m src.verify_lab06
...
Summary: ALL CHECKS PASS

python -m src.verify_web
PASS  GET / returns the web UI
PASS  /health reports 9 cases
PASS  GET /static/style.css
PASS  GET /static/app.js
PASS  API EE01 returns Q-point + 4 SVGs  (2.000 mA / -2.000 V / 11.000 V)
PASS  API EE02 returns Q-point + 4 SVGs  (2.000 mA / -2.000 V / 9.000 V)
PASS  API EE03 returns Q-point + 4 SVGs  (4.127 mA / -1.127 V / 6.746 V)
PASS  API EE04 returns Q-point + 4 SVGs  (12.500 mA / 1.000 V / 8.750 V)
PASS  API EE05 returns Q-point + 4 SVGs  (2.000 mA / -2.000 V / 9.000 V)
PASS  API EE06 returns Q-point + 4 SVGs  (11.266 mA / 0.747 V / 7.114 V)
PASS  API EE07 returns Q-point + 4 SVGs  (4.000 mA / 4.000 V / 7.000 V)
PASS  API EE08 returns Q-point + 4 SVGs  (2.000 mA / 4.000 V / 10.000 V)
PASS  API EE09 returns Q-point + 4 SVGs  (4.000 mA / 4.000 V / 4.000 V)
PASS  Equations panel states voltage reference + physical-root rule
PASS  EE07 VG sweep flags VG=5 V (VDS=-3 V) as Not validated
PASS  EE07 VG=1 reports CUTOFF + warning + unvalidated markers
PASS  EE02 VDD=6 reports OHMIC + warning + unvalidated markers
PASS  JFET fixed VG=+1 is rejected (ER-02)

Summary: ALL WEB CHECKS PASS

python -m src.cli demo
Summary: 6/6 cases PASS
```

`src/verify_web.py` ตรวจว่า HTML ของแต่ละ EE01–EE09 มีค่า `IDQ`, `VGSQ`, `VDSQ`
ตามที่คำนวณมือ, มี `<svg>` ครบ 4 ภาพ (Schematic, Transfer, Load Line, Sensitivity),
มี legend `Q-point` / `Valid Q` ในผลปกติ, มีข้อความอ้างอิงกราวด์และหลักการเลือกรากทางฟิสิกส์
ในส่วนสมการ, ไม่มี `nan` และไม่มี `<rect width="-...` (ข้อผิดพลาด SVG negative width
ที่เคยพบและแก้แล้ว) รวมถึงตรวจว่า EE07 `VG = 5 V` ปรากฏเป็น `Not validated` และกรณี
Cutoff/Ohmic แสดง `Q (not validated)` กับ marker ที่ไม่ใช่ Valid Q

---

## 7. คำถามสรุปการเรียนรู้ (Learning Questions)

### 7.1 จุดตัด Transfer Characteristic กับ Bias Line ให้ผลทางวิศวกรรมอะไร?

จุดตัดคือคำตอบ **พร้อมกัน** ของสองเงื่อนไข: (1) อุปกรณ์จะนำกระแสเท่าใดเมื่อได้รับ `VGS`
ตามสมการอุปกรณ์ และ (2) วงจรไบอัสกำหนด `VGS` ใดให้อุปกรณ์เมื่อมีกระแส `ID` ไหล
ผลคือ `(VGSQ, IDQ)` ซึ่งเป็น **quiescent operating point** ของวงจร DC ทำให้เรารู้ว่า
อุปกรณ์ทำงานที่กระแสและแรงดันเท่าใด จากนั้นจึงคำนวณ `VS = ID·RS`, `VD = VDD − ID·RD`,
`VDS = VD − VS` เพื่อตรวจว่า `VDS` มากพอที่จะคงอยู่ใน Saturation (`VDS ≥ VGS − VP/VT`)
หรือไม่ ซึ่งเป็นเงื่อนไขที่ต้องใช้สมการนั้นตั้งแต่แรก และใช้ประเมิน headroom ของสัญญาณ
(VDS ที่เหลือก่อนเข้าโซน Ohmic) และการออกแบบให้ Q อยู่ใกล้กลางพิสัยที่ต้องการ
ถ้าเส้นทั้งสองไม่ตัดกันในช่วงที่อุปกรณ์นำกระแส แปลว่าวงจรไม่มี Q-point ที่ใช้ได้
(เช่น Cutoff หรือไม่มี physical root)

### 7.2 เหตุใด e-MOSFET ต้องพิจารณา `VT` และวงจร Gate Bias ต่างจาก JFET?

- **e-MOSFET เป็น normally-off:** ที่ `VGS = 0` ยังไม่มี channel จึงต้องให้ `VGS > VT`
  (Gate เป็นบวก) เพื่อเปิดอุปกรณ์ กระแสจึงเป็น `ID = K(VGS − VT)²` — `VT` เป็นพารามิเตอร์
  สำคัญที่เลื่อนจุดเริ่มนำกระแส (ดูข้อ 4.3: `VT` เปลี่ยน Q เปลี่ยนชัดเจน)
- **JFET เป็น normally-on:** ที่ `VGS = 0` มีกระแส `IDSS` อยู่แล้ว และใช้ Gate แรงดันลบ
  (reverse bias) เพื่อลดกระแสตาม `ID = IDSS(1 − VGS/VP)²` ในช่วง `VP ≤ VGS ≤ 0`
  จึงห้าม `VGS > 0` เพราะ Gate จะ forward-bias
- **ผลต่อวงจร Gate Bias:** Self-Bias แบบ `VG = 0` ด้วย `RS` จาก Source ใช้กับ JFET/d-MOSFET
  ได้ (สร้าง `VGS` ลบจาก `VS = ID·RS`) แต่กับ e-MOSFET `VGS = −ID·RS ≤ 0` จะทำให้อุปกรณ์
  Cutoff ตลอด — จึงไม่ใช้ Self-Bias กับ e-MOSFET แต่ใช้ **Voltage-Divider** ที่เลือก `R1/R2`
  ให้ `VG > VT` (EE08: `VG = 5 V`, `VGSQ = 4 V > 2 V`) หรือ **Drain-to-Gate Feedback**
  ที่ดึง `VG = VD > VT` จาก Drain (EE09: `VG = VD = 4 V`)

### 7.3 การเปลี่ยน `RS` ส่งผลต่อเส้น Bias และ Q อย่างไร?

- Self-Bias: `VGS = −ID·RS` → เส้น Bias ผ่านจุดกำเนิด มีความชัน `−1/RS` (ในแกน VGS–ID)
  เมื่อ `RS` เพิ่ม เส้นจะชันขึ้น (หมุนลง) จุดตัดเลื่อนลงตามเส้น Transfer → `IDQ` ลดลง
  และ `VGSQ` ลบมากขึ้น (ข้อมูล EE02: `RS` 0.5 → 1 → 2 kΩ ให้ `IDQ` 3.056 → 2.000 → 1.219 mA)
- Voltage Divider: `VGS = VG − ID·RS` → เส้นมีจุดตัดแกน VGS ที่ `VG` คงที่ และชันขึ้นตาม `RS`
  → `IDQ` ลดลง, `VGSQ` ลบมากขึ้น (EE03: `RS` 0.5 → 2 kΩ ให้ `IDQ` 6.686 → 2.404 mA,
  `VGSQ` −0.343 → −1.807 V), `VDSQ` เพิ่มขึ้นเพราะ `ID` ลดลง; กับ e-MOSFET (EE08)
  `RS` ที่เพิ่มขึ้นทำให้ `VS` มากขึ้น → `VGS` และ `IDQ` ลดลง (2.702 → 1.354 mA)
- โดยรวม `RS` ทำหน้าที่ **DC negative feedback**: ถ้า `ID` พยายามเพิ่มขึ้น `VS = ID·RS`
  จะสูงขึ้น ทำให้ `VGS = VG − VS` ลดลง ไปลด `ID` กลับมา จึง stabilize Q-point
  แต่ถ้า `RS` ใหญ่เกินไป Q จะเลื่อนเข้าใกล้ Cutoff (หรือต่ำกว่า `VT` สำหรับ e-MOSFET)

### 7.4 Feedback Bias และ Self-Bias ต่างกันอย่างไรในการกำหนด `VGS`?

| ประเด็น | Self-Bias | Drain-to-Gate Feedback Bias |
|---|---|---|
| การต่อ Gate | Gate ต่อกราวด์ผ่าน `RG` → `VG = 0` | Gate ต่อ Drain ผ่าน `RG` → `VG = VD` (เพราะ `IG ≈ 0` ไม่มีแรงดันตกคร่อม `RG`) |
| แรงดันที่ป้อนกลับ | จาก Source resistor `RS` | จาก Drain voltage ผ่าน `RD` |
| สมการ `VGS` | `VGS = −ID·RS` | `VGS = VD = VDD − ID·RD` (Source ต่อกราวด์) |
| ลักษณะเส้น Bias | ผ่านจุดกำเนิด, ความชัน `−1/RS` | จุดตัดแกน VGS ที่ `VDD`, ความชัน `−1/RD` |
| ข้อจำกัด | ต้องมี `RS > 0`; ใช้กับ JFET/d-MOSFET; กับ e-MOSFET ใช้ไม่ได้เพราะ `VGS ≤ 0` | Source ต่อกราวด์ (`RS = 0`); เหมาะกับ e-MOSFET เพราะบังคับ `VG = VD > VT` ได้ |
| การป้อนกลับ | `ID ↑ → VS ↑ → VGS ↓ → ID ↓` | `ID ↑ → VD ↓ → VGS ↓ → ID ↓` |

ทั้งสองแบบเป็น DC negative feedback ที่ทำให้ Q-point เสถียร แต่ **แหล่งของสัญญาณป้อนกลับ
คนละจุด**: Self-Bias วัดกระแสที่ Source (`RS`) ส่วน Feedback Bias วัดแรงดันที่ Drain (`VD`)
ผ่าน `RD` และการกำหนด `RG` ใน Feedback Bias เป็นตัวส่งแรงดัน `VD` มาให้ Gate (ในอุดมคติ
`RG` ไม่เปลี่ยน Q-point เพราะ `IG ≈ 0` แต่จำเป็นต่อการแยก/impedance ในทางปฏิบัติ)

### 7.5 เพราะเหตุใดผล Q จากสมการเดียวอาจไม่ใช่ Q ที่ใช้งานได้จริง?

เพราะสมการอุปกรณ์ (`ID = IDSS(1 − VGS/VP)²` หรือ `K(VGS − VT)²`) บอกเพียงว่า
"ถ้าอุปกรณ์อยู่ใน Saturation และมี `VGS` นี้ จะมีกระแสเท่านี้" แต่ยังไม่ตรวจว่า
1. **วงจรจ่ายแรงดันได้จริงหรือไม่** — ต้องเป็นไปตาม KVL `VDS = VDD − ID(RD + RS)`
   ตัวอย่าง EE02 `VDD = 6 V`: สมการ Shockley + Self-Bias ยังให้ราก `ID = 2 mA`,
   `VGS = −2 V` แต่ `VDS = 0 V < VGS − VP = 2 V` → อุปกรณ์อยู่ใน Ohmic ไม่ใช่ Saturation
   สมการที่ใช้จึงไม่ valid
2. **รากที่แก้ได้อยู่ในช่วงที่อุปกรณ์นำกระแสจริงหรือไม่** — สมการ quadratic อาจมี 2 ราก
   (EE03: 11.873 กับ 4.127 mA; EE08: 18 กับ 2 mA; EE09: 6.25 กับ 4 mA)
   รากที่ให้ `VGS` นอกช่วง (`< VP` หรือ `≤ VT`) เป็นรากทางคณิตศาสตร์ที่ต้องทิ้ง
3. **แรงดัน/node อยู่ในขอบเขตกายภาพหรือไม่** — EE07 `VG = 5 V` ให้ `ID = 9 mA`
   ตาม Square-law แต่ `VD = 15 − 9(2) = −3 V` ซึ่งเป็นไปไม่ได้ ระบบจึงติดป้าย `INVALID`
4. **อุปกรณ์อาจ Cutoff** — เมื่อ `VGS ≤ VP/VT` สมการกำลังสองไม่ได้อธิบายการนำกระแส
   ต้องรายงาน `ID ≈ 0` และไม่มี active Q-point

ดังนั้นจึงต้องแก้สมการอุปกรณ์ร่วมกับสมการไบอัส เลือกรากทางฟิสิกส์ แล้ว **ตรวจ Operating
Region และความสมเหตุสมผลของ Node Voltages ทุกครั้ง** ก่อนรายงานว่าเป็น Q-point ที่ใช้ได้

---

## 8. Mapping กับ Rubric (10 คะแนน)

| เกณฑ์ | คะแนน | หลักฐานในโปรเจกต์ |
|---|---|---|
| Device & Bias Coverage | 2 | EE01–EE09 ครบใน `src/cases.py` + `SUPPORTED`; UI มี case chips 9 ปุ่มและ dropdown Device/Bias ที่กรองตัวเลือกอัตโนมัติ; ภาพ EE01–EE09 ใน `docs/screenshots/` |
| Q-point Equations & Units | 3 | `src/fet_model.py` ใช้ Shockley กับ JFET/d-MOSFET และ Square-law กับ e-MOSFET, Bisection บนช่วง physical root, ตรวจ region, แสดงสมการแทนค่าพร้อมหน่วยและ `VG/VS/VD`; ข้อ 2 ของเอกสารนี้แสดงการคำนวณมือ 7 กรณี (EE02, EE03, EE04, EE06, EE07, EE08, EE09) เทียบผลโปรแกรม |
| Engineering Graphs | 2 | `src/charts.py` วาด Transfer × Bias Line และ DC Drain Load Line พร้อม Q จาก solver (จุดสีน้ำเงิน `Q-point` เมื่อ Valid, สีส้ม `Q (not validated)` เมื่อ Cutoff/Ohmic/Invalid); กราฟ Sensitivity แยก marker Valid Q / Cutoff / Not validated; ภาพ `ee02_fullpage.jpg`, `ee03_charts.jpg`, `ee07_cutoff_charts.jpg`, `ee09_charts.jpg` ฯลฯ |
| Parameter Study & Model Validity | 2 | ส่วน Parameter study เลือก sweep ได้ 11 พารามิเตอร์, ตาราง+กราฟอัปเดตจริงทุกแถว; Cutoff (EE07 VG=1), Ohmic warning (EE02 VDD=6), Input invalid (ER-02); ภาพ `ee07_cutoff*.jpg`, `ee02_ohmic*.jpg`, `ee07_sensitivity.jpg`, `input_check_er02.jpg`; ข้อ 4–5 ของเอกสารนี้ |
| Demonstration & Engineering Explanation | 1 | วิธีรัน + หลักฐาน Web UI จริง + `verify_lab06`/`verify_web` ผ่านทั้งหมด + คำตอบคำถามการเรียนรู้ 5 ข้อในข้อ 7 |

## 9. การปฏิบัติตาม Engineering Requirements

| ข้อ | สาระ | หลักฐาน |
|---|---|---|
| ER-01 | ผลต้องสัมพันธ์กับ Input ปัจจุบัน | ทุก Request เรียก `build_state()` → `solve_qpoint()` ใหม่; sensitivity sweep เรียก `solve_qpoint()` ต่อแถว; เปลี่ยนค่าใน UI แล้ว Q/กราฟ/สมการเปลี่ยนพร้อมกัน (ดูข้อ 4) |
| ER-02 | ไม่ยืนยันผลถ้าแบบจำลองไม่ครอบคลุม | Cutoff/Ohmic/Invalid แสดงสถานะและ Warning ชัดเจน; input นอกขอบเขตได้ error และไม่แสดงผลเดิม (ข้อ 5) |
| ER-03 | หน่วยและนิยามแรงดันชัดเจน ผลตัวเลข/กราฟ/สถานะอ้างอิง Input ชุดเดียวกัน | หน่วย V, mA, kΩ, mA/V² กำกับใน UI และสมการ; Q เดียวกันถูกส่งให้การ์ดตัวเลข, กราฟทั้งสอง, และสมการจาก `QPoint` object เดียว |
| ER-04 | Q บนกราฟมาจากผลคำนวณและสอดคล้องสมการทั้งสอง | `transfer_svg()` และ `loadline_svg()` รับ `q` เดียวกัน; Q อยู่บน Bias Line และ Load Line ตามข้อ 3; มีข้อความ `VGS > 0 not allowed` และโซน CUTOFF/OHMIC; Q ที่ไม่ผ่าน region ใช้สีส้ม `Q (not validated)` ไม่ใช่ `Q-point` |
| ER-05 | UI ต้องช่วยให้เลือกวงจร ปรับค่า มองเห็น Q และอธิบายผลได้ | หน้าเดียวมี case chips, ฟอร์มพารามิเตอร์ที่แสดงเฉพาะค่าที่เกี่ยวข้อง, ปุ่ม demo Cutoff/Ohmic, schematic ตามชนิด FET, การ์ด Q/Node, กราฟ, สมการ (พร้อมข้อตกลงอ้างอิงกราวด์ 0 V/หน่วย/หลักการเลือกราก), Sensitivity; ภาพ `ee01_inputs.jpg`, `ee02_fullpage.jpg` |
| ER-06 | ต้องอธิบายเหตุผลทาง electronics จากผลจริง | เอกสารนี้คำนวณมือก่อนเทียบกับผลโปรแกรม (ข้อ 2) และอธิบายกลไกทางวิศวกรรมของทุกการทดลอง (ข้อ 3–5, 7) |

### 9.1 สรุปการแก้ไขหลังตรวจเทียบ Rubric (รอบสุดท้าย)

| จุดที่พบ | การแก้ไข | ไฟล์ที่แก้ | หลักฐาน/การทดสอบ |
|---|---|---|---|
| กรณี Cutoff/Ohmic/Invalid ยังใช้จุด Q สีเดียวกับ Q-point ปกติ ทำให้กราฟดูเหมือนยืนยันผลที่ใช้ไม่ได้ | เปลี่ยนสี + legend เป็น `Q (not validated)` และเพิ่ม marker Cutoff / Not validated ในกราฟ Sensitivity (เส้นกราฟลากเฉพาะ Valid Q) | `src/charts.py` | `ee07_cutoff_charts.jpg`, `ee02_ohmic_charts.jpg`, `ee07_sensitivity.jpg`, `ee02_ohmic_sensitivity.jpg`, `ee07_cutoff_sensitivity.jpg`; `verify_web` PASS |
| ยังไม่มีข้อความอ้างอิงกราวด์/ทิศทางกระแส/หลักการเลือกรากทางฟิสิกส์กำกับส่วนสมการใน UI | เพิ่มข้อความ `eq-note` ใต้หัวข้อสมการ (0 V reference, `VGS = VG − VS`, `VDS = VD − VS`, หน่วย, ช่วง Physical Root ของ JFET/d-MOSFET/e-MOSFET) | `templates/_result.html`, `static/style.css` | `ee03_equations.jpg`; `verify_web` ตรวจ `อ้างอิงกราวด์ 0 V` + `รากทางฟิสิกส์` PASS |
| เปลี่ยนกรณี/Device/Bias แล้วค่า `sweep` ของอุปกรณ์เดิมค้างใน URL (เช่น `sweep=vt` จาก EE08 ไป EE07) | ล้าง `sweep` เมื่อ context (device|bias) เปลี่ยนหรือคลิก case chip แล้วให้ server เลือกค่าเริ่มต้นของวงจรใหม่ | `static/app.js` | ทดสอบในเบราว์เซอร์: EE08 (`sweep=vt`) → คลิก EE07 ได้ `sweep=vg`, URL ไม่มี `sweep=vt`; เปลี่ยนเฉพาะ sweep ทำให้ chip ยัง active |
| ยังไม่มีการตรวจอัตโนมัติของเครื่องหมาย unvalidated และข้อความกำกับสมการ | เพิ่ม check ใน `verify_web.py` (equations note, EE07 VG=5 Not validated, cutoff/ohmic markers, legend ปกติ) | `src/verify_web.py` | `python -m src.verify_web` → PASS ทั้ง 18 checks |

## 10. ข้อจำกัดของแบบจำลอง (Model Limits)

- เป็น **DC ideal model** ไม่รวม AC, capacitance, temperature, breakdown, channel-length
  modulation, body effect หรือความคลาดเคลื่อนของอุปกรณ์จริง
- JFET: ใช้ได้เฉพาะ `VP ≤ VGS ≤ 0`; `VGS > 0` ถูกปฏิเสธ (forward gate bias)
- d-MOSFET: ใช้ Shockley ได้ทั้ง depletion (`VGS < 0`) และ enhancement (`VGS > 0`)
  ตราบที่ `VGS > VP`
- e-MOSFET: ใช้ `ID = K(VGS − VT)²` เมื่อ `VGS > VT`; `VGS ≤ VT` เป็น Cutoff
- Sensitivity/การ์ดตัวเลขใช้ `IG ≈ 0`; `RG` จึงไม่เปลี่ยน Q-point ในอุดมคติ
- เงื่อนไข Saturation: `VDS ≥ VGS − VP` (JFET/d-MOSFET) และ `VDS ≥ VGS − VT` (e-MOSFET);
  ถ้าไม่ผ่านจะรายงาน `OHMIC (triode)` และไม่ถือเป็น Q-point ที่ยืนยันแล้ว
- ไม่รองรับ JFET/d-MOSFET กับ Drain Feedback และ e-MOSFET กับ Self-Bias เพราะอยู่นอก
  ขอบเขต EE01–EE09 (ระบบตอบ error โดยไม่เดาคำตอบ)

## 11. รายการภาพหลักฐานทั้งหมด (`docs/screenshots/`)

| ไฟล์ | เนื้อหา |
|---|---|
| `ee01_inputs.jpg` | หน้า UI: case chips EE01–EE09, ฟอร์ม Device & Bias, พารามิเตอร์, Parameter study, ปุ่ม demo |
| `ee01_result.jpg` | EE01 JFET Fixed: การ์ด Q, Node Voltages, Schematic |
| `ee02_fullpage.jpg` | EE02 JFET Self-Bias ทั้งหน้า: Q, Schematic, กราฟ 2 ภาพ (Transfer × Bias, Load Line), สมการ 6 ขั้นพร้อมข้อตกลงอ้างอิงกราวด์, Sensitivity |
| `ee03_charts.jpg` | EE03 JFET Divider: Transfer × Bias Line และ Load Line |
| `ee03_equations.jpg` | EE03: ข้อตกลงหน่วย/กราวด์ 0 V/หลักการเลือกราก + สมการและขั้นตอนแทนค่าครบ 7 ขั้น |
| `ee03_sensitivity.jpg` | EE03: กราฟ Sensitivity ของ `IDQ` ต่อ `RS` |
| `ee04_charts.jpg` | EE04 d-MOSFET Fixed: VGS = +1 V (enhancement mode) |
| `ee05_result.jpg` | EE05 d-MOSFET Self-Bias: การ์ด Q และ Schematic |
| `ee06_result.jpg` | EE06 d-MOSFET Divider: Q, Node Voltages, Warning/Note, Schematic |
| `ee07_charts.jpg` | EE07 e-MOSFET Fixed: Square-law × เส้นตั้ง VG = 4 V |
| `ee07_cutoff.jpg` | Model limit: EE07 VG = 1 V → CUTOFF + Warning (การ์ด Q) |
| `ee07_cutoff_charts.jpg` | Model limit (Cutoff): กราฟ Transfer/Load Line แสดงจุดสีส้ม `Q (not validated)` |
| `ee07_cutoff_sensitivity.jpg` | Model limit (Cutoff): Sensitivity แสดงวงกลมกลวง `Cutoff (ID=0)` ทุกแถว |
| `ee07_sensitivity.jpg` | EE07: Sensitivity ของ `VG` แสดง `Valid Q` (3–4.5 V) และ `Not validated` (5 V, VDS = −3 V) |
| `ee08_result.jpg` | EE08 e-MOSFET Divider: Q, Node Voltages, Note, Schematic |
| `ee08_charts.jpg` | EE08: Transfer × Bias และ Load Line |
| `ee09_charts.jpg` | EE09 e-MOSFET Drain Feedback: Bias Line ตัด Square-law ที่ Q(4 V, 4 mA) |
| `ee02_ohmic_warning.jpg` | Model limit: EE02 VDD = 6 V → OHMIC (triode) + Warning (การ์ด Q) |
| `ee02_ohmic_charts.jpg` | Model limit (Ohmic): กราฟ Transfer/Load Line แสดงจุดสีส้ม `Q (not validated)` และโซน OHMIC |
| `ee02_ohmic_sensitivity.jpg` | Model limit (Ohmic): Sensitivity ของ `RS` แสดงสี่เหลี่ยมสีส้ม `Not validated` ทุกแถว |
| `input_check_er02.jpg` | ER-02: EE01 VG = +1 V ถูกปฏิเสธพร้อมเหตุผล |

---

ENG29 2121 · Lab 06 · FET Bias & Q-Point Analyzer · Tanakit Nakboonma (6806477)
