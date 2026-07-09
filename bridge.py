"""
bridge.py
Serial Bridge untuk Smart Waste Sorting System - Komunikasi ESP32 + Kamera + Klasifikasi

Fungsi:
- Menghubungkan ke ESP32 DevKit via Serial
- Menangkap perintah "CAPTURE" dari ESP32
- Mengambil gambar dari kamera laptop (OpenCV)
- Melakukan klasifikasi sampah (placeholder dengan random choice)
- Mengirim hasil klasifikasi kembali ke ESP32 via Serial
"""

import serial
import cv2
import random
import os
from datetime import datetime
import time
import threading
import database as db

# ============================================================================
# KONFIGURASI
# ============================================================================

SERIAL_PORT = "COM12"  # Ganti sesuai port ESP32 Anda (Windows: COM3, Linux: /dev/ttyUSB0)
BAUD_RATE = 115200   # Sesuaikan dengan kecepatan baud di ESP32
CAMERA_INDEX = 0      # 0 untuk kamera default laptop | 1 untuk web cam biasanya

BASE_DIR = os.path.dirname(__file__)
CAPTURES_FOLDER = os.path.join(BASE_DIR, "static", "captures")

# ============================================================================
# SETUP FOLDER
# ============================================================================

def setup_captures_folder():
    """Buat folder static/captures jika belum ada."""
    os.makedirs(CAPTURES_FOLDER, exist_ok=True)
    print(f"[BRIDGE] Folder '{CAPTURES_FOLDER}' siap digunakan.")


# ============================================================================
# FUNGSI KAMERA
# ============================================================================

def capture_image_from_camera():
    """
    Mengambil satu frame dari kamera laptop menggunakan OpenCV.
    
    Returns:
        tuple: (frame, filename, gambar_url) jika berhasil, (None, None, None) jika gagal
    """
    try:
        cap = cv2.VideoCapture(CAMERA_INDEX)
        
        if not cap.isOpened():
            print("[BRIDGE] [ERROR] Gagal membuka kamera!")
            return None, None, None
        
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            print("[BRIDGE] [ERROR] Gagal menangkap frame dari kamera!")
            return None, None, None
        
        # Buat nama file dengan timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"capture_{timestamp}.jpg"
        filepath = os.path.join(CAPTURES_FOLDER, filename)
        gambar_url = f"/static/captures/{filename}"
        
        # Simpan gambar
        cv2.imwrite(filepath, frame)
        print(f"[BRIDGE] Gambar berhasil disimpan: {filepath}")
        
        return frame, filename, gambar_url
    
    except Exception as e:
        print(f"[BRIDGE] [ERROR] Exception saat capture kamera: {e}")
        return None, None, None


# ============================================================================
# FUNGSI KLASIFIKASI
# ============================================================================

def classify_waste(frame=None):
    """
    Melakukan klasifikasi sampah.
    
    Saat ini: menggunakan random.choice sebagai placeholder.
    Nanti bisa diganti dengan YOLOv8 atau model lainnya.
    
    Args:
        frame: Frame dari kamera (opsional, untuk keperluan ML nanti)
    
    Returns:
        tuple: (classification, confidence)
    """
    try:
        # TODO: Nanti ganti dengan YOLOv8 atau model ML lainnya
        classification = random.choice(["ORGANIC", "NON_ORGANIC"])
        confidence = round(random.uniform(88.0, 99.9), 1)
        print(f"[BRIDGE] Klasifikasi: {classification}")
        return classification, confidence
    
    except Exception as e:
        print(f"[BRIDGE] [ERROR] Exception saat klasifikasi: {e}")
        return "UNKNOWN", 0.0


# ============================================================================
# FUNGSI SERIAL COMMUNICATION
# ============================================================================

def open_serial_connection(port, baud_rate):
    """
    Membuka koneksi serial ke ESP32.
    
    Args:
        port (str): Port serial (COM3, /dev/ttyUSB0, dll)
        baud_rate (int): Kecepatan baud
    
    Returns:
        serial.Serial: Objek serial jika berhasil, None jika gagal
    """
    try:
        ser = serial.Serial(port, baud_rate, timeout=1)
        print(f"[BRIDGE] Berhasil terhubung ke ESP32 di {port} @ {baud_rate} baud")
        return ser
    
    except Exception as e:
        print(f"[BRIDGE] [ERROR] Gagal membuka serial port {port}: {e}")
        return None


