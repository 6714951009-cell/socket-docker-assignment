# รายงานแบบฝึกหัด Socket API & Docker (Assignment 1 & 2)

**ข้อมูลผู้จัดทำ**
* ชื่อ-นามสกุล: [ใส่ชื่อของคุณ]
* รหัสนักศึกษา: 6714951009
* กลุ่ม/เซคชัน: [ใส่กลุ่มเรียน]

**รายวิชา:** Network Programming — Chapter 3 : การใช้ Socket API ในการเขียนโปรแกรมเครือข่าย

---

## 📁 โครงสร้างโปรเจกต์

```
my-socket-assignment/
├── .gitignore                 <-- ไฟล์ระบุสิ่งที่ไม่ต้องการอัปโหลด (เช่น __pycache__)
├── README.md                  <-- ไฟล์อธิบายรายละเอียดและวิธีการรันงาน
├── exercise-1/                <-- แบบฝึกหัดที่ 1: Chat 2 Clients + 1 Server
│   ├── server.py
│   ├── client.py
│   ├── Dockerfile.server
│   ├── Dockerfile.client
│   └── docker-compose.yml
└── exercise-2/                <-- แบบฝึกหัดที่ 2: Flask + Socket Server
    ├── app.py
    ├── socket_server.py
    ├── Dockerfile.app
    ├── Dockerfile.socket
    └── docker-compose.yml
```

