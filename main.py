"""
Login System + Store Screen (Kivy) - for building an Android APK
Passwords are hashed (PBKDF2 + salt) - never stored in plain text
"""

import hashlib
import os

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.graphics import Color, Rectangle
from kivy.core.window import Window
from kivy.metrics import dp

# ---- In-memory "database": {username: (salt, password_hash)} ----
users_db = {}

# ---- Color palette (RGBA, 0-1 range) ----
BG_COLOR = (30 / 255, 30 / 255, 46 / 255, 1)
CARD_COLOR = (42 / 255, 42 / 255, 61 / 255, 1)
ACCENT_COLOR = (124 / 255, 92 / 255, 255 / 255, 1)
TEXT_COLOR = (0.96, 0.96, 0.97, 1)
SUBTEXT_COLOR = (0.60, 0.60, 0.69, 1)
ENTRY_BG = (52 / 255, 52 / 255, 74 / 255, 1)
ERROR_COLOR = (1, 0.42, 0.42, 1)
SUCCESS_COLOR = (0.32, 0.81, 0.40, 1)
PRODUCT_CARD_COLOR = (37 / 255, 37 / 255, 56 / 255, 1)

PRODUCTS = [
    ("Wireless Headphones", 79.99, "Headphones"),
    ("Smart Watch", 129.99, "Watch"),
    ("Mechanical Keyboard", 59.99, "Keyboard"),
    ("Bluetooth Speaker", 39.99, "Speaker"),
    ("Wireless Mouse", 24.99, "Mouse"),
    ("Laptop Stand", 19.99, "Stand"),
]

Window.clearcolor = BG_COLOR


def hash_password(password, salt=None):
    if salt is None:
        salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return salt, pwd_hash


def register_user(username, password):
    if not username or not password:
        return False, "Please fill in all fields"
    if len(password) < 4:
        return False, "Password must be at least 4 characters"
    if username in users_db:
        return False, "Username already exists"
    salt, pwd_hash = hash_password(password)
    users_db[username] = (salt, pwd_hash)
    return True, f"Account created for '{username}'"


def login_user(username, password):
    if username not in users_db:
        return False, "Invalid username or password"
    salt, stored_hash = users_db[username]
    _, attempt_hash = hash_password(password, salt)
    if attempt_hash == stored_hash:
        return True, f"Welcome back, {username}!"
    return False, "Invalid username or password"


class ColoredBox(BoxLayout):
    """A BoxLayout with a solid background color."""

    def __init__(self, bg=CARD_COLOR, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*bg)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = ColoredBox(bg=BG_COLOR, orientation="vertical", padding=dp(20))
        card = ColoredBox(bg=CARD_COLOR, orientation="vertical",
                           padding=dp(24), spacing=dp(10))

        card.add_widget(Label(text="Welcome", font_size=dp(26), bold=True,
                               color=TEXT_COLOR, size_hint_y=None, height=dp(50)))
        card.add_widget(Label(text="Sign in to your account", font_size=dp(13),
                               color=SUBTEXT_COLOR, size_hint_y=None, height=dp(30)))

        self.username_input = TextInput(
            hint_text="Username", multiline=False, size_hint_y=None, height=dp(46),
            background_color=ENTRY_BG, foreground_color=TEXT_COLOR,
            padding=[dp(12), dp(12), dp(12), dp(12)], cursor_color=ACCENT_COLOR)
        card.add_widget(self.username_input)

        self.password_input = TextInput(
            hint_text="Password", multiline=False, password=True,
            size_hint_y=None, height=dp(46), background_color=ENTRY_BG,
            foreground_color=TEXT_COLOR, padding=[dp(12), dp(12), dp(12), dp(12)],
            cursor_color=ACCENT_COLOR)
        card.add_widget(self.password_input)

        self.status_label = Label(text="", font_size=dp(12), color=ERROR_COLOR,
                                   size_hint_y=None, height=dp(30))
        card.add_widget(self.status_label)

        login_btn = Button(text="Log In", size_hint_y=None, height=dp(46),
                            background_normal="", background_color=ACCENT_COLOR,
                            color=TEXT_COLOR, bold=True)
        login_btn.bind(on_press=self.handle_login)
        card.add_widget(login_btn)

        register_btn = Button(text="Create Account", size_hint_y=None, height=dp(46),
                               background_normal="", background_color=ENTRY_BG,
                               color=TEXT_COLOR, bold=True)
        register_btn.bind(on_press=self.handle_register)
        card.add_widget(register_btn)

        card.add_widget(BoxLayout())  # spacer
        outer.add_widget(card)
        self.add_widget(outer)

    def set_status(self, message, success=False):
        self.status_label.text = message
        self.status_label.color = SUCCESS_COLOR if success else ERROR_COLOR

    def handle_login(self, instance):
        username = self.username_input.text.strip()
        password = self.password_input.text
        ok, message = login_user(username, password)
        self.set_status(message, success=ok)
        if ok:
            store_screen = self.manager.get_screen("store")
            store_screen.set_user(username)
            self.manager.transition = SlideTransition(direction="left")
            self.manager.current = "store"

    def handle_register(self, instance):
        username = self.username_input.text.strip()
        password = self.password_input.text
        ok, message = register_user(username, password)
        self.set_status(message, success=ok)


