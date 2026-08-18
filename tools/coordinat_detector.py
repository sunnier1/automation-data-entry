#import pyautogui
#import time

#time.sleep(5)
#print(pyautogui.position())
# -----------------------
import pyautogui as pg
import time

print("Arahkan mouse ke tombol dalam 5 detik...")
time.sleep(2)

x, y = pg.position()
warna = pg.pixel(x, y)

print("Koordinat :", x, y)
print("Warna RGB :", warna)
# -----------------------
# print("\nMasukkan koordinat target untuk memindahkan mouse:")
# try:
#     target_x = 1831
#     target_y = 1159
#     print(f"Memindahkan mouse ke ({target_x}, {target_y})...")
#     pg.moveTo(target_x, target_y, duration=0.5)
#     print("Selesai.")
# except ValueError:
#     print("Masukkan angka valid untuk X dan Y.")
# except Exception as e:
#     print("Terjadi kesalahan:", e)

# import pyautogui as pg

# print("Hover over Top-Left corner and press Ctrl+C")
# try:
#     while True:
#         x, y = pg.position()
#         print(f"X: {x}, Y: {y}", end='\r')
# except KeyboardInterrupt:
#     print(f"\nTop-Left: {x}, {y}")

# Do the same for Bottom-Right. 
# Width = BottomRightX - TopLeftX
# Height = BottomRightY - TopLeftY
