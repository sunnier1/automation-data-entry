from turtle import delay

import pyautogui as pg
import time
from solver import solve_captcha
import winsound
import random
import numpy as np
import keyboard
import sys
import pyperclip
from datetime import datetime

DELAY = 0.3
MAX_CAPTCHA_RETRY = 5
SLIDER_OFFSET = 40  # initial guess
SCALE_X = 1.09
LEARNING_RATE = 0.35
# =====================
# KOORDINAT
# =====================
BACK_CLICK_X = 1872
BACK_CLICK_Y = 1571

BACK_X = 1722
BACK_Y = 1439

CLEAR_COPY_X =1248 #1226 
CLEAR_COPY_Y = 446 #352

TUTUP_X = 2128
TUTUP_Y = 1128

CEK_X = 2217
CEK_Y = 1557

NIK_BOX_X =2129  #1988
NIK_BOX_Y =917 #940 

SLIDER_X = 1894
SLIDER_Y = 1354

CAPTCHA_BOX_X = 1852 #Top-Left corner of CAPTCHA
CAPTCHA_BOX_Y = 807 #Top-Left corner of CAPTCHA
CAPTCHA_WIDTH = 616 #Width of CAPTCHA area (Bottom-Right_X - Top-Left_X)
CAPTCHA_HEIGHT = 456 #Height of CAPTCHA area (Bottom-Right_Y - Top-Left_Y)

POPUP_X = 2147 #BUTTON HIJAU
POPUP_Y = 1253 #BUTTON HIJAU
POPUP_COLOR = (98, 122, 46) # warna patokan pada BUTTON HIJAU untuk deteksi popup (sesuaikan dengan koordinat)

POPUP_STUCK_BLUE_X = 1831
POPUP_STUCK_BLUE_Y = 1345
POPUP_STUCK_BLUE_COLOR = (229, 242, 253)

STOP_X =  2127 
STOP_Y = 719
STOP_COLOR = (225, 148, 55)

WEB_ERROR_X = 2578
WEB_ERROR_Y = 621
WEB_ERROR_COLOR = (243, 213, 103)

WEB_ERROR_CLICK_X = 1762
WEB_ERROR_CLICK_Y = 1066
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

#======================
# Data meninggal
#======================
NIK_meninggal_X = 1800
NIK_meninggal_Y = 1085
nik_meninggal_color =  (228, 137, 74)
# Klik Tutup Jika Data Meninggal
TUTUP_MENINGGAL_X = 1594 #klik dimana saja 
TUTUP_MENINGGAL_Y = 286

scroll_down_X = 93
scroll_down_Y = 1613

hapus_data_X = 388
hapus_data_Y = 1503
hapus_data_color = (201, 197, 213)

confirm_hapus_X =912 #923
confirm_hapus_Y = 811 #730
confirm_hapus_color = (186, 65, 55)

scroll_up_X = 1339
scroll_up_Y = 1614
# =====================
# Web copy
# =====================
WebX =990  #983
WebY =745  #678

NIB_RED_X =  1880 
NIB_RED_Y = 632  
NIB_RED_COLOR = (157, 52, 36)

# =====================
# DROPDOWN TANGGAL LAHIR
# =====================

TANGGAL_DROPDOWN_X = 1574
TANGGAL_DROPDOWN_Y = 1390

BULAN_DROPDOWN_X = 2034
BULAN_DROPDOWN_Y = 1388

TAHUN_DROPDOWN_X = 2431
TAHUN_DROPDOWN_Y = 1395
# Jarak antar pilihan
ITEM_HEIGHT = 85
SCROLL_DELAY = 0.08
SCROLL_STEP = 1

BULAN_INDONESIA = {
    "01": "Januari",
    "02": "Februari",
    "03": "Maret",
    "04": "April",
    "05": "Mei",
    "06": "Juni",
    "07": "Juli",
    "08": "Agustus",
    "09": "September",
    "10": "Oktober",
    "11": "November",
    "12": "Desember"
}

UPDATE_SELANJUTNYA_X =   1922 
UPDATE_SELANJUTNYA_Y =  1000

GAGAL_MELAKUKAN_TRANSAKSI_X =  2177
GAGAL_MELAKUKAN_TRANSAKSI_Y =  817
WARNA_GAGAL_MELAKUKAN_TRANSAKSI = (213, 84, 66)

