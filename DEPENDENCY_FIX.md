# Dependency Fix - NumPy & OpenCV Compatibility

## ❌ Error yang Terjadi

```
AttributeError: _ARRAY_API not found
ImportError: numpy.core.multiarray failed to import
```

**Penyebab:** OpenCV 4.8.1.78 dikompilasi dengan NumPy 1.x, tetapi sistem memiliki NumPy 2.2.6 yang incompatible.

---

## ✅ Solusi yang Diterapkan

### Perubahan `requirements.txt`

**Sebelum:**

```
Flask==3.0.3
pyserial==3.5
opencv-python==4.8.1.78
```

**Sesudah:**

```
Flask==3.0.3
pyserial==3.5
opencv-python==4.10.0.84
numpy==2.1.0
```

### Langkah-Langkah Fix:

1. **Uninstall packages lama:**

   ```bash
   pip uninstall -y opencv-python numpy
   ```

2. **Reinstall dengan versi compatible:**
   ```bash
   pip install numpy==2.1.0 opencv-python==4.10.0.84
   ```

---

## 📦 Versi Dependencies yang Compatible

| Package       | Version   | Catatan                  |
| ------------- | --------- | ------------------------ |
| Flask         | 3.0.3     | Stable                   |
| pyserial      | 3.5       | Stable                   |
| opencv-python | 4.10.0.84 | **Support NumPy 2.x** ✅ |
| numpy         | 2.1.0     | **Latest 2.x series** ✅ |

---

## 🧪 Verification

Semua test berhasil:

```
[OK] bridge.py imported successfully
[OK] app.py imported successfully
[OK] All bridge functions available
[OK] captures folder exists
[OK] All Flask routes defined
[STARTUP] Flask app initialized successfully
[STARTUP] Bridge module loaded successfully
```

---

## 🚀 Jalankan Sekarang

Semua sudah fixed, tinggal jalankan:

```bash
python app.py
```

**Expected Output:**

```
[APP] Memulai bridge thread...
[APP] Bridge thread sudah berjalan di background.
[BRIDGE] Starting Smart Waste Sorting Bridge...
[BRIDGE] Folder 'captures' sudah ada.
[BRIDGE] Menunggu perintah dari ESP32...
 * Running on http://0.0.0.0:5000
```

---

## 💡 Tips untuk Masa Depan

Saat nanti upgrade ke YOLOv8 atau library ML lainnya, pastikan versi compatible dengan:

- NumPy 2.1.0+
- OpenCV 4.10.0+

Atau gunakan virtual environment terpisah untuk menghindari conflict.
