import cv2
import mediapipe as mp

cap = cv2.VideoCapture(0)

mpHands = mp.solutions.hands
hands = mpHands.Hands()
mpDraw = mp.solutions.drawing_utils

while True:
    # Membaca kamera
    status, img = cap.read()
    
    # PERBAIKAN 1: Validasi agar program tidak crash jika kamera gagal membaca frame
    if not status:
        print("Kamera tidak terdeteksi atau terputus!")
        break

    # PERBAIKAN 2: Pindahkan pembacaan dimensi gambar ke sini (cukup hitung 1x per frame)
    # h (Height): Jumlah total piksel gambar dari atas ke bawah.
    # w (Width): Jumlah total piksel gambar dari kiri ke kanan.
    # c (Channels): Jumlah lapisan warna pada gambar. Karena kamera
    h, w, c = img.shape

    # MediaPipe hanya baca RGB maka harus diconvert dulu
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    # Deteksi yang hanya berupa gambar
    results = hands.process(imgRGB)

    # Apakah ada tangan manusia yang tertangkap oleh kamera
    if results.multi_hand_landmarks:

        for handLms in results.multi_hand_landmarks:
            # id adalah Nomor Identitas Jari (berupa angka bulat: 0, 1, 2, ... sampai 20).
            # lm adalah Koordinat Posisi Jari (berupa data koordinat pecahan: x, y, z).
            for id, lm in enumerate(handLms.landmark):

                # mengubah koordinat persentase dari MediaPipe menjadi koordinat piksel asli
                # MediaPipe mengirimkan data posisi jari (lm.x dan lm.y) dalam bentuk angka pecahan antara 0.0 sampai 1.0 (koordinat normalisasi).
                # Angka 0.0 artinya berada di paling kiri/atas layar.
                # Angka 1.0 artinya berada di paling kanan/bawah layar.
                cx, cy = int(lm.x * w), int(lm.y * h)
                # kalau jempol
                if id == 4:
                    cv2.circle(img, (cx, cy), 15, (255, 0, 255), cv2.FILLED)

            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    cv2.imshow("LATIHAN", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