PELANGGA_TIDAK_TERDAFTAR_X =  2146
PELANGGA_TIDAK_TERDAFTAR_Y =  719   
PELANGGAN_TIDAK_TERDAFTAR_COLOR = (213, 84, 66)

# =====================
# WARNA PATOKAN
# =====================
CEK_COLOR = (98, 122, 46)
BACK_COLOR = (98, 122, 46)
LOGIN_COLOR = (98, 122, 46)
WebCopy = (73, 126, 211)

# =====================
# CAPTCHA STATUS CHECK (VERY IMPORTANT)
# =====================
# 👉 warna ini HARUS kamu ambil dari kondisi:
# - jika CAPTCHA BERHASIL (biasanya tombol berubah / hilang)
SUCCESS_X = 2111
SUCCESS_Y = 341
SUCCESS_COLOR = (166, 185, 87)  # ⚠️ ganti sesuai kondisi berhasil

# 👉 warna jika CAPTCHA masih muncul / gagal
FAIL_X = 2021
FAIL_Y = 948
FAIL_COLOR = (69, 70, 75)  # ⚠️ sesuaikan

# =====================
# HUMAN DRAG
# =====================
def ambil_data_dari_web():

    # =========================================
    # 1. COPY DATA DARI WEB
    # =========================================

    raw_data = copy_data_dari_web()

    if not raw_data:
        return None

    # =========================================
    # 2. PARSING NIK
    # =========================================

    data = parse_hasil_copy_web(raw_data)

    if not data:
        return None

    nik = data["nik"]

    # =========================================
    # 3. PREDIKSI TANGGAL LAHIR DARI NIK
    # =========================================

    tanggal_lahir = tanggal_lahir_dari_nik(nik)

    if not tanggal_lahir:
        print("❌ Tanggal lahir tidak dapat ditentukan")
        return None

    return {
        "nik": nik,
        "tanggal_lahir": tanggal_lahir,
        "raw": raw_data
    }
def copy_data_dari_web():
    """
    Klik tombol COPY pada web.
    
    Hasil copy diasumsikan berisi:
    NIK + Nama
    
    NIK kemudian digunakan untuk menghasilkan
    tanggal lahir.
    """

    print("📋 Mengambil data dari WEB...")

    # Bersihkan clipboard / hasil copy sebelumnya
    pg.click(CLEAR_COPY_X, CLEAR_COPY_Y)
    time.sleep(0.3)

    # Klik tombol COPY
    pg.click(WebX, WebY)
    time.sleep(0.5)

    # Ambil hasil clipboard
    try:
        data = pyperclip.paste().strip()
    except Exception as e:
        print(f"❌ Gagal membaca clipboard: {e}")
        return None

    if not data:
        print("❌ Clipboard kosong")
        return None

    print("==============================")
    print("📋 HASIL COPY WEB")
    print("==============================")
    print(data)
    print("==============================")

    return data
def parse_hasil_copy_web(text):
    """
    Mengambil NIK dari hasil copy web.

    Contoh:
    3276010508850001    BUDI SANTOSO
    """

    if not text:
        return None

    text = text.strip()

    # Cari semua angka
    angka = ''.join(filter(str.isdigit, text))

    # NIK harus 16 digit
    if len(angka) < 16:
        print("❌ Tidak ditemukan NIK 16 digit")
        print("Hasil copy:", text)
        return None

    # Ambil 16 digit pertama
    nik = angka[:16]

    if len(nik) != 16:
        print("❌ NIK tidak valid")
        return None

    print(f"🪪 NIK terdeteksi: {nik}")

    return {
        "nik": nik,
        "raw": text
    }
