import cv2
import numpy as np

# Buat kanvas abu-abu ukuran 400x600
kanvas = np.ones((400, 600, 3), dtype="uint8") * 128

# Teks yang ingin ditampilkan
teks_status = "Status: Aktif"

# Batasan Koordinat Menulis Teks:
# cv2.putText(kanvas, string_teks, posisi_kiri_bawah(x,y), jenis_font, skala_font, warna_bgr, ketebalan)
cv2.putText(kanvas, teks_status, (50, 100), 
            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

# Menambahkan teks kedua dengan font berbeda
cv2.putText(kanvas, "Skor: 95%", (50, 200), 
            cv2.FONT_HERSHEY_TRIPLEX, 1.0, (255, 255, 255), 2)

cv2.imshow("Latihan Menulis Teks", kanvas)
cv2.waitKey(0)
cv2.destroyAllWindows()
