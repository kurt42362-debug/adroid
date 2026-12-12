from pathlib import Path

root = Path("TACO_Android")
source = root / "main.py"
text = source.read_text(encoding="utf-8")
method = Path("menu_method.txt").read_text(encoding="utf-8").rstrip() + "\n\n"

replacements = [
    (
        "from kivy.properties import BooleanProperty, ListProperty, StringProperty",
        "from kivy.properties import BooleanProperty, ListProperty, NumericProperty, StringProperty",
    ),
    (
        "from kivy.uix.boxlayout import BoxLayout\n",
        "from kivy.uix.boxlayout import BoxLayout\nfrom kivy.uix.behaviors import ButtonBehavior\nfrom kivy.uix.floatlayout import FloatLayout\n",
    ),
    ("    radius = 16\n", "    radius = NumericProperty(16)\n"),
    (
        "        self.bind(pos=self._sync, size=self._sync, bg_color=self._set_color)\n",
        "        self.bind(pos=self._sync, size=self._sync, bg_color=self._set_color, radius=self._set_radius)\n",
    ),
    (
        "    def _set_color(self, *_):\n        self._color.rgba = self.bg_color\n",
        "    def _set_color(self, *_):\n        self._color.rgba = self.bg_color\n    def _set_radius(self, *_):\n        self._rect.radius = [dp(self.radius)]\n",
    ),
]
for old, new in replacements:
    count = text.count(old)
    if count == 0 and new in text:
        continue
    if count != 1:
        raise SystemExit(f"Kaynak parçası beklenen sayıda bulunamadı ({count}): {old!r}")
    text = text.replace(old, new, 1)

widget_class = r'''class DrawerItem(ButtonBehavior, BoxLayout):
    """Tam satır tıklanabilir, ikonlu ve açıklamalı mobil menü öğesi."""
    def __init__(self, icon, title, subtitle, theme, callback=None,
                 variant="normal", compact=False, **kwargs):
        height = dp(54 if compact else 66)
        super().__init__(orientation="horizontal", size_hint_y=None, height=height,
                         padding=[dp(10), dp(6)], spacing=dp(11), **kwargs)
        if variant == "primary":
            bg = [*theme["accent"][:3], 0.17]
            icon_bg = [*theme["accent"][:3], 0.24]
            icon_color = theme["accent"]
        elif variant == "danger":
            bg = [*theme["danger"][:3], 0.13]
            icon_bg = [*theme["danger"][:3], 0.20]
            icon_color = theme["danger"]
        else:
            bg = theme["panel2"]
            icon_bg = theme["panel"]
            icon_color = theme["muted"]

        with self.canvas.before:
            Color(*bg)
            self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(15)])
        self.bind(pos=self._sync_bg, size=self._sync_bg)

        icon_box = RoundedPanel(orientation="vertical", size_hint=(None, None),
                                size=(dp(40), dp(40)), padding=0,
                                bg_color=icon_bg, radius=12)
        icon_box.add_widget(Label(text=icon, color=icon_color,
                                  font_size="18sp", halign="center", valign="middle"))
        self.add_widget(icon_box)

        text_box = BoxLayout(orientation="vertical", spacing=dp(1))
        title_label = Label(text=title, color=theme["text"], font_size="13sp",
                            bold=True, halign="left", valign="bottom",
                            size_hint_y=None, height=dp(21), shorten=True)
        title_label.bind(size=lambda obj, size: setattr(obj, "text_size", (size[0], None)))
        text_box.add_widget(title_label)
        if subtitle:
            sub = Label(text=subtitle, color=theme["muted"], font_size="10sp",
                        halign="left", valign="top", size_hint_y=None,
                        height=dp(16), shorten=True)
            sub.bind(size=lambda obj, size: setattr(obj, "text_size", (size[0], None)))
            text_box.add_widget(sub)
        self.add_widget(text_box)
        self.add_widget(Label(text="›", color=theme["muted"], font_size="22sp",
                              size_hint_x=None, width=dp(16)))
        if callback:
            self.bind(on_release=lambda *_: callback())

    def _sync_bg(self, *_):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size
'''

if "class DrawerItem(" not in text:
    marker = "class TacoButton(Button):\n"
    if text.count(marker) != 1:
        raise SystemExit("DrawerItem ekleme noktası bulunamadı.")
    text = text.replace(marker, widget_class + "\n\n" + marker, 1)

start_marker = "    def open_menu(self):\n"
end_marker = "    def open_about(self):\n"
if text.count(start_marker) != 1 or text.count(end_marker) != 1:
    raise SystemExit("Menü fonksiyon sınırları bulunamadı.")
start = text.index(start_marker)
end = text.index(end_marker, start)
text = text[:start] + method + text[end:]

source.write_text(text, encoding="utf-8")
print("TACO menüsü güncellendi.")