def tanggal_lahir_dari_nik(nik):
    """
    Mengambil tanggal lahir dari NIK 16 digit.

    Format NIK:
    PP KK CC DD MM YY NNNN

    Untuk perempuan:
    DD pada NIK = tanggal asli + 40

    Contoh:
    3276014508850001
    -> 45 08 85
    -> tanggal = 05-08-1985
    """

    if not nik:
        print("❌ NIK kosong")
        return None

    # Bersihkan karakter selain angka
    nik = ''.join(filter(str.isdigit, str(nik)))

    # NIK wajib 16 digit
    if len(nik) != 16:
        print(f"❌ NIK tidak valid: {nik}")
        print(f"   Jumlah digit: {len(nik)}")
        return None

    try:
        # Posisi:
        # index 6-7  = DD
        # index 8-9  = MM
        # index 10-11 = YY

        hari = int(nik[6:8])
        bulan = int(nik[8:10])
        tahun_2_digit = int(nik[10:12])

        # ==========================================
        # JENIS KELAMIN BERDASARKAN TANGGAL
        # ==========================================

        if hari > 40:
            # Perempuan
            hari -= 40
            jenis_kelamin = "PEREMPUAN"
        else:
            # Laki-laki
            jenis_kelamin = "LAKI-LAKI"

        # ==========================================
        # TENTUKAN TAHUN
        # ==========================================
        tahun_sekarang = datetime.now().year
        tahun_sekarang_2_digit = tahun_sekarang % 100

        if tahun_2_digit <= tahun_sekarang_2_digit:
            tahun = 2000 + tahun_2_digit
        else:
            tahun = 1900 + tahun_2_digit

        # ==========================================
        # VALIDASI TANGGAL
        # ==========================================

        try:
            dt = datetime(tahun, bulan, hari)
        except ValueError:
            print(
                f"❌ Tanggal dari NIK tidak valid: "
                f"{hari:02d}-{bulan:02d}-{tahun}"
            )
            return None

        tanggal = dt.strftime("%d-%m-%Y")

        print("\n==============================")
        print("🪪 ANALISA NIK")
        print("==============================")
        print("NIK            :", nik)
        print("Jenis Kelamin  :", jenis_kelamin)
        print("Hari NIK       :", nik[6:8])
        print("Bulan NIK      :", nik[8:10])
        print("Tahun NIK      :", nik[10:12])
        print("Tanggal Lahir  :", tanggal)
        print("==============================")

        return tanggal

    except Exception as e:
        print(f"❌ Gagal memproses NIK: {e}")
        return None
def parse_tanggal(tanggal):

    if not tanggal:
        print("❌ Tanggal kosong")
        return None

    # Jika dari spreadsheet berupa datetime
    if isinstance(tanggal, datetime):

        dt = tanggal

    else:

        tanggal = str(tanggal).strip()

        format_list = [
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%Y-%m-%d",
            "%d-%m-%y",
            "%d/%m/%y"
        ]

        dt = None

        for fmt in format_list:

            try:

                dt = datetime.strptime(
                    tanggal,
                    fmt
                )

                break

            except ValueError:
                continue

        if dt is None:

            print(
                f"❌ Format tanggal tidak dikenali: "
                f"{tanggal}"
            )

            return None

    return {
        "hari": dt.day,
        "bulan_angka": dt.month,
        "bulan": BULAN_INDONESIA[
            f"{dt.month:02d}"
        ],
        "tahun": dt.year
    }
def wait_with_timeout(check_func, timeout=10, interval=0.3, label=""):

    start = time.time()

    while True:

        check_stop_and_exit()

        # SUCCESS
        if check_func():
            return "SUCCESS"

        # HANDLE POPUP
        if popup_muncul():
            handle_popup()

        # HANDLE STUCK
        if stuck_page_terdeteksi():

            handle_stuck_page()

            return "STUCK"
        #HANDLE DATA MENINGGAL
        if cek_data_meninggal():
            hapus_data_meninggal()
            return "DATA MENINGGAL"
        if cek_login():
            return "LOGIN"

        # HANDLE TIMEOUT
        if time.time() - start > timeout:

            print(f"⏱ TIMEOUT: {label}")

            # cek popup sebelum gagal
            if popup_muncul():
                handle_popup()
                start = time.time()
                continue

            # cek stuck sebelum gagal
            if stuck_page_terdeteksi():
                handle_stuck_page()
                return "STUCK"
            
            if cek_data_meninggal():
                hapus_data_meninggal()
                return "DATA MENINGGAL"
            if cek_login():
                return "LOGIN"

            sys.exit(f"❌ TIMEOUT: {label} → EXIT")
            return "TIMEOUT"

        time.sleep(interval)
