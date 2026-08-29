import cv2
import mediapipe as mp
import os
import numpy as np

# 1. Inisialisasi MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7, max_num_hands=1)

# 2. Load semua gambar portrait secara proporsional ke dalam dictionary
images_dict = {}
# Tentukan tinggi gambar overlay yang diinginkan (misal 200 piksel)
TINGGI_OVERLAY = 200 

for i in range(6):
    file_name = f"{i}.png"
    if os.path.exists(file_name):
        img = cv2.imread(file_name)
        if img is not None:
            # Ambil dimensi asli gambar portrait Anda
            h_asli, w_asli, _ = img.shape
            # Hitung rasio lebar agar proporsional terhadap tinggi yang baru
            rasio = w_asli / h_asli
            lebar_baru = int(TINGGI_OVERLAY * rasio)
            
            # Di-resize dengan mempertahankan rasio portrait aslinya
            images_dict[i] = cv2.resize(img, (lebar_baru, TINGGI_OVERLAY))
            print(f"✅ BERHASIL: File {file_name} dimuat dengan ukuran {lebar_baru}x{TINGGI_OVERLAY}")
        else:
            images_dict[i] = None
    else:
        print(f"❌ ERROR: File {file_name} tidak ditemukan!")
        images_dict[i] = None

# Ambil input video dari Webcam
cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    gambar_aktif = None 
    nama_gestur = "Mencari Tangan..."

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            status_jari = []

            # --- LOGIKA JEMPOL (Jarak ke pangkal kelingking titik 17) ---
            thumb_tip = np.array([hand_landmarks.landmark[4].x, hand_landmarks.landmark[4].y])
            thumb_base = np.array([hand_landmarks.landmark[2].x, hand_landmarks.landmark[2].y])
            pinky_base = np.array([hand_landmarks.landmark[17].x, hand_landmarks.landmark[17].y])
            
            jarak_jempol = np.linalg.norm(thumb_tip - pinky_base)
            jarak_referensi = np.linalg.norm(thumb_base - pinky_base)

            if jarak_jempol > jarak_referensi * 0.85:
                status_jari.append(1) # Jempol Terbuka
            else:
                status_jari.append(0) # Jempol Tekuk

            # --- LOGIKA 4 JARI LAINNYA (Vertikal Y) ---
            tip_ids = [8, 12, 16, 20]
            for tip in tip_ids:
                if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
                    status_jari.append(1) # Jari Terbuka
                else:
                    status_jari.append(0) # Jari Tekuk

            # --- MATCHING POLA JARI (Format: [Jempol, Telunjuk, Tengah, Manis, Kelingking]) ---
            if status_jari == [0, 0, 0, 0, 0]:
                gambar_aktif = 0
                nama_gestur = "Genggam (0)"
            elif status_jari == [0, 1, 0, 0, 0]:
                gambar_aktif = 1
                nama_gestur = "Telunjuk (1)"
            elif status_jari == [0, 1, 1, 0, 0]:
                gambar_aktif = 2
                nama_gestur = "Peace / V (2)"
            elif status_jari == [0, 1, 1, 1, 0]:
                gambar_aktif = 3
                nama_gestur = "Angka 3"
            elif status_jari == [0, 1, 1, 1, 1]:
                gambar_aktif = 4
                nama_gestur = "Angka 4"
            elif status_jari == [1, 1, 1, 1, 1]:
                gambar_aktif = 5
                nama_gestur = "Tangan Terbuka (5)"
            else:
                nama_gestur = "Gestur Tidak Dikenali"

    # --- 5. PERBAIKAN DINAMIS UNTUK GAMBAR PORTRAIT ---
    if gambar_aktif is not None:
        overlay_img = images_dict.get(gambar_aktif)
        if overlay_img is not None:
            # Ambil ukuran dinamis dari gambar yang sudah diproses di atas
            h_overlay, w_overlay, _ = overlay_img.shape
            
            # Tentukan posisi koordinat tempel di layar kamera (Pojok Kanan Atas)
            y_start, y_end = 10, 10 + h_overlay
            x_start, x_end = w - w_overlay - 10, w - 10
            
            # Amankan agar koordinat potong tidak keluar dari piksel frame kamera asli
            if x_start >= 0 and y_start >= 0 and x_end <= w and y_end <= h:
                frame[y_start:y_end, x_start:x_end] = overlay_img

    # --- TAMPILKAN TEXT HUD ---
    cv2.rectangle(frame, (20, 20), (320, 80), (0, 0, 0), -1)
    cv2.putText(frame, nama_gestur, (30, 60), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2, cv2.LINE_AA)

    cv2.imshow("AI Hand Pattern Matching Portrait", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
