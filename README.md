# รายงานแบบฝึกหัด Socket API & Docker (Assignment 1 & 2)

**ข้อมูลผู้จัดทำ**
* ชื่อ-นามสกุล: นายวสิษฐ์พล ชวลิต
* รหัสนักศึกษา: 6714951009
* กลุ่ม: 1

---

## โครงสร้างไฟล์

```
socket-docker-assignment/
├── .gitignore
├── README.md
├── exercise-1/
│   ├── server.py
│   ├── client.py
│   ├── Dockerfile.server
│   ├── Dockerfile.client
│   └── docker-compose.yml
└── exercise-2/
    ├── app.py
    ├── socket_server.py
    ├── Dockerfile.app
    ├── Dockerfile.socket
    └── docker-compose.yml
```

ต้องติดตั้ง Docker Desktop ก่อนถึงจะรันได้

---

## แบบฝึกหัดที่ 1: ระบบ Chat ด้วย Docker (2 Clients & 1 Server)

### คำอธิบายการทำงาน
ข้อนี้ทำระบบแชทง่าย ๆ ที่มี server 1 ตัวกับ client 2 ตัว ใช้ socket แบบ TCP ทุกตัวรันอยู่ใน container แยกกันและใช้ docker compose สั่งรันพร้อมกัน

- `server.py` เปิดพอร์ต 65432 รอ client มาเชื่อมต่อ พอมี client เข้ามาจะแยก thread ไปดูแลแต่ละคน ถ้า client คนไหนส่งข้อความมา server จะส่งต่อให้ client คนอื่นทั้งหมด
- `client.py` เชื่อมต่อไปที่ `server` (ชื่อ service ใน docker-compose ไม่ต้องใช้ IP) มี thread หนึ่งรอรับข้อความ อีกส่วนรอให้เราพิมพ์ข้อความส่งออกไป

### ขั้นตอนการเริ่มทำงาน (How to run)
1. เปิด Terminal และเข้าไปที่โฟลเดอร์แบบฝึกหัดที่ 1:
   ```bash
   cd exercise-1
   ```
2. build และรัน container
   ```bash
   docker compose up --build
   ```
3. เปิด terminal เพิ่มอีก 2 อัน แล้วเข้า client แต่ละตัว
   ```bash
   docker attach chat_client1
   ```
   ```bash
   docker attach chat_client2
   ```
   (จะใช้ `docker exec -it chat_client1 bash` แล้ว `python client.py` แบบในเอกสารก็ได้)
4. พิมพ์ข้อความแล้วกด Enter ข้อความจะไปขึ้นที่อีก client หนึ่ง
5. เลิกใช้แล้วปิดด้วย
   ```bash
   docker compose down
   ```

### ผลลัพธ์
ฝั่ง server
```
chat_server   | Server started on 0.0.0.0:65432
chat_server   | Client ('172.20.0.3', 33472) connected.
chat_server   | Client ('172.20.0.4', 46470) connected.
chat_server   | Message from ('172.20.0.4', 46470): hello
```
client2 ได้รับข้อความที่ client1 ส่งมา
```
Received: [172.20.0.4:46470] hello
```


### ส่วนที่แก้เพิ่มจากโค้ดในเอกสาร
ตอนแรกรันตามโค้ดในเอกสารแล้วบางครั้ง client ขึ้น `ConnectionRefusedError` เพราะ client เริ่มเร็วกว่า server (`depends_on` แค่รอให้ container เริ่ม ไม่ได้รอให้ server เปิดพอร์ตเสร็จ) เลยแก้ให้ client ลองเชื่อมต่อใหม่ทุก 1 วินาทีจนกว่าจะต่อได้

นอกจากนี้ก็ใส่ `-u` ตอนรัน python ใน Dockerfile เพราะไม่ใส่แล้ว log ไม่ขึ้น, ใส่ IP ของคนส่งไว้หน้าข้อความจะได้รู้ว่าใครพิมพ์ และเอา `version:` ออกจาก docker-compose เพราะ docker เวอร์ชันใหม่ขึ้นเตือนว่าเลิกใช้แล้ว

---

## แบบฝึกหัดที่ 2: เว็บแอปพลิเคชัน Flask และ Socket Server

### คำอธิบายการทำงาน
ข้อนี้มี 2 container คือ `web_app` (Flask) กับ `socket_server`

ผู้ใช้พิมพ์ข้อความในหน้าเว็บแล้วกดส่ง (POST) → Flask เอาข้อความไปส่งให้ socket server ที่พอร์ต 12345 → socket server ตอบกลับมาเป็น `Echo: ข้อความ` → Flask เอาคำตอบมาแสดงในหน้าเว็บ

หน้าเว็บแต่งเพิ่มจากในเอกสารนิดหน่อย ให้คำตอบขึ้นในหน้าเดียวกับฟอร์ม และมีประวัติข้อความที่ส่งไปล่าสุด 10 ข้อความ

### ขั้นตอนการเริ่มทำงาน (How to run)
1. เข้าโฟลเดอร์แบบฝึกหัดที่ 2
   ```bash
   cd exercise-2
   ```
