import cv2
import mediapipe as mp
import numpy as np
import math

# Pustaka audio Windows
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# 1. SETUP AUDIO WINDOWS
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))

volRange = volume.GetVolumeRange()
minVol = volRange[0]
maxVol = volRange[1]
currentVol = volume.GetMasterVolumeLevel()

# 2. SETUP RESOLUSI WEBCAM
wCam, hCam = 640, 480
cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)

# 3. INITIALIZE MEDIAPIPE HANDS
mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

# --- SKALA BARU BERBASIS RASIO (BUKAN PIKSEL KAKU) ---
# Karena menggunakan pembagian rasio, angkanya menjadi sangat kecil (pecahan)
# 0.2 = Jari mencubit rapat (Volume 0%)
# 1.2 = Jari membuka lebar maksimal (Volume 100%)
BATAS_MIN_RASIO = 0.2
BATAS_MAX_RASIO = 1.2

volBar = 400
volPer = 0

print("Aplikasi Pengatur Volume Kebal Jarak Maju-Mundur Aktif. Tekan 'q' untuk keluar.")

while True:
    success, img = cap.read()
    if not success:
        break
        
    img = cv2.flip(img, 1) # Efek cermin
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            landmarks = handLms.landmark
            
            # Koordinat piksel Jari Kontrol
            x4, y4 = int(landmarks[4].x * wCam), int(landmarks[4].y * hCam)   # Jempol
            x8, y8 = int(landmarks[8].x * wCam), int(landmarks[8].y * hCam)   # Telunjuk
            
            # Koordinat Jari Referensi (Untuk mengukur besar/kecilnya telapak tangan di kamera)
            x0, y0 = int(landmarks[0].x * wCam), int(landmarks[0].y * hCam)   # Pergelangan Tangan
            x9, y9 = int(landmarks[9].x * wCam), int(landmarks[9].y * hCam)   # Pangkal Jari Tengah
            
            cx, cy = (x4 + x8) // 2, (y4 + y8) // 2

            # Gambar visual lingkaran dan garis pada jari kontrol
            cv2.circle(img, (x4, y4), 12, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (x8, y8), 12, (255, 0, 255), cv2.FILLED)
            cv2.line(img, (x4, y4), (x8, y8), (255, 0, 255), 3)

            # 1. Hitung jarak nyata cubitan jari saat ini (Piksel berubah-ubah)
            jarak_cubitan = math.hypot(x8 - x4, y8 - y4)
            
            # 2. Hitung jarak tulang telapak tangan saat ini (Sebagai dinamo kalibrasi jarak layar)
            jarak_referensi_telapak = math.hypot(x9 - x0, y9 - y0)
            
            # Mencegah pembagian dengan angka nol jika tangan mendadak glitch
            if jarak_referensi_telapak == 0: 
                jarak_referensi_telapak = 1

            # 3. KUNCI UTAMA: Dapatkan nilai rasio murni (Bebas dari efek maju-mundur tangan)
            rasio_tangan = jarak_cubitan / jarak_referensi_telapak
            
            # Batasi rasio agar tidak melewati batas bawah dan batas atas
            rasio_tangan = np.clip(rasio_tangan, BATAS_MIN_RASIO, BATAS_MAX_RASIO)

            # --- PROSES SKALASI BERDASARKAN RASIO ---
            vol = np.interp(rasio_tangan, [BATAS_MIN_RASIO, BATAS_MAX_RASIO], [minVol, maxVol])
            volBar = np.interp(rasio_tangan, [BATAS_MIN_RASIO, BATAS_MAX_RASIO], [400, 150])
            volPer = np.interp(rasio_tangan, [BATAS_MIN_RASIO, BATAS_MAX_RASIO], [0, 100])

            # Redam getaran micro agar audio lagu tidak patah-patah
            if abs(vol - currentVol) > 0.4:
                volume.SetMasterVolumeLevel(vol, None)
                currentVol = vol

            if rasio_tangan <= BATAS_MIN_RASIO:
                cv2.circle(img, (cx, cy), 12, (0, 255, 0), cv2.FILLED)

            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    # --- GAMBAR GRAFIK BAR INDIKATOR DI LAYAR VIDEO ---
    cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 3)
    cv2.rectangle(img, (50, int(volBar)), (85, 400), (255, 0, 0), cv2.FILLED)
    cv2.putText(img, f'{int(volPer)} %', (40, 450), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 0, 0), 3)

    cv2.imshow("Pengatur Volume Kebal Jarak Layar", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
