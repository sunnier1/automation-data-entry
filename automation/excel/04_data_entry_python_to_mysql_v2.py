# Input dari excel → proses NIK → simpan ke database MySQL
# Dari excel memulai kolom A (NAMA) → B (NIK) → C (Tempat Lahir) → D (Tanggal Lahir)
# Versi ke 4.2
# Versi lebih rapi dari row-updated.py
# dengan mengutamakan cek_pesanan() dan pernyataan_update()
# Flow dengan keadaan yang lengkap 
    # pernyataan_update -> cek_pesanan()
    # cek_pesanan()
    # pernyataan_update() -> handle_update_data
import pyautogui as pg
import time
import pyperclip
from solver import solve_captcha
import winsound
import keyboard
import numpy as np
import sys
import random
from datetime import datetime
import mysql.connector
from mysql.connector import Error

DELAY = 0.3
MAX_CAPTCHA_RETRY = 5
SLIDER_OFFSET = 40  # initial guess
SCALE_X = 1.09
LEARNING_RATE = 0.35
# ============================================================
# DATABASE MYSQL
# ============================================================

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "nik_database",
}


def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
        )

        if connection.is_connected():
            print("✅ Berhasil terhubung ke MySQL")
            return connection

    except Error as e:
        print(f"❌ Gagal koneksi MySQL: {e}")

    return None


# ============================================================
# KONFIGURASI
# ============================================================

DELAY = 0.3

WAIT_AFTER_SUBMIT_NIK = 2.3
DETECTION_TIMEOUT = 3
PAGE_TIMEOUT = 10
CAPTCHA_MANUAL_TIMEOUT = 120

MAX_RETRY_PAGE = 2


# ============================================================
# KOORDINAT
# ============================================================
SLIDER_X = 1894
SLIDER_Y = 1354

CAPTCHA_BOX_X = 1852 #Top-Left corner of CAPTCHA
CAPTCHA_BOX_Y = 807 #Top-Left corner of CAPTCHA
CAPTCHA_WIDTH = 616 #Width of CAPTCHA area (Bottom-Right_X - Top-Left_X)
CAPTCHA_HEIGHT = 456 #Height of CAPTCHA area (Bottom-Right_Y - Top-Left_Y)

PELANGGA_TIDAK_TERDAFTAR_X = 2146
PELANGGA_TIDAK_TERDAFTAR_Y = 719
PELANGGAN_TIDAK_TERDAFTAR_COLOR = (213, 84, 66)

BACK_CLICK_X = 2119
BACK_CLICK_Y = 1580

BACK_X = 1722
BACK_Y = 1439

CEK_X = 2217
CEK_Y = 1557

NIK_BOX_X = 2129
NIK_BOX_Y = 917

POPUP_X = 2147
POPUP_Y = 1253

STOP_X = 2125
STOP_Y = 711
STOP_COLOR =  (225, 148, 55)

STUCK_X = 2685
STUCK_Y = 430

STUCK_XX = 2515
STUCK_YY = 756

STUCK_COLOR = (249, 239, 202)

TUTUP_X = 2128
TUTUP_Y = 1128

LOGIN_BTN_X = 2040
LOGIN_BTN_Y = 1084

LOGIN_BTN_XX = 2122
LOGIN_BTN_YY = 1372

LOGIN_COLOR = (126, 169, 82)

UPDATE_SYMBOL_X = 1545
UPDATE_SYMBOL_Y = 655

SYMBOL_UPDATE_COLOR = (188, 214, 230)

UPDATE_PAGE_X = 1706
UPDATE_PAGE_Y = 461

UPDATE_PAGE_COLOR = (131, 207, 146)

UPDATE_POPUP_X = 2145
UPDATE_POPUP_Y = 759

UPDATE_POPUP_COLOR = (96, 179, 113)

UPDATE_SELANJUTNYA_X = 1922
UPDATE_SELANJUTNYA_Y = 1000

# PENTING:
# Ganti warna ini dengan warna pixel sebenarnya
# pada tombol/indikator pernyataan update.
UPDATE_SELANJUTNYA_COLOR = (98, 122, 46)

GAGAL_MELAKUKAN_TRANSAKSI_X = 2177
GAGAL_MELAKUKAN_TRANSAKSI_Y = 817
GAGAL_MELAKUKAN_TRANSAKSI_X2 = 2123 
GAGAL_MELAKUKAN_TRANSAKSI_Y2 = 783
WARNA_GAGAL_MELAKUKAN_TRANSAKSI = (213, 84, 66)
WARNA_GAGAL_MELAKUKAN_TRANSAKSI_2 =  (225, 148, 55)

TEMPAT_LAHIR_X = 1681
TEMPAT_LAHIR_Y = 1201

NIB_RED_X = 2127
NIB_RED_Y = 612

NIB_RED_COLOR = (191, 116, 47)

NIK_meninggal_X = 1800
NIK_meninggal_Y = 1085

nik_meninggal_color = (228, 137, 74)

