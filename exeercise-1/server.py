import socket
import threading

# กำหนดค่าการเชื่อมต่อ
HOST = '0.0.0.0'
PORT = 65432

clients = []
clients_lock = threading.Lock()


def handle_client(conn, addr):
    print(f"Client {addr} connected.")
    while True:
        try:
            msg = conn.recv(1024).decode('utf-8')
            if not msg:
                break
            print(f"Message from {addr}: {msg}")
            broadcast(f"[{addr[0]}:{addr[1]}] {msg}", conn)
        except Exception:
            break
    print(f"Client {addr} disconnected.")
    with clients_lock:
        if conn in clients:
            clients.remove(conn)
    conn.close()


def broadcast(message, sender_conn):
    with clients_lock:
        for client in clients:
            if client != sender_conn:
                try:
                    client.send(message.encode('utf-8'))
                except Exception:
                    pass


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"Server started on {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        with clients_lock:
            clients.append(conn)
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    start_server()