def handle_popup():

    popup_terdeteksi = False
    start_time = time.time()

    while time.time() - start_time < 1:

        check_stop_and_exit()

        if popup_muncul():
            popup_terdeteksi = True
            break

        time.sleep(0.2)

    if popup_terdeteksi:

        print("📢 Popup terdeteksi → klik tambahan")

        pg.click(2159, 976)
        time.sleep(0.6)
        if not popup_stuck():
            print("✅ Popup Terlewati")        
            pg.click(POPUP_X, POPUP_Y)
            time.sleep(0.6)
        return True

    return False
def error_web_terdeteksi():
    return warna_mirip(pg.pixel(WEB_ERROR_X, WEB_ERROR_Y), WEB_ERROR_COLOR, toleransi=15)
def stop_terdeteksi():
    return warna_mirip(pg.pixel(STOP_X, STOP_Y), STOP_COLOR, toleransi=15)
def check_stop_and_exit():
    if stop_terdeteksi():
        winsound.Beep(1500, 700)
        print("🛑 STOP DETECTED → EXIT")
        sys.exit()
def captcha_berhasil():
    return warna_mirip(pg.pixel(SUCCESS_X, SUCCESS_Y), SUCCESS_COLOR)
def captcha_gagal():
    return warna_mirip(pg.pixel(FAIL_X, FAIL_Y), FAIL_COLOR)
def human_drag(start_x, start_y, distance):
    pg.moveTo(start_x, start_y, duration=0.009)
    pg.mouseDown()

    steps = 10
    current = 0

    for i in range(steps):
        progress = (i + 1) / steps
        ease = progress * progress + random.uniform(-0.02, 0.02)

        target = int(distance * ease)
        move = target - current
        current = target

        pg.moveRel(
            move,
            random.randint(-2, 2),
            duration=random.uniform(0.005, 0.015)
        )

    # 🔥 human-like correction
    pg.moveRel(2, 0, duration=0.04)
    pg.moveRel(-1, 0, duration=0.03)
    pg.moveRel(1, 0, duration=0.02)

    time.sleep(random.uniform(0.05, 0.12))
    pg.mouseUp()
def solve_captcha_with_retry():
    for attempt in range(1, MAX_CAPTCHA_RETRY + 1):
        print(f"🧩 CAPTCHA attempt {attempt}")

        samples = []
        SAMPLE_COUNT = 4

        for _ in range(SAMPLE_COUNT):
            time.sleep(0.05)
            if captcha_berhasil():
                print("✅ SUCCESS")
                return True
            gx, score = solve_captcha(
                (CAPTCHA_BOX_X, CAPTCHA_BOX_Y, CAPTCHA_WIDTH, CAPTCHA_HEIGHT)
            )
            samples.append(gx)

        if not samples:
            continue
        
        if captcha_berhasil():
            print("✅ SUCCESS (Pre-solve check)")
            return True
        gap_x = int(np.median(samples))
        gap_x = max(10, min(gap_x, CAPTCHA_WIDTH - 10))

        gap_screen_x = CAPTCHA_BOX_X + int(gap_x * SCALE_X)
        SLIDER_CENTER = 24

        distance = gap_screen_x - (SLIDER_X + SLIDER_CENTER)
        if captcha_berhasil():
            print("✅ SUCCESS")
            return True
        print("distance:", distance)

        human_drag(SLIDER_X, SLIDER_Y, distance)
        time.sleep(0.25)

        # optional tiny delay before correction scan
        time.sleep(0.19)

        # 🔥 recheck only if needed
        gx, score = solve_captcha(
            (CAPTCHA_BOX_X, CAPTCHA_BOX_Y, CAPTCHA_WIDTH, CAPTCHA_HEIGHT)
        )

        target = CAPTCHA_BOX_X + gx
        current = SLIDER_X + SLIDER_CENTER
        diff = target - current

        # 🚨 SECOND STOP CONDITION (IMPORTANT)
        if captcha_berhasil():
            print("✅ SUCCESS (post-check)")
            return True

        if abs(diff) > 80:
            print("⚠️ skip correction (too large)")
            continue

        print("❌ FAILED")

    return False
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

def error_web():
    if error_web_terdeteksi():
        print("⚠️‼️ Web error terdeteksi → klik & ulang")
        pg.click(WEB_ERROR_CLICK_X, WEB_ERROR_CLICK_Y)
        time.sleep(1)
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

