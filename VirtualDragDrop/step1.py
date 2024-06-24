import cv2
from hand_tracking import HandTrackingModule as htm

cap = cv2.VideoCapture(0)
cap.set(3, 1080)
cap.set(4, 520)
colorR = (255, 0, 255)

detector = htm.handDetector(detectionCon=0.8)
while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    img = detector.findHands(img)
    lmList, _ = detector.findPosition(img)

    if lmList:
        cursor = lmList[8]
        print(cursor[0], cursor[1])

        if (100 < cursor[0] < 300) or (100 < cursor[1] < 300):
            colorR = (0, 255, 0)
        else:
            colorR = (255, 0, 255)

    cv2.rectangle(img, (100,100), (300,300), colorR, cv2.FILLED)

    cv2.imshow("Image", img)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()