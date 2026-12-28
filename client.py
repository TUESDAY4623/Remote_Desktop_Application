"""Remote Desktop viewer: connects to the host and displays the live stream."""
import io
import socket
import struct
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog

from PIL import Image, ImageTk


PORT = 5000
PAYLOAD_SIZE = struct.calcsize(">L")


class RemoteViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Remote Desktop Viewer")
        self.root.geometry("1024x768")
        self.canvas = tk.Canvas(root, bg="black")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.client = None
        self.running = False

        ip = simpledialog.askstring("Connect to host", "Server IP address:", initialvalue="127.0.0.1")
        if not ip:
            root.destroy()
            return
        self.connect(ip)

    def connect(self, ip):
        try:
            self.client = socket.create_connection((ip, PORT), timeout=5)
            self.running = True
            threading.Thread(target=self.receive_frames, daemon=True).start()
        except OSError as exc:
            messagebox.showerror("Connection error", f"Could not reach {ip}:{PORT}\n{exc}")
            self.root.destroy()

    def receive_frames(self):
        data = bytearray()
        try:
            while self.running:
                while len(data) < PAYLOAD_SIZE:
                    packet = self.client.recv(4096)
                    if not packet:
                        return
                    data.extend(packet)
                size = struct.unpack(">L", data[:PAYLOAD_SIZE])[0]
                data = data[PAYLOAD_SIZE:]
                while len(data) < size:
                    data.extend(self.client.recv(4096))
                frame = data[:size]
                data = data[size:]
                image = Image.open(io.BytesIO(frame))
                self.photo = ImageTk.PhotoImage(image)
                self.canvas.create_image(0, 0, image=self.photo, anchor=tk.NW)
        except OSError:
            pass
        finally:
            if self.client:
                self.client.close()


if __name__ == "__main__":
    root = tk.Tk()
    RemoteViewer(root)
    root.mainloop()