TUTUP_MENINGGAL_X = 1594
TUTUP_MENINGGAL_Y = 286

POPUP_STUCK_BLUE_X = 1831
POPUP_STUCK_BLUE_Y = 1345

POPUP_STUCK_BLUE_COLOR = (229, 242, 253)

# ============================================================
# DROPDOWN TANGGAL
# ============================================================

TANGGAL_DROPDOWN_X = 1574
TANGGAL_DROPDOWN_Y = 1390

BULAN_DROPDOWN_X = 2034
BULAN_DROPDOWN_Y = 1388

TAHUN_DROPDOWN_X = 2431
TAHUN_DROPDOWN_Y = 1395

TAHUN_AWAL = 2009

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
    "12": "Desember",
}


# ============================================================
# UTILITAS
# ============================================================

def emergency_stop_check():
    if keyboard.is_pressed("esc"):
        print("🛑 EMERGENCY STOP PRESSED")
        sys.exit()


def warna_mirip(c1, c2, toleransi=10):
    return all(
        abs(a - b) <= toleransi
        for a, b in zip(c1, c2)
    )


def pixel_match(x, y, color, toleransi=10):
    try:
        current = pg.pixel(x, y)

        return warna_mirip(
            current,
            color,
            toleransi=toleransi,
        )

    except Exception as e:
        print(
            f"⚠️ Gagal membaca pixel "
            f"{x},{y}: {e}"
        )

        return False


# ============================================================
# LOGIN
# ============================================================

def cek_login():

    if pixel_match(
        LOGIN_BTN_XX,
        LOGIN_BTN_YY,
        LOGIN_COLOR,
        10,
    ):

        print(
            "⚠️ Logout terdeteksi "
            "→ login ulang"
        )

        pg.click(
            LOGIN_BTN_X,
            LOGIN_BTN_Y,
        )

        time.sleep(3.5)

        return True

    return False


# ============================================================
# STOP
# ============================================================

def stop_terdeteksi():

    return pixel_match(
        STOP_X,
        STOP_Y,
        STOP_COLOR,
        15,
    )


# ============================================================
# PELANGGAN TIDAK TERDAFTAR
# ============================================================

def pelanggan_tidak_terdaftar(timeout=1.8):

    print(
        "🔎 Mengecek "
        "pelanggan tidak terdaftar..."
    )

    start = time.time()

    while time.time() - start < timeout:

        emergency_stop_check()

        if pixel_match(
            PELANGGA_TIDAK_TERDAFTAR_X,
            PELANGGA_TIDAK_TERDAFTAR_Y,
            PELANGGAN_TIDAK_TERDAFTAR_COLOR,
            15,
        ):

            print(
                "🔴 Pelanggan "
                "tidak terdaftar"
            )

            return True

        time.sleep(0.1)

    print(
        "✅ Pelanggan "
        "tidak terdaftar tidak terdeteksi"
    )

    return False


# ============================================================
# UPDATE
# ============================================================

def pernyataan_update():

    return pixel_match(
        UPDATE_SELANJUTNYA_X,
        UPDATE_SELANJUTNYA_Y,
        UPDATE_SELANJUTNYA_COLOR,
        10,
    )


def update_page_ready():

    return pixel_match(
        UPDATE_SYMBOL_X,
        UPDATE_SYMBOL_Y,
        SYMBOL_UPDATE_COLOR,
        10,
    )


def update_page_snk():

    return pixel_match(
        UPDATE_PAGE_X,
        UPDATE_PAGE_Y,
        UPDATE_PAGE_COLOR,
        10,
    )


def update_popup_ready():

    return pixel_match(
        UPDATE_POPUP_X,
        UPDATE_POPUP_Y,
        UPDATE_POPUP_COLOR,
        10,
    )


# ============================================================
# CEK PESANAN
# ============================================================

CEK_COLOR = (98, 122, 46)
BACK_COLOR = (98, 122, 46)


def cek_pesanan():

    return pixel_match(
        CEK_X,
        CEK_Y,
        CEK_COLOR,
        10,
    )


# ============================================================
# NIB
# ============================================================

def nib_terdeteksi():

    return pixel_match(
        NIB_RED_X,
        NIB_RED_Y,
        NIB_RED_COLOR,
        10,
    )


# ============================================================
# MENINGGAL
# ============================================================

def cek_data_meninggal():

    return pixel_match(
        NIK_meninggal_X,
        NIK_meninggal_Y,
        nik_meninggal_color,
        10,
    )


# ============================================================
# GAGAL TRANSAKSI
# ============================================================

def gagal_melakukan_transaksi():

    return pixel_match(
        GAGAL_MELAKUKAN_TRANSAKSI_X,
        GAGAL_MELAKUKAN_TRANSAKSI_Y,
        WARNA_GAGAL_MELAKUKAN_TRANSAKSI,
        10,
    )
