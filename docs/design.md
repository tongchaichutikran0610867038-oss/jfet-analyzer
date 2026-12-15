## Overview

* Topology: n-channel JFET, voltage-divider bias (VDD, R1, R2, RD, RS)
* Primary device parameter: VGS(off) (negative for n-channel), IDSS, IG ≈ 0
* Interface: Python CLI (interactive prompt) + matplotlib plot (transfer curve + bias line + Q-point + warning label)

## Modules \& Data Flow

1. Input Module: รับค่าพารามิเตอร์และค่าตัวต้านทานตามหน่วยที่กำหนด (V, mA, kΩ)
2. Validation Module: ตรวจสอบเงื่อนไขค่า (เช่น VDD > 0, IDSS > 0, VGS(off) < 0, R1 + R2 > 0, ห้ามหารด้วยศูนย์) แล้วส่งค่าที่ผ่านการตรวจหรือแจ้ง error
3. Transfer Model Module: คำนวณเส้น Transfer Curve ของ n-channel JFET จากสมการ Shockley และช่วง VGS ที่กำหนด
4. Voltage-Divider Bias Solver Module: หาจุดทำงาน Q-point (IDQ, VGSQ, VDSQ) และตรวจสอบย่านการทำงาน (Cutoff, Ohmic/Triode, Saturation/Active, Boundary)
5. Warning \& Output Module: แสดงผลลัพธ์ตัวเลขใน CLI พร้อมข้อความเตือนเมื่ออยู่นอกย่าน saturation หรือมีเงื่อนไขพิเศษ และวาดกราฟ Transfer Curve + Bias Line + จุด Q (พร้อมตัวเลือกบันทึกไฟล์รูป)
6. \## Module I/O Summary
7. \- \*\*Transfer Model:\*\* รับค่าพารามิเตอร์และช่วงแรงดัน `VGS` จากส่วนที่ผ่านการตรวจสอบ -> ส่งข้อมูลเส้น Transfer Curve ไปให้ส่วนวาดกราฟ (`Plot`)
8. \- \*\*Voltage-Divider Bias Solver:\*\* รับค่าวงจรและพารามิเตอร์ที่ผ่านการตรวจสอบ -> คำนวณ `Q-point` (`IDQ`, `VGSQ`, `VDSQ`) และระบุย่านการทำงาน -> ส่งผลลัพธ์ไปให้ส่วนแจ้งเตือน (`Warning`) และส่วนวาดกราฟ (`Plot`)
9. 
10. \## Design Review \& Approval
11. Design reviewed and approved by me
12. ###### \- เหตุผลที่เลือกโครงสร้างนี้: แยกหน้าที่รับค่า ตรวจค่า คำนวณ และแสดงผล/กราฟออกจากกัน ทำให้ตรวจสอบสูตร ไล่จุดผิด และแก้ทีละส่วนได้ง่ายโดยไม่กระทบส่วนอื่น