def handle_stuck_page():
    if not stuck_page_terdeteksi():
        return False

    print("⚠️ Stuck page → Lewati data")

    pg.click(STUCK_X, STUCK_Y)
    time.sleep(0.8)

    pg.click(TUTUP_X, TUTUP_Y)
    time.sleep(0.3)
    print("⌛ waiting recovery...")
    time.sleep(0.5)

    return True
def pernyataan_update():
    current = pg.pixel(UPDATE_SELANJUTNYA_X, UPDATE_SELANJUTNYA_Y)
    return warna_mirip(current, CEK_COLOR)
def isi_tanggal_lahir(tanggal_lahir):

    print("\n==============================")
    print("📅 MEMPROSES TANGGAL LAHIR")
    print("==============================")

    print(f"Input tanggal: {tanggal_lahir}")

    data = parse_tanggal(tanggal_lahir)

    if not data:

        print("❌ Tanggal lahir tidak valid")
        return False

    hari = data["hari"]
    bulan = data["bulan_angka"]
    tahun = data["tahun"]

    print(f"Hari  : {hari}")
    print(f"Bulan : {bulan}")
    print(f"Tahun : {tahun}")

    # =========================================
    # HARI
    # =========================================

    if not pilih_hari(hari):
        print("❌ Gagal memilih hari")
        return False

    # =========================================
    # BULAN
    # =========================================

    if not pilih_bulan(bulan):
        print("❌ Gagal memilih bulan")
        return False

    # =========================================
    # TAHUN
    # =========================================

    if not pilih_tahun(tahun):
        print("❌ Gagal memilih tahun")
        return False

    print("✅ TANGGAL LAHIR BERHASIL DIISI")

    return True

def pilih_hari(hari):

    print(f"📅 Memilih hari: {hari}")

    # Klik dropdown tanggal
    pg.click(
        TANGGAL_DROPDOWN_X,
        TANGGAL_DROPDOWN_Y
    )

    time.sleep(0.5)

    # Posisi awal = tanggal 1
    jumlah_down = hari - 0

    print(
        f"⌨️ Hari: tanggal 1 → tekan DOWN "
        f"{jumlah_down} kali"
    )

    # Tekan DOWN satu per satu
    for i in range(jumlah_down):

        pg.press('down')
        time.sleep(0.03)

    # Pilih tanggal
    pg.press('enter')

    time.sleep(0.5)

    print(f"✅ Hari {hari} dipilih")

    return True


# =========================
# PILIH BULAN DENGAN KEYBOARD
# =========================

def pilih_bulan(bulan):

    print(f"📅 Memilih bulan: {bulan}")

    # Klik dropdown bulan
    pg.click(
        BULAN_DROPDOWN_X,
        BULAN_DROPDOWN_Y
    )

    time.sleep(0.5)

    # Januari = posisi awal
    jumlah_down = bulan - 0

    print(
        f"⌨️ Bulan: Januari → tekan DOWN "
        f"{jumlah_down} kali"
    )

    # Tekan DOWN satu per satu
    for i in range(jumlah_down):

        pg.press('down')
        time.sleep(0.03)

    # Pilih bulan
    pg.press('enter')

    time.sleep(0.5)

    print(
        f"✅ Bulan ke-{bulan} "
        f"({BULAN_INDONESIA[f'{bulan:02d}']}) dipilih"
    )

    return True


# =========================
# PILIH TAHUN DENGAN KEYBOARD
# =========================

TAHUN_AWAL = 2009


def pilih_tahun(tahun):

    print(f"📅 Memilih tahun: {tahun}")

    # Klik dropdown tahun
    pg.click(
        TAHUN_DROPDOWN_X,
        TAHUN_DROPDOWN_Y
    )

    time.sleep(0.5)

    # 2009 = posisi awal
    jumlah_down = TAHUN_AWAL - tahun + 1

    if jumlah_down < 0:

        print(
            f"⚠️ Tahun {tahun} lebih besar "
            f"dari tahun awal {TAHUN_AWAL}"
        )

        return False

    print(
        f"⌨️ Tahun: {TAHUN_AWAL} → {tahun} "
        f"tekan DOWN {jumlah_down} kali"
    )

    # Tekan DOWN satu per satu
    for i in range(jumlah_down):

        pg.press('down')
        time.sleep(0.03)

    # Pilih tahun
    pg.press('enter')

    time.sleep(0.5)

    print(f"✅ Tahun {tahun} dipilih")
    time.sleep(0.2)

    return True
