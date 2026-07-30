"""
Modern Login System + Store Screen (Tkinter) - Phone-sized version
Passwords are hashed (PBKDF2 + salt) - never stored in plain text
"""

import hashlib
import os
import tkinter as tk
from tkinter import messagebox

# In-memory "database": {username: (salt, password_hash)}
users_db = {}

# ---- Color palette (shared across screens) ----
BG_COLOR = "#1e1e2e"
CARD_COLOR = "#2a2a3d"
ACCENT_COLOR = "#7c5cff"
ACCENT_HOVER = "#6a4ce0"
TEXT_COLOR = "#f5f5f7"
SUBTEXT_COLOR = "#9a9ab0"
ENTRY_BG = "#34344a"
ERROR_COLOR = "#ff6b6b"
SUCCESS_COLOR = "#51cf66"
PRODUCT_CARD_COLOR = "#252538"

# ---- Sample product data: (name, price, emoji, accent color) ----
PRODUCTS = [
    ("Wireless Headphones", 79.99, "🎧", "#7c5cff"),
    ("Smart Watch", 129.99, "⌚", "#4dabf7"),
    ("Mechanical Keyboard", 59.99, "⌨️", "#ff922b"),
    ("Bluetooth Speaker", 39.99, "🔊", "#51cf66"),
    ("Wireless Mouse", 24.99, "🖱️", "#ff6b6b"),
    ("Laptop Stand", 19.99, "💻", "#fcc419"),
]


