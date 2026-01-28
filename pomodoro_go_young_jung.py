import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os
import time
import threading

# ================= CONFIG =================
POMODORO_MINUTES = 25
SHORT_BREAK_MINUTES = 5
LONG_BREAK_MINUTES = 15
IMAGES_FOLDER = "images"
# =========================================


class PomodoroApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pomodoro - Go Young Jung Edition")
        self.geometry("500x600")
        self.resizable(False, False)
        self.configure(bg="#222831")

        self.is_running = False
        self.timer_thread = None
        self.image_index = 0

        self.image_files = self.load_images()
        self.create_widgets()
        self.reset_timer()

    # ---------- IMAGE ----------
    def load_images(self):
        if not os.path.exists(IMAGES_FOLDER):
            os.makedirs(IMAGES_FOLDER)
        return [
            os.path.join(IMAGES_FOLDER, f)
            for f in os.listdir(IMAGES_FOLDER)
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".jfif", ".webp"))
        ]

    def next_image(self):
        if not self.image_files:
            return
        self.image_index = (self.image_index + 1) % len(self.image_files)
        self.set_background()

    def set_background(self):
        try:
            img = Image.open(self.image_files[self.image_index]).convert("RGBA")
            img = img.resize((500, 600), Image.LANCZOS)

            # OPACITY 10%
            alpha = img.split()[3]
            alpha = alpha.point(lambda p: int(p * 0.1))
            img.putalpha(alpha)

            self.bg_image = ImageTk.PhotoImage(img)
            self.bg_label.config(image=self.bg_image)
            self.bg_label.image = self.bg_image
        except Exception as e:
            print("Background error:", e)

    # ---------- UI ----------
    def create_widgets(self):
        # BACKGROUND
        self.bg_label = tk.Label(self, bd=0)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        if self.image_files:
            self.set_background()

        # OVERLAY
        overlay = tk.Frame(self, bg="#222831")
        overlay.place(relwidth=1, relheight=1)

        # MODE BUTTONS
        self.mode_var = tk.StringVar(value="pomodoro")
        mode_frame = tk.Frame(overlay, bg="#222831")
        mode_frame.pack(pady=40)

        self.create_mode_btn(mode_frame, "Pomodoro", "pomodoro", 0)
        self.create_mode_btn(mode_frame, "Short Break", "short", 1)
        self.create_mode_btn(mode_frame, "Long Break", "long", 2)

        # TIMER
        self.timer_label = tk.Label(
            overlay,
            text="25:00",
            font=("Segoe UI", 64, "bold"),
            fg="white",
            bg="#000000"
        )
        self.timer_label.pack(pady=20)

        # BUTTONS
        btn_frame = tk.Frame(overlay, bg="#222831")
        btn_frame.pack(pady=20)

        self.start_btn = tk.Button(
            btn_frame, text="START",
            font=("Segoe UI", 16, "bold"),
            bg="white", fg="#222831",
            command=self.start_timer, padx=30
        )
        self.start_btn.grid(row=0, column=0, padx=10)

        self.reset_btn = tk.Button(
            btn_frame, text="⟳",
            font=("Segoe UI", 16),
            bg="#000000", fg="white",
            command=self.reset_timer, padx=15
        )
        self.reset_btn.grid(row=0, column=1)

    def create_mode_btn(self, parent, text, value, col):
        tk.Radiobutton(
            parent, text=text,
            value=value, variable=self.mode_var,
            indicatoron=0,
            width=12, pady=6,
            font=("Segoe UI", 12, "bold"),
            bg="#393e46", fg="white",
            selectcolor="#00adb5",
            command=self.reset_timer
        ).grid(row=0, column=col, padx=5)

    # ---------- TIMER ----------
    def reset_timer(self):
        self.is_running = False
        mode = self.mode_var.get()
        minutes = {
            "pomodoro": POMODORO_MINUTES,
            "short": SHORT_BREAK_MINUTES,
            "long": LONG_BREAK_MINUTES
        }.get(mode, 25)

        self.timer_label.config(text=f"{minutes:02d}:00")

    def start_timer(self):
        if self.is_running:
            return

        mode = self.mode_var.get()
        seconds = {
            "pomodoro": POMODORO_MINUTES * 60,
            "short": SHORT_BREAK_MINUTES * 60,
            "long": LONG_BREAK_MINUTES * 60
        }.get(mode, 1500)

        self.is_running = True
        self.timer_thread = threading.Thread(
            target=self.run_timer, args=(seconds,)
        )
        self.timer_thread.start()

    def run_timer(self, seconds):
        while seconds >= 0 and self.is_running:
            mins, secs = divmod(seconds, 60)
            self.timer_label.config(text=f"{mins:02d}:{secs:02d}")
            self.update()
            time.sleep(1)
            seconds -= 1

        if self.is_running:
            self.next_image()
        self.is_running = False


# ---------- RUN ----------
if __name__ == "__main__":
    app = PomodoroApp()
    app.mainloop()
