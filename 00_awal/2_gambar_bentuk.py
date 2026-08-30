import cv2
import numpy as np

# Membuat kanvas hitam kosong ukuran 500x500 piksel dengan 3 channel warna (BGR)
kanvas = np.zeros((500, 500, 3), dtype="uint8")

# 1. Menggambar Garis (Line)
# cv2.line(kanvas, titik_mulai(x,y), titik_selesai(x,y), warna_bgr, ketebalan)
cv2.line(kanvas, (50, 50), (450, 50), (0, 0, 255), 3)  # Garis Merah

# 2. Menggambar Kotak (Rectangle)
# cv2.rectangle(kanvas, pojok_kiri_atas(x,y), pojok_kanan_bawah(x,y), warna_bgr, ketebalan)
cv2.rectangle(kanvas, (50, 100), (200, 250), (0, 255, 0), 5)  # Kotak Hijau Kosong
cv2.rectangle(kanvas, (250, 100), (450, 255), (255, 0, 0), -1) # Kotak Biru Penuh (Ketebalan = -1)

# 3. Menggambar Lingkaran (Circle)
# cv2.circle(kanvas, titik_pusat(x,y), radius, warna_bgr, ketebalan)
cv2.circle(kanvas, (250, 400), (50), (0, 255, 255), 4)  # Lingkaran Kuning

# Menampilkan hasil gambaran
cv2.imshow("Kanvas Bentuk Geometri", kanvas)
cv2.waitKey(0)
cv2.destroyAllWindows()
