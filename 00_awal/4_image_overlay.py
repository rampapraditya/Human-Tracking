import cv2
import numpy as np
import time

# 1. Inisialisasi Kamera Webcam
cap = cv2.VideoCapture(0)

# Load logo dengan parameter cv2.IMREAD_UNCHANGED agar channel alpha terbaca
logo = cv2.imread('logo.png', cv2.IMREAD_UNCHANGED)

# Variabel pembantu animasi & teks
prev_time = 0
counter = 0

print("🎥 Mengaktifkan Dashboard Kamera... Tekan 'q' untuk keluar.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Efek Cermin (Mirroring)
    frame = cv2.flip(frame, 1)
    h_bg, w_bg, _ = frame.shape
    
    # Skala counter untuk efek visual angka bergerak (simulasi kecepatan/RPM)
    counter += 1
    kecepatan_simulasi = 60 + int(15 * np.sin(counter / 20)) # Bergerak naik turun antara 45-75
    rpm_simulasi = 4 + (np.sin(counter / 15) * 0.5)

    # --- 2. DEFINISI WARNA DASHBOARD MODERN ---
    WARNA_PUTIH = (245, 245, 245)      # Putih bersih (BGR)
    WARNA_ABU_TUA = (40, 40, 40)       # Untuk bayangan kotak/teks belakang
    WARNA_BIRU_MINT = (230, 180, 50)   # Aksen biru muda es/mint (BGR)

    # --- 3. OVERLAY LOGO (Pojok Kanan Atas) ---
    if logo is not None:
        h_logo, w_logo = logo.shape[:2]
        tinggi_baru = 45
        lebar_baru = int(tinggi_baru * (w_logo / h_logo))
        logo_resized = cv2.resize(logo, (lebar_baru, tinggi_baru))

        y_mulai, y_selesai = 25, 25 + tinggi_baru
        x_mulai, x_end = w_bg - lebar_baru - 25, w_bg - 25

        # Cek jumlah channel pada dimensi ke-3 matriks gambar logo (index ke-2)
        if len(logo_resized.shape) == 3 and logo_resized.shape[2] == 4:
            # Pisahkan channel warna (BGR) dan alpha mask
            bgr_overlay = logo_resized[:, :, :3]
            alpha_mask = logo_resized[:, :, 3] / 255.0
            roi_bg = frame[y_mulai:y_selesai, x_mulai:x_end]
            
            # Blending matriks secara proporsional
            for c in range(3):
                roi_bg[:, :, c] = (alpha_mask * bgr_overlay[:, :, c] + (1.0 - alpha_mask) * roi_bg[:, :, c])
            frame[y_mulai:y_selesai, x_mulai:x_end] = roi_bg
        else:
            # Jika gambar berekstensi PNG 4 channel tapi masuk sini, potong paksa menjadi 3 channel (BGR)
            if len(logo_resized.shape) == 3 and logo_resized.shape[2] == 4:
                frame[y_mulai:y_selesai, x_mulai:x_end] = logo_resized[:, :, :3]
            else:
                frame[y_mulai:y_selesai, x_mulai:x_end] = logo_resized

    # --- 4. PANEL PANEL UTAMA (Gaya Spidometer Digital) ---
    titik_tengah_x = w_bg // 2
    
    # A. Garis Pembatas Atas Estetik (Header Bar)
    cv2.line(frame, (30, 85), (w_bg - 30, 85), WARNA_PUTIH, 1, cv2.LINE_AA)
    
    # B. Indikator Siku Sudut Kamera (Minimalis)
    panjang_siku = 15
    margin = 25
    # Atas Kiri
    cv2.line(frame, (margin, margin), (margin + panjang_siku, margin), WARNA_PUTIH, 2)
    cv2.line(frame, (margin, margin), (margin, margin + panjang_siku), WARNA_PUTIH, 2)
    # Atas Kanan
    cv2.line(frame, (w_bg - margin, margin), (w_bg - margin - panjang_siku, margin), WARNA_PUTIH, 2)
    cv2.line(frame, (w_bg - margin, margin), (w_bg - margin, margin + panjang_siku), WARNA_PUTIH, 2)
    # Bawah Kiri
    cv2.line(frame, (margin, h_bg - margin), (margin + panjang_siku, h_bg - margin), WARNA_PUTIH, 2)
    cv2.line(frame, (margin, h_bg - margin), (margin, h_bg - margin - panjang_siku), WARNA_PUTIH, 2)
    # Bawah Kanan
    cv2.line(frame, (w_bg - margin, h_bg - margin), (w_bg - margin - panjang_siku, h_bg - margin), WARNA_PUTIH, 2)
    cv2.line(frame, (w_bg - margin, h_bg - margin), (w_bg - margin, h_bg - margin - panjang_siku), WARNA_PUTIH, 2)

    # C. Lengkungan RPM/Speed Arc (Busur Lingkaran di Pojok Bawah Kiri)
    cv2.ellipse(frame, (90, h_bg - 70), (50, 50), 0, 180, 360, WARNA_ABU_TUA, 6, cv2.LINE_AA)
    sudut_aktif = 180 + int(180 * (kecepatan_simulasi / 120))
    cv2.ellipse(frame, (90, h_bg - 70), (50, 50), 0, 180, sudut_aktif, WARNA_BIRU_MINT, 6, cv2.LINE_AA)

    # --- 5. DATA TEKS DIGITAL (HUD INSTRUMEN) ---
    current_time = time.time()
    fps = int(1 / (current_time - prev_time)) if (current_time - prev_time) > 0 else 0
    prev_time = current_time

    # Header Informasi Kiri Atas
    cv2.putText(frame, "SYSTEM READY", (35, 52), cv2.FONT_HERSHEY_DUPLEX, 0.6, WARNA_PUTIH, 1, cv2.LINE_AA)
    cv2.putText(frame, f"FPS: {fps} | TEMP: 32C", (35, 73), cv2.FONT_HERSHEY_SIMPLEX, 0.4, WARNA_BIRU_MINT, 1, cv2.LINE_AA)

    # Header Informasi Kanan Atas
    cv2.putText(frame, "GEAR: D", (w_bg - 210, 55), cv2.FONT_HERSHEY_DUPLEX, 0.6, WARNA_PUTIH, 1, cv2.LINE_AA)

    # Kluster Spidometer Tengah-Bawah
    cv2.putText(frame, str(kecepatan_simulasi), (titik_tengah_x - 30, h_bg - 60), 
                cv2.FONT_HERSHEY_DUPLEX, 1.5, WARNA_PUTIH, 2, cv2.LINE_AA)
    cv2.putText(frame, "km/h", (titik_tengah_x - 18, h_bg - 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, WARNA_BIRU_MINT, 1, cv2.LINE_AA)

    # Data Status di Pojok Bawah Kiri
    cv2.putText(frame, f"RPM: {rpm_simulasi:.1f}k", (45, h_bg - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.45, WARNA_PUTIH, 1, cv2.LINE_AA)

    # Data Status Konsumsi Bahan Bakar / Baterai di Pojok Bawah Kanan
    cv2.rectangle(frame, (w_bg - 140, h_bg - 60), (w_bg - 40, h_bg - 50), WARNA_ABU_TUA, -1)
    cv2.rectangle(frame, (w_bg - 140, h_bg - 60), (w_bg - 60, h_bg - 50), WARNA_PUTIH, -1)
    cv2.putText(frame, "E", (w_bg - 155, h_bg - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.4, WARNA_PUTIH, 1, cv2.LINE_AA)
    cv2.putText(frame, "F", (w_bg - 33, h_bg - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.4, WARNA_PUTIH, 1, cv2.LINE_AA)
    cv2.putText(frame, "FUEL LEVEL", (w_bg - 122, h_bg - 33), cv2.FONT_HERSHEY_SIMPLEX, 0.4, WARNA_BIRU_MINT, 1, cv2.LINE_AA)

    # --- 6. TAMPILKAN JENDELA DASHBOARD ---
    cv2.imshow("Modern Vehicle Dashboard HUD", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