def gagal_melakukan_transaksi2():

    return pixel_match(
        GAGAL_MELAKUKAN_TRANSAKSI_X2,
        GAGAL_MELAKUKAN_TRANSAKSI_Y2,
        WARNA_GAGAL_MELAKUKAN_TRANSAKSI_2,
        10,
    )


# ============================================================
# POPUP
# ============================================================

POPUP_COLOR = (98, 122, 46)


def popup_muncul():

    return pixel_match(
        POPUP_X,
        POPUP_Y,
        POPUP_COLOR,
        10,
    )


def popup_stuck():

    return pixel_match(
        POPUP_STUCK_BLUE_X,
        POPUP_STUCK_BLUE_Y,
        POPUP_STUCK_BLUE_COLOR,
        10,
    )


# ============================================================
# STUCK PAGE
# ============================================================

def stuck_page_terdeteksi():

    return pixel_match(
        STUCK_XX,
        STUCK_YY,
        STUCK_COLOR,
        10,
    )


# ============================================================
# WAIT
# ============================================================

def wait_with_timeout(
    check_func,
    timeout=10,
    interval=0.3,
    label="",
):

    start = time.time()

    while True:

        emergency_stop_check()

        if check_func():

            print(
                f"✅ {label} terdeteksi"
            )

            return "SUCCESS"

        if time.time() - start >= timeout:

            print(
                f"⏱ TIMEOUT: {label}"
            )

            return "TIMEOUT"

        time.sleep(interval)


# ============================================================
# HANDLE STUCK
# ============================================================

def handle_stuck_page():

    if not stuck_page_terdeteksi():
        return False

    print(
        "⚠️ STUCK PAGE "
        "→ recovery"
    )

    pg.click(
        STUCK_X,
        STUCK_Y,
    )

    time.sleep(0.8)

    pg.click(
        TUTUP_X,
        TUTUP_Y,
    )

    time.sleep(0.5)

    return True


# ============================================================
# HANDLE POPUP
# ============================================================

def handle_popup():

    start = time.time()

    while time.time() - start < 1.5:

        emergency_stop_check()

        if popup_muncul():

            print(
                "📢 Popup terdeteksi"
            )

            pg.click(
                2159,
                976,
            )

            time.sleep(0.8)

            if not popup_stuck():

                pg.click(
                    POPUP_X,
                    POPUP_Y,
                )

                time.sleep(0.6)

            return True

        time.sleep(0.15)

    return False


# ============================================================
# HANDLE POPUP STUCK
# ============================================================

def handle_popup_stuck():

    if not popup_stuck():
        return False

    print(
        "⚠️ Popup stuck"
    )

    pg.click(
        1583,
        494,
    )

    time.sleep(0.6)

    return True


# ============================================================
# KAPASITAS
# ============================================================

def cek_kapasitas():

    start = time.time()

    while time.time() - start < 0.8:

        emergency_stop_check()

        if stuck_page_terdeteksi():

            print(
                "⚠️ Kapasitas penuh"
            )

            handle_stuck_page()

            return "KAPASITAS"

        time.sleep(0.15)

    return False


# ============================================================
# DATABASE - HISTORY
# ============================================================

def simpan_history(
    nama,
    nik,
    status="sukses",
):

    connection = get_db_connection()

    if connection is None:
        return False

    cursor = None

    try:

        cursor = connection.cursor()

        query = """
            INSERT INTO history_nik
            (nama, nik, status)
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (
                nama,
                nik,
                status,
            ),
        )

        connection.commit()

        print(
            f"📝 History tersimpan "
            f"| NIK: {nik} "
            f"| STATUS: {status}"
        )

        return True

    except Exception as e:

        print(
            f"❌ Gagal history: {e}"
        )

        connection.rollback()

        return False

    finally:

        if cursor:
            cursor.close()

        connection.close()


# ============================================================
# DATABASE - DATA UTAMA
# ============================================================

def simpan_data_utama(
    nama,
    nik,
    tempat_lahir,
    tanggal_lahir,
):

    connection = get_db_connection()

    if connection is None:
        return False

    cursor = None

    try:

        cursor = connection.cursor()

        query = """
            INSERT IGNORE INTO serumpun_data
            (
                nama,
                nik,
                tempat_lahir,
                tanggal_lahir
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                nama,
                nik,
                tempat_lahir,
                tanggal_lahir,
            ),
        )

        connection.commit()

        if cursor.rowcount == 1:

            print(
                "🟢 NIK baru "
                "→ masuk tabel utama"
            )

        else:

            print(
                "🟡 NIK sudah ada"
            )

        return True

    except Exception as e:

        print(
            f"❌ Database error: {e}"
        )

        connection.rollback()

        return False

    finally:

        if cursor:
            cursor.close()

        connection.close()


# ============================================================
# DATABASE - HASIL
# ============================================================

