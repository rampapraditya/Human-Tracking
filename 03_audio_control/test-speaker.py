import time
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

print("=== MEMULAI PENGUJIAN AUDIO WINDOWS ===")

# 1. Mengambil perangkat speaker aktif bawaan Windows
devices = AudioUtilities.GetSpeakers()

# 2. Mengaktifkan jembatan komunikasi ke sistem audio
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)

# 3. Melakukan casting tipe data pointer dengan cara yang benar
volume = cast(interface, POINTER(IAudioEndpointVolume))

# 4. Mengambil rentang desibel asli komputer Anda
volRange = volume.GetVolumeRange()
minVol = volRange[0]  # Nilai desibel saat volume 0% (biasanya -65.25)
maxVol = volRange[1]  # Nilai desibel saat volume 100% (selalu 0.0)

print(f"Batas Minimal Desibel Windows Anda (0%): {minVol}")
print(f"Batas Maksimal Desibel Windows Anda (100%): {maxVol}")
print("-" * 50)

# --- MULAI SIMULASI PERUBAHAN VOLUME OTOMATIS ---

# Uji Coba 1: Mengubah volume ke level Sedang (-10 dB)
print("1. Mengubah volume ke level SEDANG (-10 dB)...")
volume.SetMasterVolumeLevel(-10, None)
print("Silakan lihat ikon speaker Windows Anda, bar akan otomatis bergeser!")
time.sleep(3)  # Jeda 3 detik untuk melihat perubahan

# Uji Coba 2: Mengubah volume ke level Maksimal 100% (0 dB)
print("2. Mengubah volume ke level MAKSIMAL (0 dB)...")
volume.SetMasterVolumeLevel(0, None)
time.sleep(3)

# Uji Coba 3: Mengubah volume ke level Sangat Pelan (-30 dB)
print("3. Mengubah volume ke level SANGAT PELAN (-30 dB)...")
volume.SetMasterVolumeLevel(-30, None)
time.sleep(3)

# Mengembalikan ke posisi normal (-15 dB) setelah tes selesai
volume.SetMasterVolumeLevel(-15, None)
print("-" * 50)
print("=== PENGUJIAN SELESAI DENGAN SUKSES ===")
