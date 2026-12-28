"""Remote Desktop server: streams the host screen to connected viewers."""
import io
import socket
import struct
import threading

from PIL import ImageGrab


HOST = "0.0.0.0"
PORT = 5000
JPEG_QUALITY = 70


def stream_screen(conn, addr):
    print(f"[+] Client connected: {addr}")
    try:
        while True:
            frame = ImageGrab.grab()
            buffer = io.BytesIO()
            frame.save(buffer, format="JPEG", quality=JPEG_QUALITY)
            data = buffer.getvalue()
            conn.sendall(struct.pack(">L", len(data)) + data)
    except (ConnectionError, OSError):
        pass
    finally:
        conn.close()
        print(f"[-] Client disconnected: {addr}")


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"[*] Remote Desktop server listening on {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=stream_screen, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()
