import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import math

# 1. DETEKSI OTOMATIS UKURAN LAYAR MONITOR ANDA
wScreen, hScreen = pyautogui.size()
print(f"Resolusi Monitor Anda: {wScreen}x{hScreen}")

# Konfigurasi ukuran kamera
wCam, hCam = 640, 480
cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)

# Batas kotak imajiner agar tangan tidak perlu bergerak terlalu jauh
frameR = 100 

# Inisialisasi MediaPipe Hands
mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

# Nonaktifkan fitur fail-safe pyautogui agar kursor tidak error di pojok layar
pyautogui.FAILSAFE = False

while True:
    success, img = cap.read()
    if not success:
        print("Gagal membaca kamera.")
        break
        
    # Mirroring gambar agar gerakan tangan natural
    img = cv2.flip(img, 1)
    
    # Konversi ke RGB untuk proses MediaPipe
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    # Menggambar kotak pembatas pergerakan kursor di layar webcam
    cv2.rectangle(img, (frameR, frameR), (wCam - frameR, hCam - frameR), (255, 0, 255), 2)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            landmarks = handLms.landmark
            
            # --- 1. AMBIL KOORDINAT JEMPOL (ID 4) & TELUNJUK (ID 8) ---
            x4 = int(landmarks[4].x * wCam)
            y4 = int(landmarks[4].y * hCam)
            
            x8 = int(landmarks[8].x * wCam)
            y8 = int(landmarks[8].y * hCam)

            # Simulasi dan skala koordinat telunjuk (Kamera -> Layar Monitor)
            x3 = np.interp(x8, (frameR, wCam - frameR), (0, wScreen))
            y3 = np.interp(y8, (frameR, hCam - frameR), (0, hScreen))

            # Gerakkan kursor mengikuti jari telunjuk
            pyautogui.moveTo(x3, y3)
            
            # Gambar titik hijau di ujung telunjuk (Kursor Navigasi Aktif)
            cv2.circle(img, (x8, y8), 10, (0, 255, 0), cv2.FILLED)

            # --- 2. LOGIKA KLIK KIRI (Cubit Jempol + Telunjuk) ---
            jarak_klik = math.hypot(x8 - x4, y8 - y4)
            
            if jarak_klik < 30:
                # Indikator warna MERAH di ujung telunjuk saat klik kiri sukses
                cv2.circle(img, (x8, y8), 15, (0, 0, 255), cv2.FILLED)
                pyautogui.click()
                cv2.waitKey(150) # Jeda waktu agar tidak terjadi double-click tidak sengaja

            # Menggambar semua garis sendi tangan agar terlihat interaktif
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    # Tampilkan video hasil pelacakan
    cv2.imshow("Mouse Virtual - Klik Jempol & Telunjuk", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