def simpan_hasil_proses(
    nama,
    nik,
    tempat_lahir,
    tanggal_lahir,
):

    print(
        "\n=============================="
    )
    print(
        "💾 MENYIMPAN HASIL"
    )
    print(
        "=============================="
    )

    history_ok = simpan_history(
        nama,
        nik,
        "sukses",
    )

    if not history_ok:

        print(
            "❌ History gagal"
        )

        return False

    utama_ok = simpan_data_utama(
        nama,
        nik,
        tempat_lahir,
        tanggal_lahir,
    )

    if not utama_ok:

        print(
            "❌ Data utama gagal"
        )

        return False

    print(
        "✅ Database selesai"
    )

    return True


# ============================================================
# PARSE TANGGAL
# ============================================================

def parse_tanggal(tanggal):

    if not tanggal:

        print(
            "❌ Tanggal kosong"
        )

        return None

    if isinstance(
        tanggal,
        datetime,
    ):

        dt = tanggal

    else:

        tanggal = str(
            tanggal
        ).strip()

        formats = [
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%Y-%m-%d",
            "%d-%m-%y",
            "%d/%m/%y",
        ]

        dt = None

        for fmt in formats:

            try:

                dt = datetime.strptime(
                    tanggal,
                    fmt,
                )

                break

            except ValueError:
                continue

        if dt is None:

            print(
                "❌ Format tanggal "
                f"tidak dikenali: {tanggal}"
            )

            return None

    return {
        "hari": dt.day,
        "bulan_angka": dt.month,
        "bulan": BULAN_INDONESIA[
            f"{dt.month:02d}"
        ],
        "tahun": dt.year,
    }


# ============================================================
# UMUR
# ============================================================

def hitung_umur(tanggal_lahir):

    data = parse_tanggal(
        tanggal_lahir
    )

    if not data:
        return None

    lahir = datetime(
        data["tahun"],
        data["bulan_angka"],
        data["hari"],
    ).date()

    hari_ini = datetime.now().date()

    umur = (
        hari_ini.year
        - lahir.year
    )

    if (
        hari_ini.month,
        hari_ini.day
    ) < (
        lahir.month,
        lahir.day
    ):

        umur -= 1

    print(
        f"🎂 Umur: {umur} tahun"
    )

    return umur


def cek_umur_valid(
    tanggal_lahir
):

    umur = hitung_umur(
        tanggal_lahir
    )

    if umur is None:

        return False

    if umur < 17:

        print(
            f"🚫 Umur {umur} "
            "→ di bawah 17"
        )

        return False

    if umur > 79:

        print(
            f"🚫 Umur {umur} "
            "→ di atas 79"
        )

        return False

    print(
        f"✅ Umur {umur} valid"
    )

    return True


# ============================================================
# PILIH HARI
# ============================================================

def pilih_hari(hari):

    pg.click(
        TANGGAL_DROPDOWN_X,
        TANGGAL_DROPDOWN_Y,
    )

    time.sleep(0.4)

    for _ in range(hari):

        pg.press("down")

        time.sleep(0.03)

    pg.press("enter")

    time.sleep(0.4)

    return True


# ============================================================
# PILIH BULAN
# ============================================================

def pilih_bulan(bulan):

    pg.click(
        BULAN_DROPDOWN_X,
        BULAN_DROPDOWN_Y,
    )

    time.sleep(0.4)

    for _ in range(bulan):

        pg.press("down")

        time.sleep(0.03)

    pg.press("enter")

    time.sleep(0.4)

    return True


# ============================================================
# PILIH TAHUN
# ============================================================

def pilih_tahun(tahun):

    if tahun > TAHUN_AWAL:

        print(
            "❌ Tahun di luar range"
        )

        return False

    pg.click(
        TAHUN_DROPDOWN_X,
        TAHUN_DROPDOWN_Y,
    )

    time.sleep(0.4)

    jumlah_down = (
        TAHUN_AWAL
        - tahun
        + 1
    )

    for _ in range(jumlah_down):

        pg.press("down")

        time.sleep(0.03)

    pg.press("enter")

    time.sleep(0.4)

    return True


# ============================================================
# ISI TANGGAL LAHIR
# ============================================================

def isi_tanggal_lahir(
    tanggal_lahir
):

    data = parse_tanggal(
        tanggal_lahir
    )

    if not data:
        return False

    if not pilih_hari(
        data["hari"]
    ):

        return False

    if not pilih_bulan(
        data["bulan_angka"]
    ):

        return False

    if not pilih_tahun(
        data["tahun"]
    ):

        return False

    print(
        "✅ Tanggal lahir berhasil"
    )

    return True


# ============================================================
# HANDLE UPDATE DATA
# ============================================================

