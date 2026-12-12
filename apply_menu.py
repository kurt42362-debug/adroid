from pathlib import Path

source = Path("TACO_Android/main.py")
replacement = Path("menu_method.txt").read_text(encoding="utf-8")
text = source.read_text(encoding="utf-8")
start_marker = "    def open_menu(self):\n"
end_marker = "    def open_about(self):\n"
if text.count(start_marker) != 1 or text.count(end_marker) != 1:
    raise SystemExit("Menü fonksiyonu işaretleri bulunamadı veya birden fazla.")
start = text.index(start_marker)
end = text.index(end_marker, start)
source.write_text(text[:start] + replacement + "\n" + text[end:], encoding="utf-8")
print("TACO menüsü güncellendi.")