2. build และรัน
   ```bash
   docker compose up --build
   ```
   รอจนขึ้น `Socket server is running and waiting for connections...`
3. เปิดเบราว์เซอร์ไปที่ http://localhost:5000
4. พิมพ์ข้อความแล้วกดส่ง
5. ดู log ได้ด้วย
   ```bash
   docker compose logs web_app
   docker compose logs socket_server
   ```
6. ปิดด้วย `docker compose down`

### ผลลัพธ์
หน้าเว็บแสดง
```
Message sent: hello from Flask
Response from server: Echo: hello from Flask
```
log ของ socket server
```
socket_server  | Connection from ('172.21.0.3', 48752)
socket_server  | Received message: hello from Flask
```


### ส่วนที่แก้เพิ่มจากโค้ดในเอกสาร
- ถ้า socket server ยังไม่เปิดหรือต่อไม่ได้ หน้าเว็บจะขึ้นข้อความ error แทนที่จะขึ้น 500
- ใช้ `render_template_string` แทนการต่อ string HTML เอง เพราะมันจะ escape ข้อความให้ ถ้ามีคนพิมพ์ `<script>` มาก็จะไม่ถูกรัน

---

## รวมคำสั่งที่ใช้

### ดาวน์โหลดโปรเจกต์
```bash
git clone https://github.com/6714951009-cell/socket-docker-assignment.git
cd socket-docker-assignment
```

### แบบฝึกหัดที่ 1
```bash
cd exercise-1
docker compose up --build        # build และรัน server + client 2 ตัว

# เปิด terminal ใหม่
docker attach chat_client1       # เข้า client 1 (ออกโดยไม่ปิด container: Ctrl+P แล้ว Ctrl+Q)

# เปิด terminal ใหม่อีกอัน
docker attach chat_client2       # เข้า client 2

# หรือเข้าแบบในเอกสาร
docker exec -it chat_client1 bash
python client.py

docker compose down              # ปิดและลบ container
cd ..
```

### แบบฝึกหัดที่ 2
```bash
cd exercise-2
docker compose up --build        # build และรัน web_app + socket_server
# เปิด http://localhost:5000

docker compose logs web_app      # ดู log ของ Flask
docker compose logs socket_server
docker compose down
cd ..
```

### คำสั่ง docker อื่น ๆ ที่ใช้บ่อย
```bash
docker ps                                       # ดู container ที่รันอยู่
docker compose ps                               # ดูสถานะ container ของ compose ในโฟลเดอร์นี้
docker stop chat_server chat_client1 chat_client2   # หยุดเฉพาะบาง container
docker system prune -a                          # ลบ container/image ที่ไม่ใช้ เพื่อคืนพื้นที่
```

### เช็คไฟล์ในโฟลเดอร์ (PowerShell)
```powershell
Get-ChildItem -Force | Select-Object Name, Length   # ดูชื่อไฟล์และขนาด ใช้ตอนหาว่า Dockerfile ว่างหรือชื่อผิด
Rename-Item dockerfile Dockerfile.server            # เปลี่ยนชื่อไฟล์
```

### อัปโหลดขึ้น GitHub
```bash
git init
git add .
git commit -m "Chapter 3: Socket API exercises 1-2"
git branch -M main
git remote add origin https://github.com/6714951009-cell/socket-docker-assignment.git
git push -u origin main

# แก้ไฟล์ทีหลังแล้วอัปใหม่
git add .
git commit -m "update"
git push
```

---

## ปัญหาที่เจอระหว่างทำ
1. รัน `docker-compose up --build` แล้วขึ้น `failed to read dockerfile: open Dockerfile.client: no such file or directory` ไปเช็คด้วย `Get-ChildItem` แล้วเจอว่าไฟล์ชื่อ `dockerfile` กับ `dockerfile.client` และไฟล์ client ขนาด 0 byte คือยังไม่ได้เซฟเนื้อหาลงไป แก้โดยเปลี่ยนชื่อเป็น `Dockerfile.server` / `Dockerfile.client` แล้วใส่เนื้อหาใหม่
2. ขึ้นเตือน `the attribute version is obsolete` แก้โดยลบบรรทัด `version: "3.9"` ออก
3. พิมพ์ใน terminal ที่รัน `docker compose up` แล้วข้อความไม่ส่งไป ต้องเปิด terminal ใหม่แล้ว `docker attach` เข้าไปที่ client ก่อนถึงจะพิมพ์ได้

## สรุป
จากแบบฝึกหัดนี้ได้รู้ขั้นตอนการใช้ socket ทั้งฝั่ง server (`socket` → `bind` → `listen` → `accept` → `recv/send`) และฝั่ง client (`socket` → `connect` → `send/recv`) ได้ลองใช้ thread ให้ server รับหลาย client พร้อมกัน และได้รู้ว่าใน docker compose container จะอยู่ network เดียวกัน เรียกหากันด้วยชื่อ service ได้เลยไม่ต้องรู้ IP