def handle_update_data(tanggal_lahir):

    print("\n==============================")
    print("⚠️ UPDATE DATA PELANGGAN")
    print("==============================")

    # =========================================
    # 1. KLIK SELANJUTNYA PADA PERNYATAAN UPDATE
    # =========================================

    time.sleep(1.5)

    pg.click(
        UPDATE_SELANJUTNYA_X,
        UPDATE_SELANJUTNYA_Y
    )

    time.sleep(0.9)

    pg.press('enter')
    time.sleep(0.5)

 
    # =========================================
    # 3. ISI TANGGAL LAHIR
    # =========================================

    print(f"🤖 Mengisi tanggal lahir otomatis: {tanggal_lahir}")

    berhasil = isi_tanggal_lahir(tanggal_lahir)

    if not berhasil:

        print(
            f"❌ Gagal mengisi tanggal lahir: "
            f"{tanggal_lahir}"
        )

        return "SKIP"

    # =========================================
    # 4. LANJUT
    # =========================================

    time.sleep(0.5)

    pg.press('tab')
    time.sleep(0.5)

    pg.press('enter')
    time.sleep(0.5)

    pg.press('enter')
    time.sleep(0.8)

    pg.press('enter')
    time.sleep(0.7)
    return "OK"

def gagal_melakukan_transaksi():
    current = pg.pixel(GAGAL_MELAKUKAN_TRANSAKSI_X, GAGAL_MELAKUKAN_TRANSAKSI_Y)
    return warna_mirip(current, WARNA_GAGAL_MELAKUKAN_TRANSAKSI)

def pelanggan_tidak_terdaftar(timeout=1.5):
    """
    Menunggu popup 'Pelanggan tidak terdaftar'.
    Fokus utama adalah warna merah.
    """

    print("🔎 Mengecek pelanggan tidak terdaftar...")

    start = time.time()

    while time.time() - start < timeout:
        current = pg.pixel(
            PELANGGA_TIDAK_TERDAFTAR_X,
            PELANGGA_TIDAK_TERDAFTAR_Y
        )

        if warna_mirip(
            current,
            PELANGGAN_TIDAK_TERDAFTAR_COLOR,
            toleransi=15
        ):
            print(
                f"🔴 Pelanggan tidak terdaftar terdeteksi "
                f"(pixel={current})"
            )
            return True

        time.sleep(0.1)

    print("✅ Tidak ada popup pelanggan tidak terdaftar")
    return False
def cek_kapasitas():
    start_time = time.time()

    while time.time() - start_time < 0.8:
        if stuck_page_terdeteksi():
            print("⚠️ Kapasitas penuh / stuck page terdeteksi")

            pg.click(STUCK_X, STUCK_Y)
            time.sleep(0.7)

            pg.click(TUTUP_X, TUTUP_Y)
            time.sleep(0.5)

            return True

        time.sleep(0.2)

    print("✅ Tidak ada kapasitas penuh")
    return False


def cek_kondisi_setelah_enter():
    """
    Prioritas:
    1. UPDATE DATA          ← PALING UTAMA
    2. Pelanggan tidak terdaftar
    3. Kapasitas penuh
    4. Logout
    5. Pelanggan meninggal
    6. Tidak ada masalah

    Jika UPDATE terdeteksi, fungsi langsung return
    sehingga pengecekan lainnya TIDAK dijalankan.
    """

    # =========================================
    # 1. UPDATE DATA - PRIORITAS UTAMA
    # =========================================
    if pernyataan_update():

        print("⚠️ PERNYATAAN UPDATE TERDETEKSI")
        print("⏩ Prioritas UPDATE → pengecekan lain diabaikan")

        return "UPDATE"


    # =========================================
    # 2. PELANGGAN TIDAK TERDAFTAR
    # =========================================
    if pelanggan_tidak_terdaftar(timeout=3):

        print("🔴 PELANGGAN TIDAK TERDAFTAR")
        print("↩️ Tekan ESC untuk menutup popup")

        pg.press('esc')
        time.sleep(0.5)

        return "PELANGGAN_TIDAK_TERDAFTAR"


    # =========================================
    # 3. KAPASITAS PENUH
    # =========================================
    if cek_kapasitas():

        print("🔴 KAPASITAS PENUH")

        return "KAPASITAS"


    # =========================================
    # 4. LOGIN / LOGOUT
    # =========================================
    if cek_login():

        return "LOGIN"


    # =========================================
    # 5. PELANGGAN MENINGGAL
    # =========================================
    if cek_data_meninggal():

        print("🔴 PELANGGAN MENINGGAL")
        print("↩️ Tekan ESC untuk menutup popup")

        pg.press('esc')
        time.sleep(0.5)

        return "PELANGGAN_MENINGGAL"


    # =========================================
    # 6. NORMAL
    # =========================================
    return "OK"
