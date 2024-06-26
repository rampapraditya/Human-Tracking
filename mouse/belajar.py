import cv2
import time
from hand_tracking import HandTrackingModule as htm


detector = htm.handDetector(maxHands=1)

cap = cv2.VideoCapture(0)
while True:
    # 1 find hand
    success, img = cap.read()
    img = detector.findHands(img, draw=True)
    lmList, bbox = detector.findPosition(img, draw=True)

    # 2 index of the finger
    if len(lmList) != 0:
        x1, y1 = lmList[8][1:]
        x2, y2 = lmList[12][1:]

        # 3 cek finger up
        fingers = detector.fingersUp()
        print(fingers)


    cv2.imshow("Image", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()