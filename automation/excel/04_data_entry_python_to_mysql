import pyautogui as pg
import time
import pyperclip
from solver import solve_captcha
import winsound
import keyboard
import sys
import random
from datetime import datetime
import numpy as np
import mysql.connector
from mysql.connector import Error

# =========================
# DATABASE MYSQL
# =========================

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "nik_database"
}


def get_db_connection():

    try:

        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"]
        )

        if connection.is_connected():

            print("✅ Berhasil terhubung ke MySQL")

            return connection

    except Error as e:

        print(f"❌ Gagal koneksi MySQL: {e}")

    return None

DELAY = 0.9
MAX_CAPTCHA_RETRY = 5
SLIDER_OFFSET = 40  # initial guess
SCALE_X = 1.09
LEARNING_RATE = 0.35
# =====================
# KOORDINAT
# =====================
PELANGGA_TIDAK_TERDAFTAR_X =  2146
PELANGGA_TIDAK_TERDAFTAR_Y =  719   
PELANGGAN_TIDAK_TERDAFTAR_COLOR = (213, 84, 66)

BACK_CLICK_X = 2119 
BACK_CLICK_Y = 1580

BACK_X = 1722 #Koordinat untuk cek warna BACK (bukan klik)
BACK_Y = 1439

CEK_X = 2217
CEK_Y = 1557

NIK_BOX_X = 2129
NIK_BOX_Y = 917

SLIDER_X = 1894
SLIDER_Y = 1354

CAPTCHA_BOX_X = 1852 #Top-Left corner of CAPTCHA
CAPTCHA_BOX_Y = 807 #Top-Left corner of CAPTCHA
CAPTCHA_WIDTH = 616 #Width of CAPTCHA area (Bottom-Right_X - Top-Left_X)
CAPTCHA_HEIGHT = 456 #Height of CAPTCHA area (Bottom-Right_Y - Top-Left_Y)

POPUP_X = 2147
POPUP_Y = 1253
POPUP_COLOR = (98, 122, 46)

STOP_X =  2127 
STOP_Y = 719
STOP_COLOR = (225, 148, 55)
# =====================
# STUCK PAGE DETECTION
# =====================
STUCK_X = 2685      
STUCK_Y = 430
STUCK_XX = 2515
STUCK_YY = 756      
STUCK_COLOR = (249, 239, 202) 

TUTUP_X = 2128
TUTUP_Y = 1128

CEK_X = 2217
CEK_Y = 1557
# Tombol LOGIN
LOGIN_BTN_X = 2040
LOGIN_BTN_Y = 1084
# =====================
# WARNA PATOKAN

# =====================
# WARNA PATOKAN
# =====================
CEK_COLOR = (98, 122, 46)
BACK_COLOR = (98, 122, 46)
LOGIN_COLOR = (98, 122, 46)
WebCopy = (73, 126, 211)

POPUP_STUCK_BLUE_X = 1831
POPUP_STUCK_BLUE_Y = 1345
POPUP_STUCK_BLUE_COLOR = (229, 242, 253)

# =====================
# CAPTCHA STATUS CHECK (VERY IMPORTANT)
# =====================
# 👉 warna ini HARUS kamu ambil dari kondisi:
# - jika CAPTCHA BERHASIL (biasanya tombol berubah / hilang)
SUCCESS_X = 2111
SUCCESS_Y = 341
SUCCESS_COLOR = (166, 185, 87)  # ⚠️ ganti sesuai kondisi berhasil

NIK_meninggal_X = 1800
NIK_meninggal_Y = 1085
nik_meninggal_color =  (228, 137, 74)
# Klik Tutup Jika Data Meninggal
TUTUP_MENINGGAL_X = 1594 #klik dimana saja 
TUTUP_MENINGGAL_Y = 286

# 👉 warna jika CAPTCHA masih muncul / gagal
FAIL_X = 2021
FAIL_Y = 948
FAIL_COLOR = (69, 70, 75)  # ⚠️ sesuaikan

UPDATE_SELANJUTNYA_X =   1922 
UPDATE_SELANJUTNYA_Y =  1000

GAGAL_MELAKUKAN_TRANSAKSI_X =  2177
GAGAL_MELAKUKAN_TRANSAKSI_Y =  817
WARNA_GAGAL_MELAKUKAN_TRANSAKSI = (213, 84, 66)

TEMPAT_LAHIR_X = 1681
TEMPAT_LAHIR_Y = 1201

