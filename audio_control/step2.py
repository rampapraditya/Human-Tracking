import cv2
import time
import numpy as np
from hand_tracking import HandTrackingModule as htm
import math
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


cap = cv2.VideoCapture(0)
detector = htm.handDetector(detectionCon=0.7)

devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
# volume.GetMute()
# volume.GetMasterVolumeLevel()
volRange = volume.GetVolumeRange()
minVol = volRange[0]
maxVol = volRange[1]
vol = 0
volBar = 400
volPer = 0


while True:
    success, img = cap.read()
    img = detector.findHands(img)
    lmList_temp = detector.findPosition(img, draw=False)
    lmList = lmList_temp[0]
    if len(lmList) != 0:
        # print(lmList[4], lmList[8])

        x1, y1 = lmList[4][1], lmList[4][2]
        x2, y2 = lmList[8][1], lmList[8][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        # menggambar punya jempol
        cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
        # menggambar punya telunjuk
        cv2.circle(img, (x2, y2), 15, (255, 0, 255), cv2.FILLED)
        # menggambar garis antara jempol dan telunjuk
        cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
        # cv2.circle(img, (cx, cy), 15, (255, 0, 255), cv2.FILLED)

        # mengukur ukuran antara segitiga tersebut
        length = math.hypot(x2 - x1, y2 - y1)
        print(length)

        # fungsi interpolar
        # hand range 27 - 247
        # volume range -96 - 0

        vol = np.interp(length, [17, 180], [minVol, maxVol])
        # menghitung ukuran bar
        volBar = np.interp(length, [17, 180], [400, 150])
        # menghitung presentasi volume
        volPer = np.interp(length, [17, 180], [0, 100])
        volume.SetMasterVolumeLevel(vol, None)

        if length < 50:
            cv2.circle(img, (cx, cy), 15, (0, 255, 0), cv2.FILLED)

    # gambar kotaknya
    cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 3)
    # gambar dalam kotaknya
    cv2.rectangle(img, (50, int(volBar)), (85, 400), (255, 0, 0), cv2.FILLED)
    # tulisan persennya
    cv2.putText(img, f'{int(volPer)} %', (40, 450), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 0, 0), 3)


    cv2.imshow("Img", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()