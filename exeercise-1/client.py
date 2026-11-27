import os
import socket
import threading
import time

# กำหนดค่าการเชื่อมต่อ
SERVER_HOST = os.environ.get('SERVER_HOST', 'server')  # ชื่อ service ของ server ใน Docker Compose
SERVER_PORT = int(os.environ.get('SERVER_PORT', 65432))


def receive_messages(client):
    while True:
        try:
            msg = client.recv(1024).decode('utf-8')
            if not msg:
                print("\nServer closed the connection.")
                break
            print(f"\nReceived: {msg}")
            print("Enter message: ", end="", flush=True)
        except Exception:
            print("\nDisconnected from server.")
            break


def start_client():
    # รอจนกว่า server จะพร้อม
    while True:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            client.connect((SERVER_HOST, SERVER_PORT))
            break
        except (ConnectionRefusedError, socket.gaierror, OSError):
            client.close()
            print("Waiting for server...")
            time.sleep(1)

    print(f"Connected to server {SERVER_HOST}:{SERVER_PORT}")
    threading.Thread(target=receive_messages, args=(client,), daemon=True).start()

    while True:
        try:
            msg = input("Enter message: ")
        except (EOFError, KeyboardInterrupt):
            break
        if not msg:
            continue
        try:
            client.send(msg.encode('utf-8'))
        except Exception:
            print("Error sending message.")
            break

    client.close()


if __name__ == "__main__":
    start_client()