"""
database.py
Helper SQLite untuk SmartBin Dashboard dengan 2 kategori saja:
Organik dan Anorganik.
"""

import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "smartbin.db")


def _ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def get_conn():
    _ensure_data_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _table_columns(cur, table_name):
    rows = cur.execute(f"PRAGMA table_info({table_name})").fetchall()
    return [row[1] for row in rows]


def _ensure_kapasitas_schema(cur):
    desired_columns = ["id", "waktu", "organik", "anorganik"]
    current_columns = _table_columns(cur, "kapasitas_log")

    if not current_columns:
        cur.execute("""
            CREATE TABLE kapasitas_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                waktu TEXT NOT NULL,
                organik INTEGER NOT NULL,
                anorganik INTEGER NOT NULL
            )
        """)
        return

    if current_columns == desired_columns:
        return

    cur.execute("DROP TABLE IF EXISTS kapasitas_log_old")
    cur.execute("ALTER TABLE kapasitas_log RENAME TO kapasitas_log_old")
    cur.execute("""
        CREATE TABLE kapasitas_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            waktu TEXT NOT NULL,
            organik INTEGER NOT NULL,
            anorganik INTEGER NOT NULL
        )
    """)

    old_columns = set(_table_columns(cur, "kapasitas_log_old"))
    if {"waktu", "organik", "anorganik"}.issubset(old_columns):
        cur.execute("""
            INSERT INTO kapasitas_log (waktu, organik, anorganik)
            SELECT waktu, organik, anorganik
            FROM kapasitas_log_old
            ORDER BY id
        """)

    cur.execute("DROP TABLE kapasitas_log_old")


def init_db():
    """Membuat tabel jika belum ada dan menyesuaikan schema kapasitas lama."""
    conn = get_conn()
    cur = conn.cursor()

    _ensure_kapasitas_schema(cur)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS klasifikasi_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            waktu TEXT NOT NULL,
            nama_objek TEXT NOT NULL,
            jenis TEXT NOT NULL,
            confidence REAL NOT NULL,
            gambar_url TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifikasi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            waktu TEXT NOT NULL,
            tipe TEXT NOT NULL,
            judul TEXT NOT NULL,
            pesan TEXT NOT NULL,
            dibaca INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def simpan_kapasitas(organik, anorganik):
    conn = get_conn()
    conn.execute(
        "INSERT INTO kapasitas_log (waktu, organik, anorganik) VALUES (?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), organik, anorganik),
    )
    conn.commit()
    conn.close()


def ambil_kapasitas_terbaru():
    conn = get_conn()
    row = conn.execute("SELECT * FROM kapasitas_log ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return dict(row) if row else None


def ambil_kapasitas_history(limit=24):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM kapasitas_log ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in reversed(rows)]


def simpan_klasifikasi(nama_objek, jenis, confidence, gambar_url):
    conn = get_conn()
    conn.execute(
        "INSERT INTO klasifikasi_log (waktu, nama_objek, jenis, confidence, gambar_url) VALUES (?, ?, ?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), nama_objek, jenis, confidence, gambar_url),
    )
    conn.commit()
    conn.close()


def ambil_klasifikasi_terbaru(limit=6):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM klasifikasi_log ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def buat_notifikasi(tipe, judul, pesan):
    conn = get_conn()
    conn.execute(
        "INSERT INTO notifikasi (waktu, tipe, judul, pesan) VALUES (?, ?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), tipe, judul, pesan),
    )
    conn.commit()
    conn.close()


def ambil_notifikasi_terbaru(limit=6):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM notifikasi ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]