def handle_update_data(
    nik,
    tempat_lahir,
    tanggal_lahir,
):

    print(
        "\n=============================="
    )
    print(
        "🟡 HANDLE UPDATE DATA"
    )
    print(
        "=============================="
    )

    time.sleep(0.5)

    # ==========================================
    # KLIK UPDATE SELANJUTNYA
    # ==========================================

    print(
        "🖱 Klik UPDATE SELANJUTNYA"
    )

    pg.click(
        UPDATE_SELANJUTNYA_X,
        UPDATE_SELANJUTNYA_Y,
    )

    time.sleep(0.8)

    # ==========================================
    # DETEKSI HALAMAN SETELAH KLIK
    # ==========================================

    status = deteksi_setelah_klik_update(
        timeout=5
    )

    print(
        f"📌 STATUS SETELAH UPDATE = {status}"
    )

    # ==========================================
    # LANGSUNG CEK PESANAN
    # ==========================================

    if status == "DIRECT_CEK_PESANAN":

        print(
            "🟢 Tidak perlu isi data update"
        )

        return "DIRECT_CEK_PESANAN"

    # ==========================================
    # LOGIN
    # ==========================================

    if status == "LOGIN":

        return "LOGIN"

    # ==========================================
    # STUCK
    # ==========================================

    if status == "STUCK":

        return "STUCK"

    # ==========================================
    # BUKAN HALAMAN UPDATE
    # ==========================================

    if status != "UPDATE_DATA":

        print(
            "❌ Halaman update tidak dikenali"
        )

        return "SKIP"

    # ==========================================
    # SEKARANG BARU ISI DATA
    # ==========================================

    print(
        "📝 Halaman update membutuhkan "
        "pengisian data"
    )

    # ------------------------------------------
    # TEMPAT LAHIR
    # ------------------------------------------

    pg.click(
        TEMPAT_LAHIR_X,
        TEMPAT_LAHIR_Y,
    )

    time.sleep(0.3)

    pg.write(
        str(tempat_lahir)
    )

    print(
        f"✅ Tempat lahir: "
        f"{tempat_lahir}"
    )

    # ------------------------------------------
    # TANGGAL LAHIR
    # ------------------------------------------

    if not isi_tanggal_lahir(
        tanggal_lahir
    ):

        print(
            "❌ Gagal isi tanggal lahir"
        )

        return "SKIP"

    time.sleep(0.5)

    # ------------------------------------------
    # SUBMIT UPDATE
    # ------------------------------------------

    pg.press("tab")

    time.sleep(0.4)

    pg.press("enter")

    time.sleep(0.5)

    pg.press("enter")

    time.sleep(0.8)

    # ------------------------------------------
    # POPUP UPDATE
    # ------------------------------------------

    hasil = wait_with_timeout(
        lambda: update_popup_ready(),
        timeout=10,
        label="POPUP UPDATE",
    )

    if hasil != "SUCCESS":

        print(
            "❌ Popup update "
            "tidak terdeteksi"
        )

        return "SKIP"

    pg.press("enter")

    time.sleep(0.8)

    print(
        "✅ Update data selesai"
    )

    return "OK"

def deteksi_setelah_klik_update(timeout=5):
    """
    Setelah tombol UPDATE_SELANJUTNYA diklik,
    tentukan apakah:
    
    1. langsung masuk CEK_PESANAN
    2. masuk halaman UPDATE DATA
    3. belum jelas
    """

    print(
        "\n🔎 DETEKSI SETELAH KLIK UPDATE"
    )

    start = time.time()

    while time.time() - start < timeout:

        emergency_stop_check()

        # ==========================================
        # PRIORITAS 1
        # LANGSUNG CEK PESANAN
        # ==========================================

        if cek_pesanan():

            print(
                "🟢 Setelah klik UPDATE → "
                "langsung CEK PESANAN"
            )

            return "DIRECT_CEK_PESANAN"

        # ==========================================
        # PRIORITAS 2
        # HALAMAN UPDATE DATA
        # ==========================================
        if pernyataan_update():
            print("Menuju Halaman Update Data")
            
            pg.press("enter")
            
            time.sleep(0.8)

        if update_page_ready():

            print(
                "🟡 Setelah klik UPDATE → "
                "HALAMAN UPDATE DATA"
            )

            return "UPDATE_DATA"

        # ==========================================
        # LOGIN
        # ==========================================

        if cek_login():

            print(
                "🔐 Login terdeteksi"
            )

            return "LOGIN"

        # ==========================================
        # STUCK
        # ==========================================

        if stuck_page_terdeteksi():

            print(
                "⚠️ STUCK terdeteksi"
            )

            return "STUCK"

        time.sleep(0.15)

    print(
        "⏱ Timeout deteksi setelah "
        "klik UPDATE"
    )

    return "UNKNOWN"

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
        if gagal_melakukan_transaksi2():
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

# ============================================================
# DETEKSI HALAMAN SETELAH SUBMIT NIK
# ============================================================

