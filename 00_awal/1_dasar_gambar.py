import cv2

# 1. Membaca gambar dari folder (pastikan file 'input.jpg' ada)
# Jika tidak ada, OpenCV akan menghasilkan None
img = cv2.imread('input.jpg')

if img is None:
    print("Error: Gambar tidak ditemukan! Periksa nama file.")
else:
    # 2. Menampilkan gambar di dalam jendela pop-up
    # Parameter pertama adalah nama jendela, kedua adalah variabel gambarnya
    cv2.imshow('Jendela Latihan 1', img)

    # 3. Menahan jendela agar tidak langsung tertutup
    # Angka 0 berarti jendela terkunci sampai Anda menekan tombol apapun di keyboard
    cv2.waitKey(0)

    # 4. Menyimpan kembali gambar dengan nama baru
    cv2.imwrite('output_copy.jpg', img)
    print("Berhasil: Gambar disimpan dengan nama 'output_copy.jpg'")

# Membersihkan dan menutup semua jendela OpenCV dari memori
cv2.destroyAllWindows()
