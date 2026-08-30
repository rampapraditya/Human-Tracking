import cv2
import mediapipe as mp
import pyautogui
import subprocess
import os
import webbrowser

# 1. SETUP KAMERA WINDOWS
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(3, 640)
cap.set(4, 480)

# 2. INISIALISASI MEDIAPIPE HANDS
mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

# ID Ujung Jari: Jempol(4), Telunjuk(8), Tengah(12), Manis(16), Kelingking(20)
tipIds = [4, 8, 12, 16, 20]

# Variabel pengunci (Cooldown) agar aplikasi tidak terbuka terus-menerus dalam satu frame
current_action = None
cooldown_counter = 0

print("Aplikasi AI Gesture Shortcut Aktif. Silakan tunjukkan gestur Anda!")

while True:
    success, img = cap.read()
    if not success:
        break
        
    img = cv2.flip(img, 1) # Efek cermin agar arah gerakan natural
    h, w, c = img.shape
    
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    # Status teks default di HUD layar
    status_text = "Mencari Tangan..."
    action_text = "STANDBY"

    if results.multi_hand_landmarks:
        status_text = "Tangan Terdeteksi"
        for handLms in results.multi_hand_landmarks:
            # Menggambar kerangka tangan di layar
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)
            
            landmarks = handLms.landmark
            fingers = []

            # --- A. LOGIKA DETEKSI JEMPOL (THUMB) ---
            # Membandingkan posisi X karena jempol bergerak horizontal
            if landmarks[tipIds[0]].x > landmarks[tipIds[0] - 1].x:
                fingers.append(1) # Terbuka
            else:
                fingers.append(0) # Tertutup

            # --- B. LOGIKA DETEKSI 4 JARI LAINNYA ---
            # Membandingkan posisi Y ujung jari dengan sendi ke-2 di bawahnya
            for id in range(1, 5):
                if landmarks[tipIds[id]].y < landmarks[tipIds[id] - 2].y:
                    fingers.append(1) # Terbuka
                else:
                    fingers.append(0) # Tertutup

            # --- C. COOLDOWN SYSTEM (Sistem Jeda Pemicu) ---
            if cooldown_counter > 0:
                cooldown_counter -= 1
                action_text = "COOLDOWN RECOVERY"
            else:
                # --- D. EKSEKUSI AKSES PINTASAN BERDASARKAN GESTUR ---
                
                # 1. GESTUR TELUNJUK SAJA [0, 1, 0, 0, 0] -> Buka Notepad
                # --- D. EKSEKUSI AKSES PINTASAN BERDASARKAN GESTUR ---

                # 1. GESTUR TELUNJUK SAJA [0, 1, 0, 0, 0] -> Buka Notepad
                if fingers == [0, 1, 0, 0, 0]:
                    action_text = "MEMBUKA NOTEPAD..."
                    subprocess.Popen('notepad.exe')
                    cooldown_counter = 45 # Kunci selama 45 frame (~1.5 detik)
                    
                # 2. GESTUR DUA JARI/PEACE [0, 1, 1, 0, 0] -> Buka Google Chrome
                elif fingers == [0, 1, 1, 0, 0]:
                    action_text = "MEMBUKA CHROME..."
                    # Jalankan perintah start chrome untuk Windows
                    # os.system('start chrome')
                    webbrowser.open('https://www.google.com')
                    cooldown_counter = 45
                    
                # 3. GESTUR LIMA JARI / TELAPAK TERBUKA [1, 1, 1, 1, 1] -> Ambil Screenshot
                elif fingers == [1, 1, 1, 1, 1]:
                    action_text = "SCREENSHOT DIAMBIL!"
                    # Mengambil screenshot dan otomatis menyimpannya di folder proyek Anda
                    myScreenshot = pyautogui.screenshot()
                    myScreenshot.save('hasil_screenshot.png')
                    cooldown_counter = 60 # Kunci lebih lama agar tidak jepret terus menerus


    # --- GAMBAR PANEL INTERFASE HUD DI LAYAR VIDEO ---
    cv2.rectangle(img, (10, 10), (350, 95), (0, 0, 0), cv2.FILLED)
    cv2.putText(img, f"SYSTEM: {status_text}", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    cv2.putText(img, f"ACTION: {action_text}", (20, 75), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

    cv2.imshow("AI Gesture Shortcut Controller", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
