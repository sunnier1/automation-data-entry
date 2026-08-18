import pyautogui as pg
import time
import keyboard
import winsound

JUMLAH_DATA = 160
DELAY = 0.3

# =====================
# KOORDINAT
# =====================
BACK_X = 2119
BACK_Y = 1580

CEK_X = 2217
CEK_Y = 1557

NIK_BOX_X = 2129
NIK_BOX_Y = 917

SLIDER_X = 1894
SLIDER_Y = 1354

POPUP_X = 2150
POPUP_Y = 1271
POPUP_COLOR = (98, 122, 46)


# Tombol LOGIN (ubah sesuai posisi)
LOGIN_BTN_X = 2040
LOGIN_BTN_Y = 1084

# =====================
# WARNA PATOKAN
# ambil pakai print(pg.pixel(x,y))
# =====================
CEK_COLOR = (98, 122, 46)
BACK_COLOR = (236, 240, 226)
LOGIN_COLOR = (98, 122, 46)


# =====================
# FUNGSI TUNGGU WARNA
# =====================
def warna_mirip(c1, c2, toleransi=10):
    return all(abs(a - b) <= toleransi for a, b in zip(c1, c2))


def tunggu_warna(x, y, warna, msg):
    print(f"Menunggu {msg} ...")
    while True:
        current = pg.pixel(x, y)
        if warna_mirip(current, warna):
            break
        time.sleep(0.3)


# =====================
# CEK POP UP CHOICES
# =====================
def popup_muncul():
    current = pg.pixel(POPUP_X, POPUP_Y)
    return warna_mirip(current, POPUP_COLOR)

# =====================
# CEK LOGIN OTOMATIS
# =====================
def cek_login():
    if warna_mirip(pg.pixel(LOGIN_BTN_X, LOGIN_BTN_Y), LOGIN_COLOR):
        print("⚠️ Logout terdeteksi → login ulang")

        pg.click(LOGIN_BTN_X, LOGIN_BTN_Y)
        time.sleep(3)  # tunggu halaman balik

        return True

    return False

print("Bot mulai dalam 3 detik...")
time.sleep(3)

for i in range(JUMLAH_DATA):
    print(f"\nMemproses data ke-{i+1}")


    # =====================
    # EXCEL
    # =====================
    pg.hotkey('ctrl', 'b')
    time.sleep(DELAY)

    pg.hotkey('ctrl', 'c')
    time.sleep(DELAY)

    pg.press('down')
    time.sleep(DELAY)

    # =====================
    # PINDAH BROWSER
    # =====================
    cek_login()
    
    pg.hotkey('alt', 'tab')
    time.sleep(0.5)

    # =====================
    # PASTE NIK
    # =====================
    pg.press('tab')
    time.sleep(0.4)
    pg.press('enter')
    time.sleep(0.3)
    pg.rightClick(NIK_BOX_X, NIK_BOX_Y)
    time.sleep(0.2)
    pg.press('p')
    time.sleep(0.3)

    pg.press('tab')
    pg.press('enter')

    # =====================
    # CEK POPUP TAMBAHAN
    # =====================
    time.sleep(1)  # beri waktu kalau popup muncul

    if popup_muncul():
        print("📢 Popup terdeteksi → menjalankan klik tambahan")

        # contoh klik (ubah sesuai kebutuhan)
        pg.click(POPUP_X, POPUP_Y)
        time.sleep(0.5)

        # kalau ada tombol lain tambahkan lagi
        # pg.click(xxx, yyy)

    else:
        print("✅ Tidak ada popup → lanjut")

    # =====================
    # TUNGGU CEK PESANAN
    # =====================
    tunggu_warna(CEK_X, CEK_Y, CEK_COLOR, "tombol CEK PESANAN")
    pg.click(CEK_X, CEK_Y)

    time.sleep(0.5)

    pg.press('tab')
    pg.press('enter')

    # =====================
    # CAPTCHA
    # =====================
    print("🧩 Selesaikan CAPTCHA → bot akan lanjut otomatis")
    winsound.Beep(1500, 700)

    pg.moveTo(SLIDER_X, SLIDER_Y)

    # tunggu sampai tombol BACK muncul = tanda sukses
    tunggu_warna(BACK_X, BACK_Y, BACK_COLOR, "captcha selesai / tombol BACK")

    # =====================
    # TUNGGU BACK
    # =====================
    tunggu_warna(BACK_X, BACK_Y, BACK_COLOR, "tombol BACK")
    pg.click(BACK_X, BACK_Y)

    time.sleep(0.5)

    # =====================
    # BALIK EXCEL
    # =====================
    pg.hotkey('alt', 'tab')
    time.sleep(0.5)


print("✅ Completed and Finish!")