def deteksi_halaman_setelah_nik(
    timeout=3
):

    print(
        "\n=============================="
    )
    print(
        "🔎 DETEKSI HALAMAN"
    )
    print(
        "=============================="
    )

    start = time.time()

    while (
        time.time() - start
        < timeout
    ):

        emergency_stop_check()

        # --------------------------------
        # 1. TIDAK TERDAFTAR
        # --------------------------------

        if pelanggan_tidak_terdaftar(
            timeout=0.1
        ):

            return (
                "TIDAK_TERDAFTAR"
            )

        # --------------------------------
        # 2. NIB
        # --------------------------------

        if nib_terdeteksi():

            return "NIB"
        # --------------------------------
        # 2. NIB
        # --------------------------------

        if popup_muncul():
            print("📢 POPUP TERDETEKSI")

            handle_popup()
            time.sleep(0.5)
        
        if cek_data_meninggal():
            print(
                "⚠️ NIK meninggal"
            )

            pg.click(
                TUTUP_MENINGGAL_X,
                TUTUP_MENINGGAL_Y,
            )

            time.sleep(0.5)

            return "MENINGGAL"

        # --------------------------------
        # 3. UPDATE
        # --------------------------------

        if pernyataan_update():

            print(
                "🟡 UPDATE terdeteksi"
            )

            return "UPDATE"

        # --------------------------------
        # 4. LANGSUNG CEK PESANAN
        # --------------------------------

        if cek_pesanan():

            print(
                "🟢 Langsung "
                "CEK PESANAN"
            )

            return "CEK_PESANAN"

        # --------------------------------
        # 5. LOGIN
        # --------------------------------

        if cek_login():

            return "LOGIN"

        # --------------------------------
        # 6. STUCK
        # --------------------------------

        if stuck_page_terdeteksi():

            return "STUCK"

        time.sleep(0.1)

    return "UNKNOWN"


# ============================================================
# PROSES CEK PESANAN
# ============================================================

def proses_cek_pesanan(
    nama,
    nik,
    tempat_lahir,
    tanggal_lahir,
):

    print(
        "\n=============================="
    )
    print(
        "🛒 PROSES CEK PESANAN"
    )
    print(
        "=============================="
    )

    # --------------------------------
    # TUNGGU CEK PESANAN
    # --------------------------------

    hasil = wait_with_timeout(
        lambda: cek_pesanan(),
        timeout=10,
        label="CEK PESANAN",
    )

    if hasil != "SUCCESS":
        print("❌ CEK PESANAN timeout")
        return "RETRY"

    # --------------------------------
    # KLIK CEK PESANAN
    # --------------------------------

    pg.click(
        CEK_X,
        CEK_Y
    )

    time.sleep(0.5)

    # --------------------------------
    # TAB + ENTER
    # --------------------------------

    pg.press("tab")
    time.sleep(0.2)

    pg.press("enter")
    time.sleep(0.5)

    # --------------------------------
    # CAPTCHA
    # --------------------------------

    success = solve_captcha_with_retry()

    if not success:
        winsound.Beep(1500, 700)

        print("❌ CAPTCHA GAGAL TOTAL")

        return "CAPTCHA_GAGAL"

    # --------------------------------
    # CEK GAGAL TRANSAKSI
    # --------------------------------

    if gagal_melakukan_transaksi():

        print(
            "⚠️ Gagal melakukan transaksi"
        )

        pg.press("enter")
        time.sleep(0.5)

        return "GAGAL_TRANSAKSI"
    if gagal_melakukan_transaksi2():

        print(
            "⚠️ Gagal melakukan transaksi"
        )

        pg.press("enter")
        time.sleep(0.5)

        return "GAGAL_TRANSAKSI"

    # --------------------------------
    # SIMPAN HASIL — HANYA SEKALI
    # --------------------------------

    if not simpan_hasil_proses(
        nama,
        nik,
        tempat_lahir,
        tanggal_lahir
    ):

        print(
            "❌ Penyimpanan gagal"
        )

        return "DATABASE_ERROR"

    # --------------------------------
    # CEK LOGIN
    # --------------------------------

    if cek_login():

        print(
            "🔐 Login terdeteksi"
        )

        return "LOGIN"

    # --------------------------------
    # TUNGGU BACK
    # --------------------------------

    hasil = wait_with_timeout(
        lambda: pixel_match(
            BACK_X,
            BACK_Y,
            BACK_COLOR,
            10
        ),
        timeout=10,
        label="BACK BUTTON"
    )

    if hasil != "SUCCESS":

        print(
            "❌ BACK tidak muncul"
        )

        return "RETRY"

    # --------------------------------
    # KLIK BACK — HANYA SEKALI
    # --------------------------------

    pg.click(
        BACK_CLICK_X,
        BACK_CLICK_Y
    )

    time.sleep(0.7)

    print(
        "✅ BACK button clicked"
    )

    return "OK"

# ============================================================
# COPY CELL
# ============================================================

def copy_cell():

    pg.hotkey(
        "ctrl",
        "c",
    )

    time.sleep(0.25)

    return (
        pyperclip
        .paste()
        .strip()
    )


# ============================================================
# AMBIL DATA SPREADSHEET
# ============================================================