def stuck_page_terdeteksi():
    current = pg.pixel(STUCK_XX, STUCK_YY)
    return warna_mirip(current, STUCK_COLOR)

def cek_data_meninggal():
    current = pg.pixel(NIK_meninggal_X, NIK_meninggal_Y)
    return warna_mirip(current, nik_meninggal_color)
def hapus_data_meninggal():
    if not cek_data_meninggal():
        return False
    print("⚠️ Data meninggal terdeteksi → hapus")
    pg.click(TUTUP_MENINGGAL_X, TUTUP_MENINGGAL_Y)
    time.sleep(0.5)
    pg.click(scroll_down_X, scroll_down_Y)
    time.sleep(2)
    pg.click(hapus_data_X, hapus_data_Y)
    time.sleep(1)
    pg.click(confirm_hapus_X, confirm_hapus_Y)
    time.sleep(0.9)
    pg.click(scroll_up_X, scroll_up_Y)
    time.sleep(1.2)
    return True
def popup_muncul():
    current = pg.pixel(POPUP_X, POPUP_Y)
    return warna_mirip(current, POPUP_COLOR)
def popup_stuck():
    current = pg.pixel(POPUP_STUCK_BLUE_X, POPUP_STUCK_BLUE_Y)
    return warna_mirip(current, POPUP_STUCK_BLUE_COLOR)
def cek_pesanan():
    current = pg.pixel(CEK_X, CEK_Y)
    return warna_mirip(current, CEK_COLOR)
def handle_popup_stuck():
    if not popup_stuck():
        return False

    print("⚠️ Popup stuck → Skip Data")

    pg.click(1583, 494)
    time.sleep(0.6)
    return True
def handle_stuck_page():
    if not stuck_page_terdeteksi():
        return False

    print("⚠️ Stuck page → Lewati data")

    pg.click(STUCK_X, STUCK_Y)
    time.sleep(1)

    pg.click(TUTUP_X, TUTUP_Y)
    time.sleep(0.3)
    print("⌛ waiting recovery...")
    time.sleep(0.5)

    return True

# =====================
# START BOT
# =====================
print("Bot mulai dalam 3 detik...")
time.sleep(3)