def hash_password(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
    if salt is None:
        salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return salt, pwd_hash


def register_user(username: str, password: str) -> tuple[bool, str]:
    if not username or not password:
        return False, "Please fill in all fields"
    if len(password) < 4:
        return False, "Password must be at least 4 characters"
    if username in users_db:
        return False, "Username already exists"
    salt, pwd_hash = hash_password(password)
    users_db[username] = (salt, pwd_hash)
    return True, f"Account created for '{username}'"


def login_user(username: str, password: str) -> tuple[bool, str]:
    if username not in users_db:
        return False, "Invalid username or password"
    salt, stored_hash = users_db[username]
    _, attempt_hash = hash_password(password, salt)
    if attempt_hash == stored_hash:
        return True, f"Welcome back, {username}!"
    return False, "Invalid username or password"


class RoundedButton(tk.Canvas):
    """A flat, modern-looking button with hover effect."""

    def __init__(self, parent, text, command, bg=ACCENT_COLOR, hover=ACCENT_HOVER,
                 fg=TEXT_COLOR, width=220, height=44, font=("Segoe UI", 11, "bold")):
        super().__init__(parent, width=width, height=height, bg=parent["bg"],
                          highlightthickness=0)
        self.command = command
        self.bg_color = bg
        self.hover_color = hover

        self.rect = self.create_rectangle(0, 0, width, height, fill=bg, outline="")
        self.create_text(width / 2, height / 2, text=text, fill=fg, font=font)

        self.bind("<Button-1>", lambda e: self.command())
        self.bind("<Enter>", lambda e: self.itemconfig(self.rect, fill=self.hover_color))
        self.bind("<Leave>", lambda e: self.itemconfig(self.rect, fill=self.bg_color))


class App:
    """Main application controller that swaps between screens."""

    # Phone-friendly window size
    WINDOW_WIDTH = 380
    WINDOW_HEIGHT = 680

    def __init__(self, root):
        self.root = root
        self.root.title("MyStore")
        self.root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self.root.configure(bg=BG_COLOR)

        self.current_user = None
        self.cart = {}  # {product_name: quantity}

        self.container = tk.Frame(root, bg=BG_COLOR)
        self.container.pack(expand=True, fill="both")

        self.show_login_screen()

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # ---------------- LOGIN SCREEN ----------------
    def show_login_screen(self):
        self.clear_container()

        outer = tk.Frame(self.container, bg=BG_COLOR)
        outer.pack(expand=True, fill="both", padx=20, pady=20)

        card = tk.Frame(outer, bg=CARD_COLOR)
        card.pack(expand=True, fill="both")

        tk.Label(card, text="Welcome", font=("Segoe UI", 20, "bold"),
                 bg=CARD_COLOR, fg=TEXT_COLOR).pack(pady=(35, 5))
        tk.Label(card, text="Sign in to your account", font=("Segoe UI", 10),
                 bg=CARD_COLOR, fg=SUBTEXT_COLOR).pack(pady=(0, 25))

        self.username_entry = self._add_field(card, "Username")
        self.password_entry = self._add_field(card, "Password", show="*")

        self.status_var = tk.StringVar()
        self.status_label = tk.Label(card, textvariable=self.status_var, font=("Segoe UI", 9),
                                      bg=CARD_COLOR, fg=ERROR_COLOR, wraplength=280)
        self.status_label.pack(pady=(5, 10))

        btn_frame = tk.Frame(card, bg=CARD_COLOR)
        btn_frame.pack(pady=10)

        RoundedButton(btn_frame, "Log In", self.handle_login, width=200).pack(pady=6)
        RoundedButton(btn_frame, "Create Account", self.handle_register,
                      bg=ENTRY_BG, hover="#3f3f5a", width=200).pack(pady=6)

        self.username_entry.bind("<Return>", lambda e: self.handle_login())
        self.password_entry.bind("<Return>", lambda e: self.handle_login())

    def _add_field(self, parent, placeholder, show=None):
        frame = tk.Frame(parent, bg=CARD_COLOR)
        frame.pack(pady=6)
        tk.Label(frame, text=placeholder, font=("Segoe UI", 9), bg=CARD_COLOR,
                 fg=SUBTEXT_COLOR, anchor="w").pack(fill="x")
        entry = tk.Entry(frame, font=("Segoe UI", 12), bg=ENTRY_BG, fg=TEXT_COLOR,
                          insertbackground=TEXT_COLOR, relief="flat", width=22,
                          show=show if show else "")
        entry.pack(ipady=7, pady=(4, 0))
        return entry

    def set_status(self, message, success=False):
        self.status_var.set(message)
        self.status_label.config(fg=SUCCESS_COLOR if success else ERROR_COLOR)

    def handle_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        ok, message = login_user(username, password)
        self.set_status(message, success=ok)
        if ok:
            self.current_user = username
            self.root.after(400, self.show_store_screen)

    def handle_register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        ok, message = register_user(username, password)
        self.set_status(message, success=ok)

    # ---------------- STORE SCREEN ----------------
    def show_store_screen(self):
        self.clear_container()
        self.cart = {}

        # ---- Top bar ----
        topbar = tk.Frame(self.container, bg=CARD_COLOR, height=60)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        tk.Label(topbar, text="🛍 MyStore", font=("Segoe UI", 14, "bold"),
                 bg=CARD_COLOR, fg=TEXT_COLOR).pack(side="left", padx=12)

        self.cart_count_var = tk.StringVar(value="🛒 0")
        tk.Label(topbar, textvariable=self.cart_count_var, font=("Segoe UI", 11, "bold"),
                 bg=CARD_COLOR, fg=ACCENT_COLOR).pack(side="right", padx=(0, 8))

        RoundedButton(topbar, "Logout", self.show_login_screen,
                      bg=ENTRY_BG, hover="#3f3f5a", width=80, height=32,
                      font=("Segoe UI", 9, "bold")).pack(side="right", padx=8)

        # ---- Scrollable body (canvas + scrollbar for phone screens) ----
        canvas = tk.Canvas(self.container, bg=BG_COLOR, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.container, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=BG_COLOR)

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=self.WINDOW_WIDTH)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tk.Label(scroll_frame, text=f"Hi, {self.current_user} 👋", font=("Segoe UI", 12),
                 bg=BG_COLOR, fg=SUBTEXT_COLOR).pack(anchor="w", padx=16, pady=(14, 4))
        tk.Label(scroll_frame, text="Featured Products", font=("Segoe UI", 15, "bold"),
                 bg=BG_COLOR, fg=TEXT_COLOR, anchor="w").pack(fill="x", padx=16, pady=(0, 10))

        for name, price, emoji, color in PRODUCTS:
            card = self._build_product_card(scroll_frame, name, price, emoji, color)
            card.pack(fill="x", padx=16, pady=8)

    def _build_product_card(self, parent, name, price, emoji, color):
        card = tk.Frame(parent, bg=PRODUCT_CARD_COLOR)

        row = tk.Frame(card, bg=PRODUCT_CARD_COLOR)
        row.pack(fill="x", padx=12, pady=12)

        icon_box = tk.Frame(row, bg=color, width=60, height=60)
        icon_box.pack(side="left")
        icon_box.pack_propagate(False)
        tk.Label(icon_box, text=emoji, font=("Segoe UI", 24), bg=color).pack(expand=True)

        info = tk.Frame(row, bg=PRODUCT_CARD_COLOR)
        info.pack(side="left", fill="x", expand=True, padx=12)
        tk.Label(info, text=name, font=("Segoe UI", 11, "bold"), bg=PRODUCT_CARD_COLOR,
                 fg=TEXT_COLOR, anchor="w", wraplength=150, justify="left").pack(anchor="w")
        tk.Label(info, text=f"${price:.2f}", font=("Segoe UI", 11, "bold"),
                 bg=PRODUCT_CARD_COLOR, fg=ACCENT_COLOR, anchor="w").pack(anchor="w")

        RoundedButton(row, "Add", lambda n=name: self.add_to_cart(n),
                      bg=color, hover=color, width=60, height=36,
                      font=("Segoe UI", 9, "bold")).pack(side="right")

        return card

    def add_to_cart(self, product_name):
        self.cart[product_name] = self.cart.get(product_name, 0) + 1
        total_items = sum(self.cart.values())
        self.cart_count_var.set(f"🛒 {total_items}")


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