def ambil_data_spreadsheet():

    nama = copy_cell()

    time.sleep(0.2)

    pg.hotkey(
        "ctrl",
        "b",
    )

    pg.press("right")

    time.sleep(0.2)

    nik = copy_cell()

    pg.press("right")

    time.sleep(0.2)

    tempat_lahir = copy_cell()

    pg.press("right")

    time.sleep(0.2)

    tanggal_lahir = copy_cell()

    pg.press(
        "left",
        presses=3,
        interval=0.2,
    )

    if not cek_umur_valid(
        tanggal_lahir
    ):

        return "SKIP_UMUR"

    return {
        "nama": nama,
        "nik": nik,
        "tempat_lahir": tempat_lahir,
        "tanggal_lahir": tanggal_lahir,
    }


# ============================================================
# PINDAH DATA BERIKUTNYA
# ============================================================

def pindah_ke_data_berikutnya():

    print(
        "📊 Pindah ke baris berikutnya"
    )

    pg.click(
         871, 62
    )

    time.sleep(0.7)

    pg.press("down")

    time.sleep(0.3)

    print(
        "✅ Spreadsheet siap"
    )


# ============================================================
# SUBMIT NIK
# ============================================================

def submit_nik(nik):

    print(
        "\n📋 SUBMIT NIK"
    )

    pg.click(
        NIK_BOX_X,
        NIK_BOX_Y,
    )

    time.sleep(0.2)

    pg.hotkey(
        "ctrl",
        "a",
    )

    time.sleep(0.1)

    pg.write(
        str(nik),
        interval=0.02,
    )

    time.sleep(0.3)

    pg.press("tab")

    time.sleep(0.15)

    pg.press("enter")

    time.sleep(
        WAIT_AFTER_SUBMIT_NIK
    )

    print(
        "✅ NIK berhasil "
        "di-submit"
    )


# ============================================================
# HANDLE STATUS SETELAH SUBMIT NIK
# ============================================================

def handle_status_setelah_nik(
    status,
    nama,
    nik,
    tempat_lahir,
    tanggal_lahir,
):

    # ========================================================
    # TIDAK TERDAFTAR
    # ========================================================

    if status == "TIDAK_TERDAFTAR":

        print(
            "❌ Pelanggan tidak terdaftar"
        )

        pg.press("esc")

        time.sleep(0.4)

        return "NEXT"


    # ========================================================
    # NIB
    # ========================================================

    if status == "NIB":

        print(
            "⚠️ NIB merah"
        )

        pg.click(1594, 286)

        time.sleep(0.5)

        return "NEXT"


    # ========================================================
    # STUCK
    # ========================================================

    if status == "STUCK":

        print(
            "⚠️ Stuck page"
        )

        handle_stuck_page()

        return "NEXT"


    # ========================================================
    # LOGIN
    # ========================================================

    if status == "LOGIN":

        print(
            "🔐 Login diperlukan"
        )

        return "RETRY"


    # ========================================================
    # UPDATE
    # ========================================================

    if status == "UPDATE":

        print(
            "\n🟡 UPDATE TERDETEKSI"
        )

        hasil = handle_update_data(
            nik,
            tempat_lahir,
            tanggal_lahir,
        )

        print(
            f"📌 HASIL HANDLE UPDATE = {hasil}"
        )

        # ==========================================
        # UPDATE DATA BENAR-BENAR DIISI
        # ==========================================

        if hasil == "OK":

            print(
                "✅ Update data selesai"
            )

            return proses_cek_pesanan(
                nama,
                nik,
                tempat_lahir,
                tanggal_lahir,
            )

        # ==========================================
        # SETELAH KLIK UPDATE LANGSUNG CEK PESANAN
        # ==========================================

        if hasil == "DIRECT_CEK_PESANAN":

            print(
                "🟢 UPDATE tidak membutuhkan "
                "pengisian data"
            )

            return proses_cek_pesanan(
                nama,
                nik,
                tempat_lahir,
                tanggal_lahir,
            )

        # ==========================================
        # LOGIN
        # ==========================================

        if hasil == "LOGIN":

            return "LOGIN"

        # ==========================================
        # STUCK
        # ==========================================

        if hasil == "STUCK":

            handle_stuck_page()

            return "RETRY"

        # ==========================================
        # GAGAL
        # ==========================================

        print(
            "❌ Update gagal / status tidak dikenal"
        )
        pg.press("esc")

        return "NEXT"



    # ========================================================
    # LANGSUNG CEK PESANAN
    # ========================================================

    if status == "CEK_PESANAN":

        print(
            "\n🟢 LANGSUNG "
            "CEK PESANAN"
        )

        hasil_pesanan = (
            proses_cek_pesanan(
                nama,
                nik,
                tempat_lahir,
                tanggal_lahir,
            )
        )

        return hasil_pesanan


    # ========================================================
    # UNKNOWN
    # ========================================================

    if status == "UNKNOWN":

        print(
            "⚠️ Status halaman "
            "tidak dikenali"
        )

        return "RETRY"


    return "RETRY"


# ============================================================
# PROSES SATU DATA
# ============================================================

