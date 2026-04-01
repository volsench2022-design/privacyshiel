import threading
import time
import customtkinter as ctk
import keyboard
import pyautogui
from PIL import Image, ImageTk, ImageFilter

class PrivacyShield(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.title("Privacy Shield")
        self.geometry("400x200")

        self.blur_intensity = ctk.IntVar(value=15)
        self.hotkey = ctk.StringVar(value="ctrl+shift+x")
        self.overlay = None
        self.overlay_img = None
        self.service_active = False
        self.hotkey_id = None
        self.stop_event = threading.Event()

        # UI
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(self, text="Privacy Shield", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=10)
        ctk.CTkSlider(self, from_=1, to=50, variable=self.blur_intensity).pack(fill="x", padx=20)
        ctk.CTkEntry(self, textvariable=self.hotkey).pack(fill="x", padx=20, pady=10)
        ctk.CTkButton(self, text="Start Service", command=self.start_service).pack(pady=10)

    def start_service(self):
        if self.service_active:
            return
        self.service_active = True
        self.stop_event.clear()

        # Register hotkey
        self.hotkey_id = keyboard.add_hotkey(
            self.hotkey.get().lower(),
            lambda: self.after(0, self.stop_service)
        )

        # Show blur overlay
        self.show_overlay()

    def show_overlay(self):
        screen = pyautogui.screenshot()
        screen = screen.filter(ImageFilter.GaussianBlur(radius=self.blur_intensity.get()))
        self.overlay_img = ImageTk.PhotoImage(screen)

        self.overlay = ctk.CTkToplevel(self)
        self.overlay.overrideredirect(True)
        self.overlay.attributes("-topmost", True)
        self.overlay.geometry(f"{self.winfo_screenwidth()}x{self.winfo_screenheight()}+0+0")
        self.overlay.focus_force()  # ensure overlay grabs focus
        self.overlay.grab_set()     # block input to other windows

        label = ctk.CTkLabel(self.overlay, image=self.overlay_img, text="")
        label.pack(fill="both", expand=True)

        # Do NOT allow clicks to close overlay
        # Only hotkey can remove it

    def stop_service(self):
        # Only hotkey can trigger this
        if self.overlay and self.overlay.winfo_exists():
            self.overlay.destroy()
        self.overlay = None
        self.service_active = False

        if self.hotkey_id:
            keyboard.remove_hotkey(self.hotkey_id)
            self.hotkey_id = None

if __name__ == "__main__":
    app = PrivacyShield()
    app.mainloop()