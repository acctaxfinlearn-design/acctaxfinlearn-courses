# หน้าคอร์ส Acctaxfinlearn

หน้าเว็บ https://acctaxfinlearn.netlify.app/ อยู่ในโฟลเดอร์ `site/` เมื่อมีการแก้ไขใน branch `main` Netlify จะนำขึ้นเว็บให้เอง

- `site/index.html` หน้าเว็บ รายการคอร์สอยู่ในตัวแปร `S`
- `data/main-site.json` ข้อมูลคอร์สจากเว็บหลักที่เช็กครั้งล่าสุด
- `tools/check_main_site.py` เทียบเว็บหลักกับข้อมูลครั้งล่าสุด
- `CLAUDE.md` ขั้นตอนการอัปเดตประจำวัน
