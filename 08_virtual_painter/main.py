import cv2
import mediapipe as mp
import numpy as np

# 1. SETUP KONFIGURASI KAMERA
wCam, hCam = 1280, 720  # Menggunakan resolusi HD agar ruang menggambar lebih luas
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(3, wCam)
cap.set(4, hCam)

# 2. INISIALISASI MEDIAPIPE HANDS
mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.85, min_tracking_confidence=0.8)

# 3. KANVAS DIGITAL UNTUK MENYIMPAN CORETAN GAMBAR
# Kita membuat kanvas hitam kosong dengan ukuran yang sama persis seperti video webcam
imgCanvas = np.zeros((hCam, wCam, 3), np.uint8)

# 4. CONFIGURASI KUAS & WARNA
# Default awal: Warna Merah, ketebalan kuas 15, ketebalan penghapus 50
drawColor = (0, 0, 255) 
brushThickness = 15
eraserThickness = 80

# Variabel untuk mencatat posisi ujung jari di frame sebelumnya (agar garis tersambung mulus)
xp, yp = 0, 0

print("AI Virtual Painter Aktif. Angkat 2 jari untuk memilih warna, 1 jari untuk menggambar!")

while True:
    success, img = cap.read()
    if not success:
        break
        
    img = cv2.flip(img, 1) # Mirroring wajib agar arah coretan tangan natural
    
    # 5. GAMBAR BANNER MENU PILIHAN WARNA DI ATAS LAYAR
    # Menu terdiri dari 4 kotak: Kiri (Merah), Tengah-Kiri (Hijau), Tengah-Kanan (Biru), Kanan (Penghapus)
    cv2.rectangle(img, (0, 0), (320, 100), (0, 0, 255), cv2.FILLED)       # Kotak Merah
    cv2.rectangle(img, (320, 0), (640, 100), (0, 255, 0), cv2.FILLED)     # Kotak Hijau
    cv2.rectangle(img, (640, 0), (960, 100), (255, 0, 0), cv2.FILLED)     # Kotak Biru
    cv2.rectangle(img, (960, 0), (1280, 100), (255, 255, 255), cv2.FILLED) # Kotak Putih (Penghapus)
    cv2.putText(img, "ERASER", (1060, 60), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 0, 0), 3)

    # Proses deteksi tangan
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            landmarks = handLms.landmark
            
            # Ambil koordinat piksel Ujung Telunjuk (ID 8) dan Ujung Jari Tengah (ID 12)
            x1, y1 = int(landmarks[8].x * wCam), int(landmarks[8].y * hCam)
            x2, y2 = int(landmarks[12].x * wCam), int(landmarks[12].y * hCam)

            # Cek status jari yang terbuka
            # Telunjuk terbuka jika ID 8 lebih tinggi dari ID 6
            telunjuk_terbuka = landmarks[8].y < landmarks[6].y
            # Jari tengah terbuka jika ID 12 lebih tinggi dari ID 10
            tengah_terbuka = landmarks[12].y < landmarks[10].y

            # --- MODE 1: SELEKSI / PILIH WARNA (2 JARI TERBUKA: TELUNJUK & TENGAH) ---
            if telunjuk_terbuka and tengah_terbuka:
                xp, yp = 0, 0 # Reset posisi gambar lama agar tidak menarik garis liar
                
                # Menggambar indikator lingkaran kursor seleksi di antara kedua jari
                cv2.rectangle(img, (x1, y1 - 15), (x2, y2 + 15), drawColor, cv2.FILLED)
                
                # Cek jika kursor masuk ke area Banner Atas (Y < 100) untuk mengganti warna
                if y1 < 100:
                    if 0 < x1 < 320:
                        drawColor = (0, 0, 255) # Ganti Merah
                    elif 320 < x1 < 640:
                        drawColor = (0, 255, 0) # Ganti Hijau
                    elif 640 < x1 < 960:
                        drawColor = (255, 0, 0) # Ganti Biru
                    elif 960 < x1 < 1280:
                        drawColor = (0, 0, 0)   # Ganti Hitam (Ini trik menghapus di kanvas hitam)

            # --- MODE 2: MENGGAMBAR (HANYA 1 JARI TERBUKA: TELUNJUK SAJA) ---
            elif telunjuk_terbuka and not tengah_terbuka:
                # Menggambar lingkaran kecil di ujung telunjuk sebagai mata kuas
                cv2.circle(img, (x1, y1), 15, drawColor, cv2.FILLED)
                
                # Frame pertama kali menggambar
                if xp == 0 and yp == 0:
                    xp, yp = x1, y1

                # Tentukan ukuran tebal kuas berdasarkan mode (menggambar atau menghapus)
                current_thickness = eraserThickness if drawColor == (0, 0, 0) else brushThickness

                # Gambar garis kontinu pada kanvas digital kita
                cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, current_thickness)
                
                # Simpan posisi saat ini untuk digunakan sebagai titik awal di frame berikutnya
                xp, yp = x1, y1
            
            else:
                # Jika tangan mengepal atau gestur lain, reset koordinat kuas
                xp, yp = 0, 0

    # --- 6. PROSES PROYEKSI/PENGGABUNGAN KANVAS KE VIDEO KAMERA ---
    # Mengubah kanvas menjadi hitam putih untuk membuat topeng (masking)
    imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
    _, imgInv = cv2.threshold(imgGray, 50, 255, cv2.THRESH_BINARY_INV)
    imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)
    
    # Gabungkan gambar kamera dengan topeng kanvas hitam putih
    img = cv2.bitwise_and(img, imgInv)
    # Tumpuk coretan warna asli dari kanvas di atas video kamera
    img = cv2.bitwise_or(img, imgCanvas)

    # Tampilkan layar aplikasi
    cv2.imshow("AI Virtual Painter", img)
    
    # Tekan 'c' untuk membersihkan seluruh kanvas secara instan
    key = cv2.waitKey(1) & 0xff
    if key == ord('c'):
        imgCanvas = np.zeros((hCam, wCam, 3), np.uint8)
        print("Kanvas dibersihkan!")
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
