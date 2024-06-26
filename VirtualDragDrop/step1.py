import cv2
from hand_tracking import HandTrackingModule as htm

# angka 0 menandakan index dr camere tersebut
cap = cv2.VideoCapture(0)

# 3 itu lebar
cap.set(3, 1080)
# 4 itu tinggi
cap.set(4, 520)

# warna default RGB
colorR = (52, 119, 295)

detector = htm.handDetector(detectionCon=0.5)
while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    img = detector.findHands(img)
    lmList, _ = detector.findPosition(img)

    # jika terdeteksi tangan
    if lmList:
        cursor = lmList[8]
        print(cursor[0], cursor[1])

        if (100 < cursor[0] < 300) or (100 < cursor[1] < 300):
            # jika telunjuk kita masuk ke range tersebut
            colorR = (0, 255, 0)
        else:
            colorR = (52, 119, 295)

    cv2.rectangle(img, (100,100), (300,300), colorR, cv2.FILLED)

    cv2.imshow("Image", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()