#Aku ubah loop utama menjadi while
i = 1
while True:
    check_stop_and_exit()

    print(f"\nMemproses data ke-{i}")
    i += 1
    data = ambil_data_dari_web()
    if not data:
        print("❌ Gagal mengambil data dari web → skip")
        break
    nik=data["nik"]
    tanggal_lahir=data["tanggal_lahir"]
    print(f"🪪 NIK: {nik}")
    print(f"🎂 Tanggal Lahir: {tanggal_lahir}")

    # =====================
    # 2️⃣ PROSES WEB (BOLEH DIULANG JIKA LOGOUT)
    # =====================
    ulang = True
    pertama_kali = True

    while ulang:
        ulang = False

        # hanya pindah ke browser pertama kali saja
        if pertama_kali:
        #     pg.hotkey('alt', 'tab')
        #     time.sleep(0.5)
            pertama_kali = False

        # =====================
        # PASTE NIK
        # =====================
        pg.click(2319, 697)
        time.sleep(0.2)

        pg.click(NIK_BOX_X, NIK_BOX_Y)
        time.sleep(0.2)

        pg.hotkey('ctrl', 'a')
        time.sleep(0.1)

        pg.write(nik, interval=0.02)

        time.sleep(0.3)

        pg.press('tab')
        pg.press('enter')

        # =====================
        # POPUP (VERSI LEBIH STABIL)
        # =====================
        check_stop_and_exit()
        if cek_login():
            ulang = True
            continue
        if error_web():
            ulang = True
            continue
        print("🔎 Mengecek popup...")

        handle_popup()
        if handle_popup_stuck():    
            print("⚠️ Popup stuck → Skip Data")
            break
        # =====================
        # CEK KONDISI
        # =====================
        hasil = cek_kondisi_setelah_enter()
        
        # =====================================
        # LOGIN
        # =====================================

        if hasil == "LOGIN":

            print("🔐 Logout → login ulang data yang sama")

            ulang = True
            continue

        # =====================================
        # UPDATE
        # =====================================

        if hasil == "UPDATE":

            hasil_update = handle_update_data(
                tanggal_lahir
            )

            if hasil_update == "SKIP":
                print("⏭️ UPDATE gagal → skip data")
                break

        # =====================================
        # TIDAK TERDAFTAR
        # =====================================

        elif hasil == "PELANGGAN_TIDAK_TERDAFTAR":

            print("⏭️ Pelanggan tidak terdaftar → data berikutnya")
            break

        # =====================================
        # KAPASITAS
        # =====================================

        elif hasil == "KAPASITAS":

            print("🔴 Kapasitas penuh → data berikutnya")
            break

        # =====================================
        # MENINGGAL
        # =====================================

        elif hasil == "PELANGGAN_MENINGGAL":

            print("⏭️ Pelanggan meninggal → data berikutnya")
            break

        # =====================================
        # NORMAL
        # =====================================

        # lanjut CEK PESANAN


        # =====================
        # STUCK PAGE (LEBIH STABIL)
        # =====================
        check_stop_and_exit()
        if cek_login():
            ulang = True
            continue
        if error_web():
            ulang = True
            continue
        print("🔎 Mengecek stuck page...")

        if handle_stuck_page():
            break

        print("✅ Tidak stuck")

        # =====================
        # TUNGGU CEK PESANAN
        # =====================
        check_stop_and_exit()
        if cek_login():
            ulang = True
            continue
        if error_web():
            ulang = True
            continue    
        time.sleep(0.3)
        if handle_stuck_page():
            break
        time.sleep(0.3)
        result = wait_with_timeout(
            lambda: warna_mirip(pg.pixel(CEK_X, CEK_Y), CEK_COLOR),
            timeout=10,
            label="CEK PESANAN"
        )
        
        time.sleep(0.3)
        if result == "TIMEOUT":
            print("❌ Timeout CEK PESANAN → skip")
            winsound.Beep(1500, 700)
            continue
                
        pg.click(CEK_X, CEK_Y)
        time.sleep(0.5)

        pg.press('tab')
        pg.press('enter')

        # =====================
        # CAPTCHA AUTOMATIC SOLVER
        # =====================
        check_stop_and_exit()
        if cek_login():
            ulang = True
            continue
        if error_web():
            ulang = True
            continue
        success = solve_captcha_with_retry()

        if not success:
            if error_web():
                ulang = True
                continue
            winsound.Beep(1500, 700)
            print("❌ CAPTCHA GAGAL TOTAL")
            check_stop_and_exit()
            success = solve_captcha_with_retry()
            if not success:
                print("❌ CAPTCHA RETRY FAILED")
                ulang = True
                continue
        # =====================
        # BACK
        # =====================
        if cek_login():
            ulang = True
            continue
        if error_web():
            ulang = True
            continue
        result = wait_with_timeout(
            lambda: warna_mirip(pg.pixel(BACK_X, BACK_Y), BACK_COLOR),
            timeout=10,
            label="BACK BUTTON"
        )

        if result == "TIMEOUT":
            print("❌ Timeout BACK")
            continue
        pg.click(BACK_CLICK_X, BACK_CLICK_Y)
        time.sleep(0.5)

    # =====================
    # BALIK KE WEB
    # =====================
    
    pg.click(CLEAR_COPY_X, CLEAR_COPY_Y) #clear copy
    time.sleep(0.3)
    

print("✅ Completed and Finish!")
