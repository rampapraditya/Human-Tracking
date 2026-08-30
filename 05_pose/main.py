import cv2
import mediapipe as mp

# 1. SETUP KAMERA
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(3, 640)
cap.set(4, 480)

# 2. INISIALISASI MEDIAPIPE POSE
mpPose = mp.solutions.pose
pose = mpPose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mpDraw = mp.solutions.drawing_utils

print("Aplikasi Pemetaan Pose Aktif. Tekan 'q' untuk keluar.")

while True:
    success, img = cap.read()
    if not success:
        break
        
    img = cv2.flip(img, 1) # Efek cermin agar gerakan natural
    h, w, c = img.shape
    
    # Konversi BGR ke RGB untuk MediaPipe
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = pose.process(imgRGB)

    # Cek apakah ada objek tubuh terdeteksi
    if results.pose_landmarks:
        # Menggambar semua garis tulang bawaan MediaPipe (Warna Hijau/Putih)
        mpDraw.draw_landmarks(img, results.pose_landmarks, mpPose.POSE_CONNECTIONS)
        
        # Ekstraksi dan tampilkan nomor ID di setiap sendi
        for id, lm in enumerate(results.pose_landmarks.landmark):
            # Konversi koordinat normalisasi ke piksel layar
            cx, cy = int(lm.x * w), int(lm.y * h)
            
            # Menggambar lingkaran kecil merah di setiap sendi
            cv2.circle(img, (cx, cy), 5, (0, 0, 255), cv2.FILLED)
            
            # Menulis nomor ID tepat di sebelah sendi tersebut
            cv2.putText(img, str(id), (cx + 8, cy + 5), 
                        cv2.FONT_HERSHEY_PLAIN, 1, (255, 0, 0), 1)

    # Tampilkan video hasil pelacakan ke monitor
    cv2.imshow("Pemetaan 33 Keypoints Tubuh", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