NIB_RED_X =  2127
NIB_RED_Y = 612 
NIB_RED_COLOR = (191, 116, 47)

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
def simpan_data_utama(nama, nik, tempat_lahir, tanggal_lahir):

    connection = get_db_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT IGNORE INTO data_nik
            (nama, nik, tempat_lahir, tanggal_lahir)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                nama,
                nik,
                tempat_lahir,
                tanggal_lahir
            )
        )

        connection.commit()

        if cursor.rowcount == 1:
            print("🟢 NIK baru → masuk tabel utama")

        else:
            print("🟡 NIK sudah ada → ditolak tabel utama")

        return True

    except Exception as e:

        print(f"❌ Error database: {e}")

        connection.rollback()

        return False

    finally:

        if cursor:
            cursor.close()

        connection.close()
def simpan_history(nama, nik):

    connection = get_db_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO history_nik
            (nama, nik)
            VALUES (%s, %s)
        """

        cursor.execute(
            query,
            (
                nama,
                nik
            )
        )

        connection.commit()

        print("📝 History berhasil dicatat")

        return True

    except Exception as e:

        print(f"❌ Gagal menyimpan history: {e}")

        connection.rollback()

        return False

    finally:

        if cursor:
            cursor.close()

        connection.close()
def simpan_hasil_proses(
    nama,
    nik,
    tempat_lahir,
    tanggal_lahir
):

    print("\n==============================")
    print("💾 MENYIMPAN HASIL KE DATABASE")
    print("==============================")

    # =================================
    # 1. HISTORY
    # =================================

    history_ok = simpan_history(
        nama,
        nik
    )

    if not history_ok:
        print("❌ History gagal disimpan")
        return False

    # =================================
    # 2. TABEL UTAMA
    # =================================

    utama_ok = simpan_data_utama(
        nama,
        nik,
        tempat_lahir,
        tanggal_lahir
    )

    if not utama_ok:
        print("❌ Tabel utama gagal diproses")
        return False

    print("✅ Database selesai diproses")

    return True
# =====================
# HUMAN DRAG
# =====================
def cek_data_meninggal():
    current = pg.pixel(NIK_meninggal_X, NIK_meninggal_Y)
    return warna_mirip(current, nik_meninggal_color)
# =========================
# PILIH TANGGAL DENGAN KEYBOARD
# =========================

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
def hitung_umur(tanggal_lahir):
    tanggal_lahir = str(tanggal_lahir).strip()

    format_list = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y-%m-%d",
        "%d/%m/%y",
        "%d-%m-%y"
    ]

    lahir = None

    for fmt in format_list:
        try:
            lahir = datetime.strptime(
                tanggal_lahir,
                fmt
            ).date()
            break
        except ValueError:
            continue

    if lahir is None:
        print(f"❌ Format tanggal tidak dikenali: {tanggal_lahir}")
        return None

    hari_ini = datetime.now().date()

    umur = hari_ini.year - lahir.year

    if (hari_ini.month, hari_ini.day) < (lahir.month, lahir.day):
        umur -= 1

    print(
        f"📅 Tanggal lahir: {lahir.strftime('%d/%m/%Y')}"
    )
    print(f"🎂 Umur: {umur} tahun")

    return umur
def cek_umur_valid(tanggal_lahir):

    umur = hitung_umur(tanggal_lahir)

    # Karena tanggal selalu ada,
    # ini hanya sebagai pengaman jika parsing gagal.
    if umur is None:
        print("❌ Gagal membaca tanggal lahir")
        return False

    # =========================================
    # UMUR DI BAWAH 17
    # =========================================
    if umur < 17:
        print(f"🚫 UMUR {umur} TAHUN → DI BAWAH 17")
        print("⏭️ Data akan dilewati")
        return False

    # =========================================
    # UMUR DI ATAS 79
    # =========================================
    if umur > 79:
        print(f"🚫 UMUR {umur} TAHUN → DI ATAS 79")
        print("⏭️ Data akan dilewati")
        return False

    # =========================================
    # UMUR VALID
    # =========================================
    print(f"✅ UMUR {umur} TAHUN VALID (17–79)")
    return True
def handle_update_data(nik, tempat_lahir, tanggal_lahir):

    print("\n==============================")
    print("⚠️ UPDATE DATA PELANGGAN")
    print("==============================")

    # =========================================
    # 1. KLIK SELANJUTNYA PADA PERNYATAAN UPDATE
    # =========================================

    time.sleep(0.9)

    pg.click(
        UPDATE_SELANJUTNYA_X,
        UPDATE_SELANJUTNYA_Y
    )

    time.sleep(0.9)

    pg.press('enter')
    time.sleep(0.5)

    # =========================================
    # 2. ISI TEMPAT LAHIR
    # =========================================

    pg.click(TEMPAT_LAHIR_X, TEMPAT_LAHIR_Y)
    time.sleep(0.3)

    pg.write(str(tempat_lahir))

    print(f"✅ Tempat lahir berhasil diisi: {tempat_lahir}")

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

def wait_with_timeout(check_func, timeout=10, interval=0.3, label=""):
    start = time.time()

    while True:
        emergency_stop_check()

        if check_func():
            return True

        if time.time() - start > timeout:
            sys.exit(f"⏱ TIMEOUT: {label}")
            return "TIMEOUT"

        time.sleep(interval)
def emergency_stop_check():
    if keyboard.is_pressed('esc'):  # press ESC to stop
        print("🛑 EMERGENCY STOP PRESSED")
        sys.exit()
def stop_terdeteksi():
    return warna_mirip(pg.pixel(STOP_X, STOP_Y), STOP_COLOR, toleransi=15)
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
        if gagal_melakukan_transaksi():
            print("⚠️ Gagal melakukan transaksi → skip")
            time.sleep(0.5)
            pg.press('enter')
            time.sleep(DELAY)
            break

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
def popup_stuck():
    current = pg.pixel(POPUP_STUCK_BLUE_X, POPUP_STUCK_BLUE_Y)
    return warna_mirip(current, POPUP_STUCK_BLUE_COLOR)
def wait_with_timeout(check_func, timeout=10, interval=0.3, label=""):

    start = time.time()

    while True:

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
            return "TIMEOUT"

        time.sleep(interval)
def popup_muncul():
    current = pg.pixel(POPUP_X, POPUP_Y)
    return warna_mirip(current, POPUP_COLOR)
def handle_popup():

    popup_terdeteksi = False
    start_time = time.time()

    while time.time() - start_time < 1.3:

        if popup_muncul():
            popup_terdeteksi = True
            break

        time.sleep(0.2)

    if popup_terdeteksi:

        print("📢 Popup terdeteksi → klik tambahan")

        pg.click(2159, 976)
        time.sleep(0.8)
        if not popup_stuck():
            print("✅ Popup Terlewati")        
            pg.click(POPUP_X, POPUP_Y)
            time.sleep(0.6)
        return True

    return False
def cek_pesanan():
    current = pg.pixel(CEK_X, CEK_Y)
    return warna_mirip(current, CEK_COLOR)
def nib_terdeteksi():
    current = pg.pixel(NIB_RED_X, NIB_RED_Y)
    return warna_mirip(current, NIB_RED_COLOR)
def cek_nib_passed():
    if nib_terdeteksi():
        pg.click(1594,286)
        print("⚠️ NIB merah terdeteksi → skip data ini")
        pindah_ke_data_berikutnya()
        return True
    return False
    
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
    time.sleep(0.8)

    pg.click(TUTUP_X, TUTUP_Y)
    time.sleep(0.3)
    print("⌛ waiting recovery...")
    time.sleep(0.5)

    return True
def copy_cell():
    """
    Copy cell aktif dan kembalikan isinya.
    """

    pg.hotkey('ctrl', 'c')
    time.sleep(0.25)

    return pyperclip.paste().strip()


def ambil_data_spreadsheet():

    # =========================
    # NAMA
    # =========================
    nama = copy_cell()
    # =========================
    # NIK - kolom A
    # =========================
    pg.press('right')
    time.sleep(0.2)

    nik = copy_cell()

    # =========================
    # TEMPAT LAHIR - kolom B
    # =========================

    pg.press('right')
    time.sleep(0.2)

    tempat_lahir = copy_cell()

    # =========================
    # TANGGAL LAHIR - kolom C
    # =========================

    pg.press('right')
    time.sleep(0.2)

    tanggal_lahir = copy_cell()

    # =========================
    # KEMBALI KE KOLOM A
    # =========================

    pg.press('left', presses=3, interval=0.1)
    if not cek_umur_valid(tanggal_lahir):

        # Tandai bahwa data harus dilewati
        return "SKIP_UMUR"

    return {
        "nama": nama,
        "nik": nik,
        "tempat_lahir": tempat_lahir,
        "tanggal_lahir": tanggal_lahir
    }
def pernyataan_update():
    current = pg.pixel(UPDATE_SELANJUTNYA_X, UPDATE_SELANJUTNYA_Y)
    return warna_mirip(current, CEK_COLOR)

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
        emergency_stop_check()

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

            return "KAPASITAS"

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
    if stuck_page_terdeteksi():

        print("⚠️ STUCK PAGE TERDETEKSI → SKIP DATA")

        handle_stuck_page()

        return "STUCK"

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
def pindah_ke_data_berikutnya():

    print("📊 Pindah ke baris spreadsheet berikutnya...")

    # kembali ke spreadsheet
    pg.hotkey('alt', 'tab')
    time.sleep(0.5)

    # turun satu baris
    pg.press('down')
    time.sleep(0.3)
    pg.hotkey('ctrl', 'b')

    print("✅ Posisi spreadsheet siap untuk data berikutnya")
# =====================
# START BOT
# =====================
print("Bot mulai dalam 3 detik...")
time.sleep(3)

#Aku ubah loop utama menjadi while
i = 0
while not stop_terdeteksi():
    i += 1

    print(f"\nMemproses data ke-{i}")

    # =====================
    # 1️⃣ AMBIL DATA SPREADSHEET
    # =====================

    data = ambil_data_spreadsheet()

    if data == "SKIP_UMUR":
        print("⏭️ Umur > 79 → langsung ambil data berikutnya")
        pindah_ke_data_berikutnya()
        continue

    if not data:
        print("❌ Gagal mengambil data dari web")
        break

    nama = data["nama"]
    nik = data["nik"]
    tempat_lahir = data["tempat_lahir"]
    tanggal_lahir = data["tanggal_lahir"]

    print("\n==============================")
    print("📦 DATA YANG AKAN DIPROSES")
    print("==============================")
    print("Nama          :", nama)
    print("NIK           :", nik)
    print("Tempat Lahir  :", tempat_lahir)
    print("Tanggal Lahir :", tanggal_lahir)

    # =====================
    # 2️⃣ PROSES WEB (BOLEH DIULANG JIKA LOGOUT)
    # =====================
    ulang = True
    pertama_kali = True

    while ulang:
        emergency_stop_check()
        ulang = False

        # =====================
        # PASTE NIK
        # =====================
        print("🖱️ KLIK KE CATATAN PENJUALAN (MOUSE MOVING)")
        pg.click(2319, 697)
        time.sleep(0.2)

        print("📋 Mengisi NIK...")
        print("NIK:", nik)

        pg.click(
            NIK_BOX_X,
            NIK_BOX_Y
        )

        time.sleep(0.2)

        pg.hotkey('ctrl', 'a')
        time.sleep(0.1)

        pg.write(
            nik,
            interval=0.02
        )

        time.sleep(0.3)

        pg.press('tab')
        pg.press('enter')
        
        time.sleep(1.5)
        time.sleep(DELAY)
        if nib_terdeteksi():
            print("⚠️ NIB merah → skip data ini")

            pg.click(1594, 286)
            time.sleep(0.5)

            pindah_ke_data_berikutnya()

            break
        
        # =====================
        # POPUP (VERSI LEBIH STABIL)
        # =====================
        print("🔎 Mengecek popup...")
        handle_popup()
        time.sleep(1)
        if handle_popup_stuck():    
            pindah_ke_data_berikutnya()
            print("▶️ Spreadsheet sudah pindah ke baris berikutnya")

            break
        
        hasil = cek_kondisi_setelah_enter()
        if cek_login():
            ulang = True
            continue


        # =========================================
        # UPDATE DATA - PRIORITAS UTAMA
        # =========================================
        if hasil == "STUCK":

            print("⏭️ Stuck page → langsung pindah ke data berikutnya")

            pindah_ke_data_berikutnya()

            break
        if hasil == "UPDATE":

            print("⚠️ UPDATE terdeteksi → proses update terlebih dahulu")

            hasil_update = handle_update_data(
                nik,
                tempat_lahir,
                tanggal_lahir
            )

            if hasil_update == "SKIP":

                print("⏭️ Data ini di-skip")
                break

            elif hasil_update == "OK":

                print("✅ Update data selesai → lanjut transaksi")
                time.sleep(1.5)
            if nib_terdeteksi():
                print("⚠️ NIB merah → skip data ini")

                pg.click(2079, 1365)
                time.sleep(0.5)
                pg.click(1932, 1249)
                time.sleep(0.5)

                pindah_ke_data_berikutnya()

                break

        # =========================================
        # PELANGGAN TIDAK TERDAFTAR
        # =========================================
        elif hasil == "PELANGGAN_TIDAK_TERDAFTAR":

            print("⏭️ Pelanggan tidak terdaftar → skip data ini")

            pindah_ke_data_berikutnya()

            print("▶️ Data tidak terdaftar dilewati")
            print("▶️ Spreadsheet sudah pindah ke baris berikutnya")

            break


        # =========================================
        # KAPASITAS
        # =========================================
        elif hasil == "KAPASITAS":

            print("⏭️ Kapasitas penuh → skip data ini")

            pindah_ke_data_berikutnya()

            print("▶️ Spreadsheet sudah pindah ke baris berikutnya")

            break


        # =========================================
        # LOGIN
        # =========================================
        elif hasil == "LOGIN":

            ulang = True
            continue


        # =========================================
        # PELANGGAN MENINGGAL
        # =========================================
        elif hasil == "PELANGGAN_MENINGGAL":

            print("⏭️ Pelanggan meninggal → skip data ini")

            pindah_ke_data_berikutnya()

            print("▶️ Data pelanggan meninggal dilewati")
            print("▶️ Spreadsheet sudah pindah ke baris berikutnya")

            break

        # popup_terdeteksi = False
        # start_time = time.time()

        # while time.time() - start_time < 0.5:  # cek selama 3 detik
        #     emergency_stop_check()
        #     if popup_muncul():
        #         popup_terdeteksi = True
        #         break
        #     time.sleep(0.2)

        # if popup_terdeteksi:
        #     print("📢 Popup terdeteksi → klik tambahan")
        #     pg.click(POPUP_X, POPUP_Y)
        #     time.sleep(0.6)
        # else:
        #     print("✅ Tidak ada popup")
        # =====================
        # STUCK PAGE (LEBIH STABIL)
        # =====================
        print("🔎 Mengecek stuck page...")

        cek_kapas = cek_kapasitas()
        if cek_kapas == "KAPASITAS":

            print("⏭️ Kapasitas penuh → skip data ini")

            pindah_ke_data_berikutnya()

            print("▶️ Spreadsheet sudah pindah ke baris berikutnya")

            break
        # =====================
        # TUNGGU CEK PESANAN
        # =====================
        if stop_terdeteksi():
            print("🛑 STOP signal detected!")
            stop_all = True
            break
        if cek_login():
            ulang = True
            continue

        ok = wait_with_timeout(
            lambda: warna_mirip(pg.pixel(CEK_X, CEK_Y), CEK_COLOR),
            timeout=10,
            label="CEK PESANAN"
        )

        if not ok:
            print("❌ Timeout CEK PESANAN → skip")
            continue

        pg.click(CEK_X, CEK_Y)
        time.sleep(0.5)

        pg.press('tab')
        pg.press('enter')

        # =====================
        # CAPTCHA AUTOMATIC SOLVER
        # =====================
        success = solve_captcha_with_retry()
        
        if not success:
            winsound.Beep(1500, 700)
            print("❌ CAPTCHA GAGAL TOTAL")
            pindah_ke_data_berikutnya()
            break
        simpan_hasil_proses(
            nama=nama,
            nik=nik,
            tempat_lahir=tempat_lahir,
            tanggal_lahir=tanggal_lahir
        )
        if gagal_melakukan_transaksi():
            print("⚠️ Gagal melakukan transaksi → skip")
            time.sleep(0.5)
            pg.press('enter')
            time.sleep(DELAY)
            pindah_ke_data_berikutnya()
            break
        # =====================
        # BACK
        # =====================
        if cek_login():
            ulang = True
            continue
        if gagal_melakukan_transaksi():
            print("⚠️ Gagal melakukan transaksi → skip")
            time.sleep(0.5)
            pg.press('enter')
            time.sleep(DELAY)
            pindah_ke_data_berikutnya()
            break
        
        ok = wait_with_timeout(
            lambda: warna_mirip(pg.pixel(BACK_X, BACK_Y), BACK_COLOR),
            timeout=10,
            label="BACK BUTTON"
        )

        if not ok:
            print("❌ Timeout BACK → retry flow")
            continue
        
        pg.click(BACK_CLICK_X, BACK_CLICK_Y)
        time.sleep(0.5)
        print("✅ BACK button clicked → lanjut ke data berikutnya")

        # =====================
        # PINDAH KE DATA BERIKUTNYA
        # =====================
        pindah_ke_data_berikutnya()

        print("▶️ Kembali ke web → siap untuk data berikutnya")
        print("SELESAI PROSES DATA KE-", i)
    
print("✅ Completed and Finish!")
