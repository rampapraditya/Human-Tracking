import cv2
import mediapipe as mp
import numpy as np
import math

# 1. SETUP KAMERA (Menggunakan CAP_DSHOW agar stabil di Windows)
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(3, 640)
cap.set(4, 480)

# 2. INISIALISASI MEDIAPIPE POSE
mpPose = mp.solutions.pose
pose = mpPose.Pose(min_detection_confidence=0.7, min_tracking_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

# 3. VARIABEL PENGHITUNG GERAKAN (COUNTER)
counter = 0     # Jumlah hitungan olahraga
stage = None    # Status gerakan ("Turun" atau "Naik")

# --- FUNGSI MANDIRI UNTUK MENGHITUNG SUDUT ANTARA 3 TITIK ---
def hitung_sudut(a, b, c):
    # Mengambil koordinat X dan Y dari masing-masing titik
    a = np.array(a) # Titik Ujung (Bahu)
    b = np.array(b) # Titik Tengah/Sendi (Siku)
    c = np.array(c) # Titik Ujung (Pergelangan)
    
    # Rumus Trigonometri untuk mencari sudut derajat radian
    radians = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    
    # Memastikan hasil sudut selalu berada di rentang 0 - 180 derajat
    if angle > 180.0:
        angle = 360 - angle
        
    return angle

print("Aplikasi AI Fitness Tracker Aktif. Tekan 'q' untuk keluar.")

while True:
    success, img = cap.read()
    if not success:
        break
        
    img = cv2.flip(img, 1) # Efek cermin
    h, w, c = img.shape
    
    # Proses deteksi pose
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = pose.process(imgRGB)

    if results.pose_landmarks:
        # Menggambar rangka tubuh otomatis
        mpDraw.draw_landmarks(img, results.pose_landmarks, mpPose.POSE_CONNECTIONS)
        
        landmarks = results.pose_landmarks.landmark
        
        # Ambil koordinat piksel Bahu, Siku, dan Pergelangan Tangan KANAN
        # Catatan: Karena gambar di-flip, sisi kanan tubuh Anda di kamera akan dibaca sebagai Kanan
        bahu = [int(landmarks[mpPose.PoseLandmark.RIGHT_SHOULDER.value].x * w),
                int(landmarks[mpPose.PoseLandmark.RIGHT_SHOULDER.value].y * h)]
                
        siku = [int(landmarks[mpPose.PoseLandmark.RIGHT_SIKU_KADANG_DIBACA_ELBOW].x * w) if hasattr(mpPose.PoseLandmark, 'RIGHT_SIKU_KADANG_DIBACA_ELBOW') else int(landmarks[mpPose.PoseLandmark.RIGHT_ELBOW.value].x * w),
                int(landmarks[mpPose.PoseLandmark.RIGHT_SIKU_KADANG_DIBACA_ELBOW].y * h) if hasattr(mpPose.PoseLandmark, 'RIGHT_SIKU_KADANG_DIBACA_ELBOW') else int(landmarks[mpPose.PoseLandmark.RIGHT_ELBOW.value].y * h)]
                
        pergelangan = [int(landmarks[mpPose.PoseLandmark.RIGHT_WRIST.value].x * w),
                       int(landmarks[mpPose.PoseLandmark.RIGHT_WRIST.value].y * h)]

        # --- HITUNG SUDUT SIKU ---
        sudut_siku = hitung_sudut(bahu, siku, pergelangan)
        
        # Tampilkan angka sudut tepat di area siku Anda
        cv2.putText(img, str(int(sudut_siku)), (siku[0] + 15, siku[1]), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
        
        # --- LOGIKA PENGHITUNG (COUNTER) ---
        # 1. Jika tangan lurus ke bawah (sudut di atas 160 derajat), set status ke "Turun"
        if sudut_siku > 160:
            stage = "Turun"
            
        # 2. Jika status sebelumnya "Turun" dan sekarang tangan menekuk ke atas (di bawah 40 derajat)
        # Maka gerakan dinyatakan sempurna dan nilai hitungan bertambah +1
        if sudut_siku < 40 and stage == "Turun":
            stage = "Naik"
            counter += 1
            print(f"Hitungan ke-{counter}")

    # --- GAMBAR PAPAN SKOR DI LAYAR VIDEO [dataviz] ---
    # Kotak background hitam untuk papan skor
    cv2.rectangle(img, (0, 0), (220, 80), (0, 0, 0), cv2.FILLED)
    
    # Menampilkan total hitungan
    cv2.putText(img, f'REPS: {counter}', (15, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2, cv2.LINE_AA)
    
    # Menampilkan status posisi tangan saat ini
    cv2.putText(img, f'STAGE: {stage}', (15, 65), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)

    # Tampilkan video hasil pelacakan
    cv2.imshow("AI Fitness Tracker - Bicep Counter", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