def proses_satu_data(data):

    nama = data["nama"]
    nik = data["nik"]
    tempat_lahir = data["tempat_lahir"]
    tanggal_lahir = data["tanggal_lahir"]

    print(
        "\n================================"
    )
    print(
        "📦 DATA YANG DIPROSES"
    )
    print(
        "================================"
    )

    print(
        f"Nama          : {nama}"
    )

    print(
        f"NIK           : {nik}"
    )

    print(
        f"Tempat Lahir  : {tempat_lahir}"
    )

    print(
        f"Tanggal Lahir : {tanggal_lahir}"
    )

    retry_count = 0

    while retry_count < MAX_RETRY_PAGE:

        emergency_stop_check()


        retry_count += 1

        print(
            f"\n🔄 Percobaan "
            f"{retry_count}/"
            f"{MAX_RETRY_PAGE}"
        )

        # --------------------------------
        # FOKUS KE FORM NIK
        # --------------------------------

        pg.click(
            2319,
            697,
        ) # KLIK CATAT PENJUALAN

        time.sleep(0.2)
        if stop_terdeteksi():

            print(
                "🛑 STOP signal"
            )

            return "STOP"

        # --------------------------------
        # SUBMIT NIK
        # --------------------------------

        submit_nik(nik)

        # --------------------------------
        # DETEKSI
        # --------------------------------

        status = (
            deteksi_halaman_setelah_nik(
                DETECTION_TIMEOUT
            )
        )

        print(
            f"📌 STATUS = {status}"
        )

        # --------------------------------
        # HANDLE
        # --------------------------------

        hasil = (
            handle_status_setelah_nik(
                status,
                nama,
                nik,
                tempat_lahir,
                tanggal_lahir,
            )
        )

        print(
            f"📌 HASIL = {hasil}"
        )

        # --------------------------------
        # NEXT DATA
        # --------------------------------

        if hasil == "NEXT":

            return "NEXT"

        # --------------------------------
        # SUCCESS
        # --------------------------------

        if hasil == "OK":

            return "NEXT"

        # --------------------------------
        # LOGIN
        # --------------------------------

        if hasil == "LOGIN":

            print(
                "🔐 Login ulang"
            )

            time.sleep(1)

            continue

        # --------------------------------
        # RETRY
        # --------------------------------

        if hasil == "RETRY":

            print(
                "🔄 Retry proses"
            )

            time.sleep(1)

            continue

        # --------------------------------
        # CAPTCHA GAGAL
        # --------------------------------

        if hasil == "CAPTCHA_GAGAL":

            print(
                "❌ CAPTCHA timeout/gagal"
            )

            winsound.Beep(
                1500,
                700,
            )

            return "NEXT"

        # --------------------------------
        # GAGAL TRANSAKSI
        # --------------------------------

        if hasil == "GAGAL_TRANSAKSI":

            print(
                "⚠️ Gagal transaksi"
            )

            return "NEXT"

        # --------------------------------
        # DATABASE ERROR
        # --------------------------------

        if hasil == "DATABASE_ERROR":

            print(
                "❌ Database error"
            )

            return "NEXT"

    print(
        "❌ Retry maksimal tercapai"
    )

    return "NEXT"


# ============================================================
# MAIN LOOP
# ============================================================

def main():

    print(
        "================================"
    )

    print(
        "🤖 BOT DIMULAI"
    )

    print(
        "================================"
    )

    print(
        "Bot mulai dalam 3 detik..."
    )

    time.sleep(3)

    i = 0

    while True:

        emergency_stop_check()

        if stop_terdeteksi():

            print(
                "🛑 STOP signal detected"
            )

            break

        i += 1

        print(
            "\n================================"
        )

        print(
            f"📊 MEMPROSES DATA KE-{i}"
        )

        print(
            "================================"
        )

        # ====================================================
        # AMBIL DATA
        # ====================================================

        data = (
            ambil_data_spreadsheet()
        )

        # ====================================================
        # UMUR TIDAK VALID
        # ====================================================

        if data == "SKIP_UMUR":

            print(
                "⏭️ Umur tidak valid "
                "→ data berikutnya"
            )

            pindah_ke_data_berikutnya()

            continue

        # ====================================================
        # DATA GAGAL
        # ====================================================

        if not data:

            print(
                "❌ Gagal mengambil data"
            )

            break

        # ====================================================
        # PROSES
        # ====================================================

        hasil = proses_satu_data(
            data
        )

        # ====================================================
        # STOP
        # ====================================================

        if hasil == "STOP":

            break

        # ====================================================
        # PINDAH BARIS
        # ====================================================

        pindah_ke_data_berikutnya()

        print(
            f"✅ SELESAI DATA KE-{i}"
        )

        time.sleep(0.5)

    print(
        "\n================================"
    )

    print(
        "✅ BOT SELESAI"
    )

    print(
        "================================"
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        print(
            "\n🛑 Program dihentikan "
            "oleh pengguna"
        )

    except SystemExit:

        print(
            "\n🛑 Program dihentikan"
        )

    except Exception as e:

        print(
            "\n❌ ERROR FATAL:"
        )

        print(e)

        raise