### สิ่งที่ต้องติดตั้งก่อน
* [Docker Desktop](https://www.docker.com/products/docker-desktop/) (มี Docker Compose มาในตัว)
* Git (สำหรับ clone โปรเจกต์)

```bash
git clone https://github.com/<username>/my-socket-assignment.git
cd my-socket-assignment
```

---

## 🛠️ แบบฝึกหัดที่ 1: ระบบ Chat ด้วย Docker (2 Clients & 1 Server)

### คำอธิบายการทำงาน
ระบบแชทนี้ประยุกต์ใช้ Socket API แบบ TCP ในการส่งข้อมูลระหว่าง Client 2 ตัว ผ่าน Server กลาง โดยรันอยู่ในรูปแบบของ Docker Multi-container และใช้ Docker Compose ในการจัดการ

| ส่วนประกอบ | ไฟล์ | หน้าที่ |
|---|---|---|
| Server | `server.py` | เปิดพอร์ต `65432` รอรับการเชื่อมต่อ สร้าง thread แยกสำหรับแต่ละ Client และกระจาย (broadcast) ข้อความไปยัง Client อื่นทุกตัว |
| Client | `client.py` | เชื่อมต่อไปที่ service ชื่อ `server` ส่งข้อความที่ผู้ใช้พิมพ์ และใช้ thread แยกคอยรับข้อความจาก Client อื่น |
| Container | `docker-compose.yml` | สร้าง 3 container: `chat_server`, `chat_client1`, `chat_client2` อยู่ใน network เดียวกัน |

**ลำดับการทำงานของ Socket**
* Server: `socket()` → `bind()` → `listen()` → `accept()` → `recv()` / `send()` → `close()`
* Client: `socket()` → `connect()` → `send()` / `recv()` → `close()`

### ขั้นตอนการเริ่มทำงาน (How to run)
1. เปิด Terminal และเข้าไปที่โฟลเดอร์แบบฝึกหัดที่ 1:
   ```bash
   cd exercise-1
   ```
2. สร้าง Image และรัน Container ทั้งหมด:
   ```bash
   docker compose up --build
   ```
   รอจนเห็นข้อความ `Server started on 0.0.0.0:65432` และ `Connected to server server:65432`
3. เปิด Terminal ใหม่ 2 หน้าต่าง แล้วเชื่อมต่อเข้า Client แต่ละตัว:
   ```bash
   # Terminal 2
   docker attach chat_client1
   ```
   ```bash
   # Terminal 3
   docker attach chat_client2
   ```
   > หรือใช้วิธีตามเอกสาร: `docker exec -it chat_client1 bash` แล้วรัน `python client.py`
4. พิมพ์ข้อความแล้วกด Enter ข้อความจะไปแสดงที่ Client อีกฝั่งผ่าน Server
   (ออกจาก `docker attach` โดยไม่หยุด container: กด `Ctrl+P` ตามด้วย `Ctrl+Q`)
5. ตรวจสอบ Container ที่กำลังทำงาน:
   ```bash
   docker ps
   ```

### ผลลัพธ์การทำงาน
**Server**
```
chat_server   | Server started on 0.0.0.0:65432
chat_server   | Client ('172.20.0.3', 33472) connected.
chat_server   | Client ('172.20.0.4', 46470) connected.
chat_server   | Message from ('172.20.0.4', 46470): hello
```
**Client 1** (ผู้ส่ง)
```
Connected to server server:65432
Enter message: hello
```
**Client 2** (ผู้รับ)
```
Connected to server server:65432
Received: [172.20.0.4:46470] hello
```

<!-- ใส่ภาพหน้าจอ เช่น ![Exercise 1](screenshots/exercise1.png) -->

### สิ่งที่ปรับปรุงจากโค้ดตัวอย่าง
* Client ลองเชื่อมต่อซ้ำทุก 1 วินาทีจนกว่า Server จะพร้อม เพราะ `depends_on` รอแค่ให้ container เริ่ม ไม่ได้รอให้ Server เปิดพอร์ต
* Server ใช้ `threading.Lock` ป้องกันการแก้รายชื่อ Client พร้อมกันหลาย thread และใช้ `SO_REUSEADDR` เพื่อ restart ได้ทันที
* ข้อความที่ broadcast มีที่อยู่ผู้ส่งนำหน้า เพื่อให้รู้ว่าใครเป็นคนส่ง
* รัน Python ด้วย `-u` เพื่อให้ log แสดงทันทีใน `docker compose`
* ลบ `version:` ออกจาก `docker-compose.yml` เพราะ Docker Compose รุ่นใหม่เลิกใช้แล้ว

### ปิดการทำงาน
```bash
docker compose down
```

---

## 🌐 แบบฝึกหัดที่ 2: เว็บแอปพลิเคชัน Flask และ Socket Server

### คำอธิบายการทำงาน
เว็บแอปพลิเคชันที่สร้างด้วย Flask ให้ผู้ใช้กรอกข้อความผ่านหน้าเว็บและส่งด้วย **POST method** จากนั้น Flask จะทำหน้าที่เป็น Socket Client ส่งข้อความต่อไปยัง Socket Server ผ่าน TCP และนำคำตอบที่ได้กลับมาแสดงบนหน้าเว็บ โดยแยกเป็น 2 container

```
Browser ──HTTP POST──▶ web_app (Flask :5000) ──TCP──▶ socket_server (:12345)
Browser ◀──HTML──────  web_app               ◀──"Echo: ..."── socket_server
```

| ส่วนประกอบ | ไฟล์ | หน้าที่ |
|---|---|---|
| Web App | `app.py` | แสดงฟอร์ม รับข้อความด้วย POST ส่งต่อไปยัง Socket Server และแสดงคำตอบพร้อมประวัติ 10 ข้อความล่าสุด |
| Socket Server | `socket_server.py` | เปิดพอร์ต `12345` รับข้อความแล้วตอบกลับเป็น `Echo: <ข้อความ>` |
| Container | `docker-compose.yml` | สร้าง 2 container: `web_app` และ `socket_server` |

### ขั้นตอนการเริ่มทำงาน (How to run)
1. เปิด Terminal และเข้าไปที่โฟลเดอร์แบบฝึกหัดที่ 2:
   ```bash
   cd exercise-2
   ```
2. สร้าง Image และรัน Container ทั้งหมด:
   ```bash
   docker compose up --build
   ```
   รอจนเห็นข้อความ `Socket server is running and waiting for connections...`
3. เปิดเว็บเบราว์เซอร์ไปที่ **http://localhost:5000**
4. กรอกข้อความในฟอร์มแล้วกดปุ่ม **ส่งข้อความ** (หรือกด `Ctrl + Enter`)
5. ดู log ของแต่ละ container ได้ด้วยคำสั่ง:
   ```bash
   docker compose logs web_app
   docker compose logs socket_server
   ```

### ผลลัพธ์การทำงาน
**หน้าเว็บ**
```
Message sent:          hello from Flask
Response from server:  Echo: hello from Flask
```
**Socket Server**
```
socket_server  | Socket server is running and waiting for connections...
socket_server  | Connection from ('172.21.0.3', 48752)
socket_server  | Received message: hello from Flask
```

<!-- ใส่ภาพหน้าจอ เช่น ![Exercise 2](screenshots/exercise2.png) -->

### สิ่งที่ปรับปรุงจากโค้ดตัวอย่าง
* ออกแบบหน้าเว็บใหม่ให้สวยและอ่านง่าย แสดงผลลัพธ์ในหน้าเดียวกับฟอร์ม พร้อมประวัติข้อความล่าสุด
* ใช้ `render_template_string` ของ Flask ซึ่ง escape ข้อความอัตโนมัติ ป้องกันการแทรก HTML/สคริปต์ (XSS)
* ถ้าเชื่อมต่อ Socket Server ไม่ได้ หน้าเว็บจะแสดงข้อความ error สีแดง แทนการขึ้น 500 Internal Server Error
* ตั้ง timeout 5 วินาที และใช้ `depends_on` ให้ `web_app` เริ่มหลัง `socket_server`

### ปิดการทำงาน
```bash
docker compose down
```

---

## ⚠️ ปัญหาที่พบและวิธีแก้

| ปัญหา | สาเหตุ | วิธีแก้ |
|---|---|---|
| `failed to read dockerfile: open Dockerfile.client: no such file or directory` และ `transferring dockerfile: 2B` | ไฟล์ Dockerfile ว่าง/ยังไม่บันทึก หรือชื่อไฟล์ไม่ตรง (เช่นมี `.txt` ซ่อนอยู่) | ตรวจด้วย `Get-ChildItem` แล้วตั้งชื่อเป็น `Dockerfile.server` / `Dockerfile.client` และบันทึกเนื้อหาให้ครบ |
| `the attribute version is obsolete` | Docker Compose รุ่นใหม่ไม่ใช้ `version:` แล้ว | ลบบรรทัด `version:` ออก |
| `ConnectionRefusedError` ที่ Client | Client เริ่มก่อน Server เปิดพอร์ต | เพิ่มการเชื่อมต่อซ้ำ (retry) ใน `client.py` |
| ไม่เห็น log ของ Python | Python เก็บ output ไว้ใน buffer | รันด้วย `python -u` |

---

## 📚 สรุป
* Socket API ทำให้โปรแกรมสื่อสารกันผ่านเครือข่ายได้โดยตรงด้วย TCP ทั้งแบบโต้ตอบต่อเนื่อง (แบบฝึกหัดที่ 1) และแบบ request/response (แบบฝึกหัดที่ 2)
* Docker Compose สร้าง network ให้ container อัตโนมัติ ทำให้เรียกหากันด้วยชื่อ service (`server`, `socket_server`) แทน IP Address ได้
* การใช้ thread ทำให้ Server รองรับหลาย Client พร้อมกัน และให้ Client รับข้อความได้ในขณะที่รอผู้ใช้พิมพ์
