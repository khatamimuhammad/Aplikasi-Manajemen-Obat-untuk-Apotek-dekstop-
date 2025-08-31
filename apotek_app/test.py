import tkinter as tk

# Fungsi untuk membuat kotak rounded di canvas
def create_round_rectangle(canvas, x1, y1, x2, y2, radius=25, **kwargs):
    points = [
        x1 + radius, y1,
        x2 - radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1 + radius,
        x1, y1
    ]
    return canvas.create_polygon(points, **kwargs, smooth=True)

root = tk.Tk()
root.title("Rounded Border Card")
root.geometry("600x400")
root.configure(bg="white")

canvas = tk.Canvas(root, width=500, height=300, bg="white", highlightthickness=0)
canvas.pack(pady=40)

# Buat kotak dengan radius 6
create_round_rectangle(canvas, 10, 10, 490, 290, radius=6, fill="white", outline="#cccccc")

# Tambahkan frame di atas canvas
frame = tk.Frame(canvas, bg="white")
canvas.create_window(250, 150, window=frame)

tk.Label(frame, text="Username", bg="white").pack(pady=(10, 5))
tk.Entry(frame).pack(pady=5)

tk.Label(frame, text="Password", bg="white").pack(pady=(10, 5))
tk.Entry(frame, show="*").pack(pady=5)

tk.Button(frame, text="Login", bg="#008069", fg="white").pack(pady=20)

root.mainloop()