class ProductCard(ColoredBox):
    def __init__(self, name, price, icon_text, on_add, **kwargs):
        super().__init__(bg=PRODUCT_CARD_COLOR, orientation="horizontal",
                          size_hint_y=None, height=dp(84), padding=dp(10), spacing=dp(10),
                          **kwargs)

        icon_box = ColoredBox(bg=ACCENT_COLOR, size_hint_x=None, width=dp(64))
        icon_box.add_widget(Label(text=icon_text[:2].upper(), font_size=dp(18),
                                   bold=True, color=TEXT_COLOR))
        self.add_widget(icon_box)

        info = BoxLayout(orientation="vertical")
        info.add_widget(Label(text=name, font_size=dp(14), bold=True, color=TEXT_COLOR,
                               halign="left", valign="middle", text_size=(dp(160), None)))
        info.add_widget(Label(text=f"${price:.2f}", font_size=dp(13), bold=True,
                               color=ACCENT_COLOR, halign="left", valign="middle",
                               text_size=(dp(160), None)))
        self.add_widget(info)

        add_btn = Button(text="Add", size_hint_x=None, width=dp(64),
                          background_normal="", background_color=ACCENT_COLOR,
                          color=TEXT_COLOR, bold=True)
        add_btn.bind(on_press=lambda inst: on_add(name))
        self.add_widget(add_btn)


class StoreScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_user = ""
        self.cart = {}

        root = ColoredBox(bg=BG_COLOR, orientation="vertical")

        # Top bar
        topbar = ColoredBox(bg=CARD_COLOR, orientation="horizontal",
                             size_hint_y=None, height=dp(56), padding=dp(10), spacing=dp(8))
        topbar.add_widget(Label(text="MyStore", font_size=dp(16), bold=True,
                                 color=TEXT_COLOR, size_hint_x=0.4))
        self.cart_label = Label(text="Cart: 0", font_size=dp(13), bold=True,
                                 color=ACCENT_COLOR, size_hint_x=0.3)
        topbar.add_widget(self.cart_label)
        logout_btn = Button(text="Logout", size_hint_x=0.3,
                             background_normal="", background_color=ENTRY_BG,
                             color=TEXT_COLOR, bold=True)
        logout_btn.bind(on_press=self.handle_logout)
        topbar.add_widget(logout_btn)
        root.add_widget(topbar)

        # Greeting
        self.greeting_label = Label(text="", font_size=dp(13), color=SUBTEXT_COLOR,
                                     size_hint_y=None, height=dp(36))
        root.add_widget(self.greeting_label)

        # Scrollable product list
        scroll = ScrollView()
        self.product_list = GridLayout(cols=1, spacing=dp(10), padding=dp(16),
                                        size_hint_y=None)
        self.product_list.bind(minimum_height=self.product_list.setter("height"))

        for name, price, icon_text in PRODUCTS:
            self.product_list.add_widget(
                ProductCard(name, price, icon_text, self.add_to_cart)
            )

        scroll.add_widget(self.product_list)
        root.add_widget(scroll)

        self.add_widget(root)

    def set_user(self, username):
        self.current_user = username
        self.greeting_label.text = f"Hi, {username}"
        self.cart = {}
        self.cart_label.text = "Cart: 0"

    def add_to_cart(self, product_name):
        self.cart[product_name] = self.cart.get(product_name, 0) + 1
        total = sum(self.cart.values())
        self.cart_label.text = f"Cart: {total}"

    def handle_logout(self, instance):
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current = "login"


class StoreApp(App):
    def build(self):
        self.title = "MyStore"
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(StoreScreen(name="store"))
        return sm


if __name__ == "__main__":
    StoreApp().run()
