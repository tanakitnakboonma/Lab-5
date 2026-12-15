# Design — JFET Analyzer (N-channel, DC)

- Project: `jfet-analyzer`
- Version: 1.0 (Lab 05)
- Scope: N-channel JFET, DC transfer characteristic และ DC self-bias
  ตามแบบจำลอง Shockley (อุดมคติ, ไม่คิดอุณหภูมิ)

---

## 1. Problem Statement

นักศึกษาต้องหาความสัมพันธ์ `ID–VGS` และจุดทำงาน Self-Bias ของ N-channel JFET
บ่อยครั้ง และการคำนวณมือเสียเวลาพร้อมมีโอกาสพลาดหน่วยหรือเลือกรากผิด
โปรแกรมนี้รับพารามิเตอร์ของอุปกรณ์และวงจร แล้วสร้างชุดข้อมูล Transfer Curve,
กราฟที่มีหน่วยครบ, Q-point และ Warning เมื่อแบบจำลองไม่ครอบคลุม
ผลลัพธ์ทุกค่าจึงตรวจเทียบกับสมการด้วยมือได้

**ผู้ใช้:** นักศึกษา Electrical Engineering (และผู้ที่ต้องตรวจการบ้าน JFET)
**ประโยชน์:** ลดเวลาคำนวณซ้ำ, เห็นช่วงที่แบบจำลองใช้ไม่ได้ทันที,
มีหลักฐานการตรวจสอบที่รันซ้ำได้

## 2. Functional Requirements

| ID | Requirement | Input | Output |
|---|---|---|---|
| FR-01 | คำนวณกระแส Drain จากสมการ Shockley ในช่วง `VP ≤ VGS ≤ 0` | `IDSS` [mA], `VP` [V], `VGS` [V] | `ID` [mA] + สถานะ `ACTIVE`/`CUTOFF` |
| FR-02 | สร้างชุดข้อมูล Transfer Curve ตั้งแต่ `VGS = VP` ถึง `0 V` | `IDSS`, `VP`, จำนวนจุด ≥ 2 | ตาราง `(VGS, ID, status)` |
| FR-03 | วาดกราฟ `ID (mA)` vs `VGS (V)` พร้อมแกน หน่วย และเส้น `VP`/`IDSS` | ชุดข้อมูลจาก FR-02 | ไฟล์ PNG |
| FR-04 | แก้สมการ Self-Bias (`VGS = −ID·RS`) ร่วมกับ Shockley และคืน Q-point | `VDD` [V], `RD` [kΩ], `RS` [kΩ], `IDSS` [mA], `VP` [V] | `IDQ`, `VGSQ`, `VDSQ`, `VG`, `VS`, `VD` |
| FR-05 | ตรวจ Operating Region ด้วยเงื่อนไข `VDS ≥ VGS − VP` และแจ้ง Warning เมื่อไม่ผ่าน | ผลจาก FR-04 | `region` + รายการ Warning |
| FR-06 | ปฏิเสธ Input ที่ผิดแบบจำลอง (`VP ≥ 0`, `VGS > 0`, `IDSS ≤ 0`, `R ≤ 0`) | ค่าที่ผู้ใช้ป้อน | ข้อความ ERROR ทาง stderr + exit code 2 |
| FR-07 | รัน Acceptance Cases J1–J6 จากคำสั่งเดียว | — | ตาราง Expected/Observed/PASS–FAIL |

## 3. Non-functional Requirements

| ID | Requirement | วิธีตรวจ |
|---|---|---|
| NFR-01 | ทุกค่าที่แสดงต้องมีหน่วยกำกับ และใช้ระบบหน่วยเดียวตลอดโปรแกรม (mA, kΩ, V) | อ่าน Output และกราฟ |
| NFR-02 | ค่าที่ผิดช่วงต้องไม่ถูกแปลงเป็นผลลัพธ์ที่ดูสำเร็จ (Error ≠ Result) | รันกรณี J5, J6 |
| NFR-03 | โปรแกรมรันได้ด้วย Python 3.10+ และ dependency เดียวคือ `matplotlib` | ติดตั้งใหม่แล้วรันตาม README |
| NFR-04 | ผลลัพธ์ต้องทำซ้ำได้ (deterministic): Input เดิม → Output เดิม | รัน `demo` สองครั้ง |
| NFR-05 | โค้ดแยกความรับผิดชอบ: Transfer Model / Self-Bias Solver / CLI | อ่านโครงสร้าง `src/` |