def read_from_esp32(ser):
    """
    Membaca data dari ESP32 via serial.
    
    Args:
        ser (serial.Serial): Objek serial connection
    
    Returns:
        str: String yang diterima (atau None jika timeout)
    """
    try:
        if ser and ser.in_waiting > 0:
            line = ser.readline().decode('utf-8').strip()
            if line:
                print(f"[BRIDGE] [RX] {line}")
                return line
    except Exception as e:
        print(f"[BRIDGE] [ERROR] Exception saat membaca serial: {e}")
    
    return None


def send_to_esp32(ser, message):
    """
    Mengirim pesan ke ESP32 via serial.
    
    Args:
        ser (serial.Serial): Objek serial connection
        message (str): Pesan yang akan dikirim
    
    Returns:
        bool: True jika berhasil, False jika gagal
    """
    try:
        if ser and ser.is_open:
            ser.write((message + "\n").encode('utf-8'))
            print(f"[BRIDGE] [TX] {message}")
            return True
    except Exception as e:
        print(f"[BRIDGE] [ERROR] Exception saat mengirim ke serial: {e}")
    
    return False


# ============================================================================
# FUNGSI UTAMA BRIDGE (VERSI DIPERBAIKI)
# ============================================================================

def bridge_main():
    print("[BRIDGE] ========================================")
    print("[BRIDGE] Starting Smart Waste Sorting Bridge...")
    print("[BRIDGE] ========================================")
    
    setup_captures_folder()
    db.init_db()
    
    ser = open_serial_connection(SERIAL_PORT, BAUD_RATE)
    
    if not ser:
        print("[BRIDGE] [ERROR] Tidak bisa membuka koneksi serial.")
        return
    
    print("[BRIDGE] Menunggu perintah CAPTURE dari ESP32...")
    
    try:
        while True:
            command = read_from_esp32(ser)
            
            if command:
                # === PERBAIKAN UTAMA: Hanya proses jika persis "CAPTURE" ===
                command_clean = command.strip().upper()
                
                if command_clean == "CAPTURE":
                    print("[BRIDGE] Perintah CAPTURE diterima!")
                    
                    frame, filename, gambar_url = capture_image_from_camera()
                    
                    if frame is not None:
                        classification, confidence = classify_waste(frame)
                        if classification == "ORGANIC":
                            jenis = "Organik"
                        else:
                            jenis = "Anorganik"

                        db.simpan_klasifikasi("Sampah Terdeteksi", jenis, confidence, gambar_url)
                        db.buat_notifikasi(
                            "success",
                            f"Objek Baru Terdeteksi: {jenis}",
                            f"Sampah terdeteksi sebagai {jenis} dengan confidence {confidence:.1f}%."
                        )
                        send_to_esp32(ser, classification)   # Langsung kirim "ORGANIC" atau "NON_ORGANIC"
                        print(f"[BRIDGE] Capture selesai: {filename} -> {classification} ({confidence:.1f}%)")
                    else:
                        send_to_esp32(ser, "RESULT:ERROR")
                        print("[BRIDGE] [ERROR] Gagal capture gambar")
                
                # Abaikan semua data lain (level sensor, status, dll)
                # Tidak perlu print "Perintah tidak dikenali" untuk setiap baris
            
            time.sleep(0.05)   # Delay lebih kecil biar lebih responsif
    
    except KeyboardInterrupt:
        print("[BRIDGE] Bridge dihentikan oleh user.")
    
    except Exception as e:
        print(f"[BRIDGE] [ERROR] Exception di bridge_main: {e}")
    
    finally:
        if ser and ser.is_open:
            ser.close()
            print("[BRIDGE] Serial connection ditutup.")


# ============================================================================
# ENTRY POINT (untuk testing standalone)
# ============================================================================

if __name__ == "__main__":
    bridge_main()
