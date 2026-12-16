# JFET Analyzer (MVP)

เครื่องมือสำหรับคำนวณจุดทำงาน DC (Q-point) ของวงจร **n-channel JFET แบบ voltage-divider bias** และพล็อตกราฟประกอบการวิเคราะห์  
โปรเจกต์นี้ออกแบบมาเพื่อช่วยนักศึกษาวิศวกรรมไฟฟ้าในการตรวจคำตอบจากการคำนวณมือ/ใบแล็บ และมองเห็นตำแหน่งจุดทำงานบนกราฟได้ชัดเจน

> สถานะโปรเจกต์: กำลังอยู่ในช่วงวางสเปก MVP (ยังไม่มีโค้ดการคำนวณใน repo นี้)  
> รายละเอียดสเปกเต็มอยู่ที่ [`docs/ideas.md`](docs/ideas.md)
> ลิงก์ทดลองใช้งานเว็บแบบกดเปลี่ยนค่าได้: [JFET Analyzer Live Demo](https://tongchaichutikran0610867038-oss.github.io/jfet-analyzer/)

## เป้าหมาย

- คำนวณจุดทำงาน DC: `VG`, `IDQ`, `VGSQ`, `VDSQ`
- ระบุสถานะย่านทำงาน: `Cutoff`, `Ohmic/Triode`, `Saturation/Active` (รวมกรณีขอบเขต)
- แสดงกราฟ **Transfer Curve + Bias Load Line + Q-point** ด้วย `matplotlib`
- แจ้งเตือนเมื่อจุดทำงานอยู่นอกย่าน saturation แต่ยังคงแสดงผลคำนวณและ mark จุด Q บนกราฟ

## ขอบเขต MVP

### รองรับ
- n-channel JFET เท่านั้น
- ทอพอโลยี **voltage-divider bias** เท่านั้น (`VDD, R1, R2, RD, RS`)
- อินพุตผ่าน Python CLI แบบ interactive prompt ทีละค่า
- แสดงผลตัวเลขใน CLI และพล็อตกราฟด้วย `matplotlib`
- มีตัวเลือกบันทึกกราฟเป็นไฟล์รูปภาพ

### ไม่รองรับ (นอกขอบเขต MVP)
- p-channel JFET
- ทอพอโลยีอื่น (fixed-bias, self-bias, common-gate ฯลฯ)
- การวิเคราะห์สัญญาณเล็ก (AC small-signal) เช่น `gm`, `Av`, `Zi`, `Zo`
- GUI/เว็บ/drag-and-drop
- โมเดลอุปกรณ์ขั้นสูง (temperature effect, `IGSS`, breakdown)

## สมมติฐานและ Convention

- ใช้ชื่อพารามิเตอร์ `VGS(off)` (ถือว่า `VP = VGS(off)`)
- สำหรับ n-channel ใน MVP นี้ `VGS(off) < 0` (เช่น `-4 V`)
- สมมติ `IG ≈ 0` (gate reverse-biased)
- หน่วยอินพุตคงที่:
  - `VDD`, `VGS(off)` : Volt (V)
  - `IDSS` : milliampere (mA)
  - `R1`, `R2`, `RD`, `RS` : kilo-ohm (kΩ)
- คำนวณภายในด้วยหน่วยที่สอดคล้องกันเสมอ (เช่นคู่ `mA·kΩ = V`)

## อินพุต

| ตัวแปร | ความหมาย | หน่วย | เงื่อนไข |
|---|---|---:|---|
| `VDD` | แรงดันเลี้ยง DC | V | `VDD > 0` |
| `R1` | ตัวต้านทานแบ่งแรงดันด้านบน | kΩ | `R1 >= 0` |
| `R2` | ตัวต้านทานแบ่งแรงดันด้านล่าง | kΩ | `R2 >= 0` และ `R1 + R2 > 0` |
| `RD` | ตัวต้านทานเดรน | kΩ | `RD >= 0` |
| `RS` | ตัวต้านทานซอร์ส | kΩ | `RS >= 0` |
| `IDSS` | กระแส drain อิ่มตัว | mA | `IDSS > 0` |
| `VGS(off)` | แรงดัน gate-source cutoff | V | `VGS(off) < 0` |

## แบบจำลองการคำนวณ (DC)

สมการหลักที่ใช้ใน MVP:

1. แรงดันที่ gate (สมมติ `IG ≈ 0`)  
   `VG = VDD * R2 / (R1 + R2)`
2. เส้นโหลดไบแอส (load line บนระนาบ transfer)  
   `VGS = VG - ID * RS`
3. สมการ Shockley (transfer curve ของ JFET)  
   `ID = IDSS * (1 - VGS / VGS(off))^2`
4. แรงดัน drain-source  
   `VDS = VDD - ID * (RD + RS)`

การหาจุด Q-point ทำโดยหาจุดตัดระหว่างสมการ (2) และ (3) แล้วเลือกเฉพาะรากที่สมเหตุสมผลทางกายภาพ (เช่น `VGS(off) < VGS <= 0`, `ID >= 0`)

### การตัดสินย่านทำงาน (n-channel)

- **Cutoff**: `VGS <= VGS(off)` หรือ `ID ≈ 0`
- **Saturation/Active**: `VGS > VGS(off)` และ `VDS >= VGS - VGS(off)`
- **Ohmic/Triode**: `VGS > VGS(off)` และ `VDS < VGS - VGS(off)`

> ถ้าจุดทำงานอยู่นอก saturation (cutoff/ohmic) โปรแกรมตามสเปกจะยังคำนวณและแสดงผล แต่ต้องมีคำเตือนชัดเจน และยังคง mark จุด Q บนกราฟ

## ตัวอย่างเคสอ้างอิง (จากสเปก)

อินพุต:
- `IDSS = 8 mA`
- `VGS(off) = -4 V`
- `VDD = 12 V`
- `R1 = 2.2 MΩ` (= `2200 kΩ`)
- `R2 = 470 kΩ`
- `RD = 2.2 kΩ`
- `RS = 1.5 kΩ`

ผลคำนวณมือเบื้องต้น (ควรตรวจทานกับเฉลยแล็บจริงอีกครั้ง):
- `VG ≈ 2.112 V`
- `VGSQ ≈ -1.735 V` (เลือกรากที่ valid)
- `IDQ ≈ 2.565 mA`
- `VDSQ ≈ 2.510 V`
- สถานะ: `Saturation/Active` (เพราะ `VDSQ >= VGSQ - VGS(off) = 2.265 V`)

## แผนการใช้งาน CLI (ตามสเปก MVP)

เมื่อมีสคริปต์หลัก (เช่น `main.py`) รูปแบบการใช้งานที่ตั้งใจไว้คือ:

```bash
python main.py
```

โปรแกรมจะถามค่าทีละตัวผ่าน interactive prompt แล้วแสดงผลลัพธ์ เช่น:
- `VG`, `IDQ`, `VGSQ`, `VDSQ`
- สถานะย่านทำงาน
- คำเตือน (ถ้ามี)
- กราฟ transfer curve + bias load line + จุด Q-point
- ตัวเลือกบันทึกกราฟเป็นไฟล์

## ข้อกำหนดระบบ (ที่วางแผนไว้)

- Python 3.x
- `matplotlib`

ตัวอย่างการติดตั้ง dependency (เมื่อมีไฟล์โค้ด/requirements ในอนาคต):

```bash
pip install matplotlib
```

## เกณฑ์ตรวจสอบเบื้องต้น

- ผล `IDQ, VGSQ, VDSQ` ใกล้เคียงการคำนวณมือ/เฉลยแล็บที่ระดับทศนิยม 2–3 ตำแหน่ง
- รายงานสถานะย่านทำงานได้ถูกต้องตามเงื่อนไขที่กำหนด
- กรณีนอก saturation ต้องไม่บล็อกผลลัพธ์ แต่ต้องเตือนและยัง mark จุด Q บนกราฟ
- มีเคสทดสอบอย่างน้อย 3 เคส: saturation, ohmic/triode, cutoff (หรือเคสนอกราก valid/นอกสมมติฐาน)

## โครงสร้างโปรเจกต์ (ปัจจุบัน)

```text
.
├── README.md
└── docs/
    └── ideas.md
```

## เอกสารอ้างอิงในโปรเจกต์

- [docs/ideas.md](docs/ideas.md) — ขอบเขต MVP, สมการ, convention, กรณีเตือน, และเกณฑ์ยอมรับ