## 4. Acceptance Criteria

| ID | Input / เงื่อนไข | Expected Behavior |
|---|---|---|
| AC-01 | `IDSS = 8 mA`, `VP = −4 V`, `VGS = 0 V` | `ID = 8.000 mA` (เท่ากับ `IDSS`) |
| AC-02 | `IDSS`, `VP` เดิม, `VGS = VP = −4 V` | `ID = 0 mA`, สถานะ `CUTOFF` |
| AC-03 | `IDSS`, `VP` เดิม, `VGS = −2 V` | `ID = 2.000 mA` ตรงกับ式计算มือ |
| AC-04 | `VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V` | `IDQ = 2 mA`, `VGSQ = −2 V`, `VDSQ = 9 V`, `SATURATION` |
| AC-05 | เปลี่ยนเฉพาะ `VDD = 6 V` | Q-point เดิมแต่ `VDSQ = 0 V` และต้องมี **Warning** ว่าแบบจำลองใช้ไม่ได้ |
| AC-06 | `VP ≥ 0` หรือ `VGS > 0` | ข้อความ ERROR ชัดเจน (ไม่คำนวณต่อ) |
| AC-07 | เปลี่ยน `IDSS` เป็น `4 mA` (กรณีเสริม) | กราฟและ `ID` เปลี่ยนตามสัดส่วน (ทดสอบด้วยตา) |

## 5. Input / Output Contract

### Input

| ชื่อ | หน่วย | ช่วงที่ยอมรับ | หมายเหตุ |
|---|---|---|---|
| `IDSS` | mA | `> 0` | กระแสอิ่มตัวที่ `VGS = 0` |
| `VP` | V | `< 0` | `VP = VGS(off)` ของ N-channel |
| `VGS` | V | `VP ≤ VGS ≤ 0` | `> 0` ถูกปฏิเสธ (นอก Scope) |
| `VDD` | V | `> 0` | แหล่งจ่าย DC |
| `RD`, `RS` | kΩ | `> 0` | ใช้ `mA × kΩ = V` |
| `points` | จำนวนจุด | `≥ 2` | จำนวนตัวอย่างของกราฟ |

### Output

| ชื่อ | หน่วย | ความหมาย |
|---|---|---|
| `ID` | mA | กระแส Drain ที่คำนวณได้ |
| `VGSQ`, `VDSQ` | V | แรงดันที่จุดทำงาน |
| `region` | — | `SATURATION` / `OHMIC (triode)` / `CUTOFF` |
| `warnings` | — | ข้อความอธิบายว่าเหตุใดแบบจำลองใช้ไม่ได้ |
| ไฟล์ PNG | — | กราฟ `ID (mA)` vs `VGS (V)` |
| exit code | — | `0` สำเร็จ, `2` Input ผิด |

**เมื่อให้คำตอบอย่างน่าเชื่อถือไม่ได้:** โปรแกรมยังแสดงตัวเลขที่แก้สมการได้
แต่ต้องติดป้าย `WARNING — model not applicable` และห้ามสรุปว่าเป็น
Q-point ที่ใช้ได้ (เช่นกรณี `VDS < VGS − VP`)

## 6. Architecture / Data Flow

```mermaid
flowchart LR
    A["CLI / User Input<br/>IDSS, VP, VGS<br/>VDD, RD, RS"] --> B["validate_device()<br/>units + ranges<br/>VP &lt; 0, VGS ≤ 0"]
    B -->|invalid| E["ERROR message<br/>exit code 2"]
    B -->|valid| C["jfet_model.py<br/>drain_current()<br/>transfer_curve()<br/>plot_transfer_curve()"]
    B -->|valid| D["self_bias.py<br/>solve_self_bias()<br/>Bisection on ID"]
    C --> F["transfer_curve.png<br/>ID (mA) vs VGS (V)"]
    C --> G["ID at VGS"]
    D --> H["Q-point<br/>IDQ, VGSQ, VDSQ"]
    H --> I{"VDS ≥ VGS − VP ?"}
    I -->|yes| J["Region = SATURATION"]
    I -->|no| K["WARNING<br/>model not applicable"]
    G --> L["Student verification<br/>docs/validation.md"]
    J --> L
    K --> L
```

```
Input ──► Validate ──► ┌ Transfer Model ──► Table + PNG ─┐
                       └ Self-Bias Solver ──► Q-point ───┴─► Result + Warning
```

