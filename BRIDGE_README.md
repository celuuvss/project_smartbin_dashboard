# Smart Waste Sorting System - Bridge Integration

## 📋 Daftar File

### File Baru

- **`bridge.py`** - Serial bridge untuk komunikasi ESP32 + kamera + klasifikasi
- **`captures/`** - Folder untuk menyimpan hasil capture dari kamera

### File yang Dimodifikasi

- **`app.py`** - Ditambahkan import threading dan bridge_main, serta fungsi start_bridge()
- **`requirements.txt`** - Ditambahkan dependencies: pyserial dan opencv-python

---

## 🚀 Cara Menggunakan

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Konfigurasi Serial Port

Edit file `bridge.py` di bagian KONFIGURASI:

```python
SERIAL_PORT = "COM3"  # Ubah sesuai port ESP32 Anda
BAUD_RATE = 115200   # Sesuaikan dengan konfigurasi ESP32
CAMERA_INDEX = 0      # 0 untuk kamera default laptop
```

**Untuk menemukan port ESP32:**

- **Windows**: Buka Device Manager → Ports (COM & LPT) → lihat port Arduino/ESP32
- **Linux**: `ls /dev/tty*` atau `dmesg | grep tty`

### 3. Jalankan Flask + Bridge

```bash
python app.py
```

Aplikasi akan:

- ✅ Menjalankan Flask web server di `http://localhost:5000`
- ✅ Menjalankan bridge sebagai **daemon background thread**
- ✅ Bridge siap menerima perintah `"CAPTURE"` dari ESP32

---

## 🔄 Alur Kerja Bridge

```
ESP32 (via Serial)
    ↓
    └─→ Kirim "CAPTURE"
         ↓
    [bridge.py]
    ├─ Tangkap gambar dari kamera (OpenCV)
    ├─ Simpan ke captures/ dengan timestamp
    ├─ Klasifikasi (random.choice: ORGANIC / NON_ORGANIC)
    └─ Kirim "RESULT:ORGANIC" atau "RESULT:NON_ORGANIC" kembali
         ↓
    ESP32 menerima hasil
```

---

## 📁 Struktur Folder Captures

Setiap kali menerima perintah CAPTURE dari ESP32, bridge akan menyimpan gambar dengan format:

```
captures/
├── capture_20260708_210315.jpg  (Timestamp: YYYYMMDD_HHMMSS)
├── capture_20260708_210420.jpg
└── capture_20260708_210525.jpg
```

---

## 🔧 Fitur Bridge

### Fungsi-Fungsi Utama

| Fungsi                        | Deskripsi                                                  |
| ----------------------------- | ---------------------------------------------------------- |
| `setup_captures_folder()`     | Membuat folder `captures/` jika belum ada                  |
| `capture_image_from_camera()` | Mengambil frame dari kamera via OpenCV                     |
| `classify_waste(frame)`       | Klasifikasi sampah (placeholder random, siap untuk YOLOv8) |
| `open_serial_connection()`    | Membuka koneksi serial ke ESP32                            |
| `read_from_esp32(ser)`        | Membaca perintah dari ESP32                                |
| `send_to_esp32(ser, message)` | Mengirim hasil ke ESP32                                    |
| `bridge_main()`               | Loop utama bridge                                          |

### Protokol Serial

**Dari ESP32 ke Python:**

```
CAPTURE
```

**Dari Python ke ESP32:**

```
RESULT:ORGANIC
RESULT:NON_ORGANIC
RESULT:ERROR
```

---

## 🔄 Threading & Daemon

Bridge berjalan sebagai **daemon thread**:

```python
bridge_thread = threading.Thread(target=bridge_main, daemon=True)
bridge_thread.start()
```

**Keuntungan:**

- ✅ Flask tetap responsif (tidak terblokir)
- ✅ Operasi serial dan kamera berjalan di background
- ✅ Thread otomatis berhenti saat Flask dihentikan (Ctrl+C)
- ✅ Tidak perlu manage lifecycle thread secara manual

---

## 📝 Log Output

Saat aplikasi berjalan, Anda akan melihat log seperti:

```
[APP] Memulai bridge thread...
[APP] Bridge thread sudah berjalan di background.
[BRIDGE] ========================================
[BRIDGE] Starting Smart Waste Sorting Bridge...
[BRIDGE] ========================================
[BRIDGE] Folder 'captures' sudah ada.
[BRIDGE] Berhasil terhubung ke ESP32 di COM3 @ 115200 baud
[BRIDGE] Menunggu perintah dari ESP32...
[BRIDGE] [RX] CAPTURE
[BRIDGE] Perintah CAPTURE diterima!
[BRIDGE] Gambar berhasil disimpan: captures/capture_20260708_210315.jpg
[BRIDGE] Klasifikasi: ORGANIC
[BRIDGE] [TX] RESULT:ORGANIC
```

---

## 🚧 Upgrade ke YOLOv8 (Nanti)

Untuk mengganti klasifikasi random dengan YOLOv8, cukup modifikasi fungsi `classify_waste()`:

```python
def classify_waste(frame):
    """Klasifikasi menggunakan YOLOv8"""
    try:
        from ultralytics import YOLO

        model = YOLO("yolov8n.pt")  # atau model custom Anda
        results = model(frame)

        # Parse hasil YOLO
        for result in results:
            # Extract predictions...
            pass

        return classification
    except Exception as e:
        print(f"[BRIDGE] [ERROR] YOLOv8 error: {e}")
        return "UNKNOWN"
```

---

## ⚠️ Troubleshooting

### Serial Port Tidak Terbuka

**Error:** `[BRIDGE] [ERROR] Gagal membuka serial port COM3`

**Solusi:**

- Pastikan ESP32 sudah terkoneksi USB
- Check port di Device Manager (Windows) atau `dmesg` (Linux)
- Update konfigurasi `SERIAL_PORT` di `bridge.py`
- Cek baud rate di kode ESP32, harus sama dengan `BAUD_RATE` di `bridge.py`

### Kamera Tidak Terdeteksi

**Error:** `[BRIDGE] [ERROR] Gagal membuka kamera!`

**Solusi:**

- Pastikan kamera laptop working
- Test dengan: `python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"`
- Jika tidak detect, coba ubah `CAMERA_INDEX` dari 0 ke 1, 2, dst

### Flask Error saat Import Bridge

**Error:** `ModuleNotFoundError: No module named 'bridge'`

**Solusi:**

- Pastikan `bridge.py` ada di folder yang sama dengan `app.py`
- Run command dari folder project root: `python app.py`

---

## 📚 Referensi

- **PySerial Docs**: https://pyserial.readthedocs.io/
- **OpenCV Docs**: https://docs.opencv.org/
- **Flask Docs**: https://flask.palletsprojects.com/
- **YOLOv8 Docs**: https://docs.ultralytics.com/

---

## ✅ Checklist Setup

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Ubah `SERIAL_PORT` di `bridge.py` sesuai port ESP32 Anda
- [ ] Ubah `BAUD_RATE` di `bridge.py` jika berbeda
- [ ] Ubah `CAMERA_INDEX` jika kamera tidak terdeteksi
- [ ] Jalankan: `python app.py`
- [ ] Kirim perintah `"CAPTURE"` dari ESP32 via serial
- [ ] Verifikasi gambar tersimpan di folder `captures/`
- [ ] Verifikasi log output menunjukkan klasifikasi berhasil

---

Good luck! 🎯
