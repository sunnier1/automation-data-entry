import pyautogui as pg
import time
import winsound

JUMLAH_DATA = 200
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

POPUP_X = 2147
POPUP_Y = 1253
POPUP_COLOR = (98, 122, 46)

# =====================
# STUCK PAGE DETECTION
# =====================
STUCK_X = 2685      
STUCK_Y = 430
STUCK_XX = 2515
STUCK_YY = 756      
STUCK_COLOR = (249, 239, 202) 

# Tombol LOGIN
LOGIN_BTN_X = 2040
LOGIN_BTN_Y = 1084
# =====================
# WARNA PATOKAN
WebX = 990
WebY = 745

# =====================
# WARNA PATOKAN
# =====================
CEK_COLOR = (98, 122, 46)
BACK_COLOR = (236, 240, 226)
LOGIN_COLOR = (98, 122, 46)
WebCopy = (73, 126, 211)


# =====================
# FUNGSI UTILITAS
# =====================
def warna_mirip(c1, c2, toleransi=10):
    return all(abs(a - b) <= toleransi for a, b in zip(c1, c2))


def cek_login():
    if warna_mirip(pg.pixel(LOGIN_BTN_X, LOGIN_BTN_Y), LOGIN_COLOR):
        print("⚠️ Logout terdeteksi → login ulang")
        pg.click(LOGIN_BTN_X, LOGIN_BTN_Y)
        time.sleep(3)
        return True
    return False


def tunggu_warna(x, y, warna, msg):
    print(f"Menunggu {msg} ...")
    while True:

        # jika logout saat menunggu
        if cek_login():
            return "LOGIN"

        current = pg.pixel(x, y)
        if warna_mirip(current, warna):
            return "OK"

        time.sleep(0.3)


def stuck_page_terdeteksi():
    current = pg.pixel(STUCK_XX, STUCK_YY)
    return warna_mirip(current, STUCK_COLOR)


def popup_muncul():
    current = pg.pixel(POPUP_X, POPUP_Y)
    return warna_mirip(current, POPUP_COLOR)


# =====================
# START BOT
# =====================
print("Bot mulai dalam 3 detik...")
time.sleep(3)

for i in range(JUMLAH_DATA):

    print(f"\nMemproses data ke-{i+1}")

    # =====================
    # 1️⃣ COPY DARI WEB (HANYA SEKALI)
    # =====================
    pg.click(WebX, WebY)  # klik di luar untuk pastikan fokus
    time.sleep(0.2)

    # =====================
    # 2️⃣ PROSES WEB (BOLEH DIULANG JIKA LOGOUT)
    # =====================
    ulang = True
    pertama_kali = True

    while ulang:
        ulang = False

        # hanya pindah ke browser pertama kali saja
        if pertama_kali:
            pg.hotkey('alt', 'tab')
            time.sleep(0.5)
            pertama_kali = False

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

        if cek_login():
            ulang = True
            continue

        # =====================
        # POPUP (VERSI LEBIH STABIL)
        # =====================
        print("🔎 Mengecek popup...")

        popup_terdeteksi = False
        start_time = time.time()

        while time.time() - start_time < 0.5:  # cek selama 3 detik
            if popup_muncul():
                popup_terdeteksi = True
                break
            time.sleep(0.2)

        if popup_terdeteksi:
            print("📢 Popup terdeteksi → klik tambahan")
            pg.click(POPUP_X, POPUP_Y)
            time.sleep(0.6)
        else:
            print("✅ Tidak ada popup")

        # =====================
        # STUCK PAGE (LEBIH STABIL)
        # =====================
        print("🔎 Mengecek stuck page...")

        stuck_terdeteksi = False
        start_time = time.time()

        while time.time() - start_time < 0.8:  # cek selama 4 detik
            if stuck_page_terdeteksi():
                stuck_terdeteksi = True
                break
            time.sleep(0.3)

        if stuck_terdeteksi:
            print("⚠️ Stuck page → klik & ulang browser")

            pg.click(STUCK_X, STUCK_Y)
            time.sleep(1)

            break
        else:
            print("✅ Tidak stuck")

        # =====================
        # TUNGGU CEK PESANAN
        # =====================
        if cek_login():
            ulang = True
            continue

        hasil = tunggu_warna(CEK_X, CEK_Y, CEK_COLOR, "tombol CEK PESANAN")

        if hasil == "LOGIN":
            ulang = True
            continue

        pg.click(CEK_X, CEK_Y)
        time.sleep(0.5)

        pg.press('tab')
        pg.press('enter')

        # =====================
        # CAPTCHA
        # =====================
        print("🧩 Selesaikan CAPTCHA → bot lanjut otomatis")
        winsound.Beep(1500, 700)

        pg.moveTo(SLIDER_X, SLIDER_Y)

        hasil = tunggu_warna(BACK_X, BACK_Y, BACK_COLOR, "captcha selesai")

        if hasil == "LOGIN":
            ulang = True
            continue

        # =====================
        # BACK
        # =====================
        pg.click(BACK_X, BACK_Y)
        time.sleep(0.5)

    # =====================
    # BALIK KE WEB
    # =====================
    pg.hotkey('alt', 'tab')
    time.sleep(0.5)
    
    pg.click(1248, 446)
    time.sleep(0.3)
    
    pg.click(2055, 1579)
    time.sleep(0.3)
    

print("✅ Completed and Finish!")