### หน้าที่ของแต่ละโมดูล

| ไฟล์ / ฟังก์ชัน | รับอะไร | ทำอะไร | คืนอะไร |
|---|---|---|---|
| `src/jfet_model.py::validate_device` | `IDSS`, `VP` | ตรวจ `IDSS > 0` และ `VP < 0` | ไม่คืนค่า (raise `ValueError`) |
| `src/jfet_model.py::drain_current` | `IDSS`, `VP`, `VGS` | เลือกสาขา Active/Cutoff แล้วใช้ Shockley | `ID` [mA] |
| `src/jfet_model.py::transfer_curve` | `IDSS`, `VP`, `points` | วน Loop สร้างจุดจาก `VP` ถึง `0` | `list[TransferPoint]` |
| `src/jfet_model.py::plot_transfer_curve` | ชุดข้อมูล, path, Q-point (ถ้ามี) | วาดกราฟพร้อมหน่วย | path ของ PNG |
| `src/self_bias.py::solve_self_bias` | `VDD`, `RD`, `RS`, `IDSS`, `VP` | Bisection หา `ID` ที่สอดคล้องทั้งสองสมการ แล้วตรวจ Region | `BiasResult` |
| `src/cli.py` | argument จากผู้ใช้ | เรียกโมดูลและจัดรูปแบบ Output | ข้อความ + exit code |
| `src/acceptance.py` | — | รัน J1–J6 | ผล PASS/FAIL |

### Programming concepts ที่ใช้ในโปรเจกต์

| แนวคิด Python | ใช้ตรงไหน |
|---|---|
| Function + Parameters + Return | `drain_current(IDSS, VP, VGS)` คืน `ID`; `solve_self_bias(...)` คืน `BiasResult` |
| Condition / `if` | แยก `ACTIVE` / `CUTOFF` / `OHMIC` / `INVALID` และเลือกว่าจะแจ้ง Warning หรือไม่ |
| Loop / List | `transfer_curve()` วนสร้างจุด `VGS` หลายค่าสำหรับกราฟ |
| Dictionary / Structured Output | `@dataclass BiasResult` รวม Q-point พร้อมหน่วยและ Operating Status |
| Debugging | ไล่ตรวจ Units → Equations → Conditions → รากที่เลือก (บันทึกใน `validation.md`) |

## 7. Design Decisions (และเหตุผล)

1. **Bisection บนช่วง `[0, min(IDSS, −VP/RS)]`** — ที่ `ID = 0` สมการให้ค่า
   มากกว่า 0 และที่ขอบบนให้ค่าน้อยกว่าหรือเท่ากับ 0 จึงมีรากเดียวตามทฤษฎี
   ค่ากลาง (Intermediate Value) ไม่ต้องเดา และไม่ต้องเลือกราก quadratic
   ที่อาจอยู่นอกช่วงฟิสิกส์
2. **แยก `jfet_model` กับ `self_bias`** — Transfer Model ใช้เดี่ยวได้
   (Step 5) และ Self-Bias ต่อยอดทีหลัง (Step 6) ทำให้ทดสอบทีละส่วนได้
3. **ใช้ mA กับ kΩ** — ตัวเลขที่ผู้ใช้ป้อนตรงกับ datasheet และ
   `mA × kΩ = V` ทำให้ไม่มีตัวแปลงหน่วยซ่อนอยู่
4. **Warning แทนการปรับผลให้ดูดี** — ตาม NFR-02 ถ้า `VDS` ไม่ถึงค่า
   Saturation โปรแกรมต้องบอกว่าแบบจำลองใช้ไม่ได้ ไม่ใช่รายงาน Q-point ปลอม
5. **ไม่ใช้ Web Framework / SPICE** — เกิน Scope ของคาบ 3 ชั่วโมง และ
   ไม่เพิ่มความสามารถในการตรวจสอบผล

## 8. Approval

> **Design reviewed and approved by me.**
>
> เหตุผล: โครงสร้าง Input → Validate → Transfer / Self-Bias → Result + Warning
> ตรงกับลำดับการทำงานจริงในโค้ด, แยกโมดูลให้ตรวจทีละส่วนได้ตามเวลาในคาบ,
> และทุก Output มีหน่วยกับเงื่อนไขความถูกต้องกำกับ จึงใช้เป็นหลักฐาน
> ของ CLO3 ได้โดยไม่ต้องพึ่งคำอธิบายจาก AI
