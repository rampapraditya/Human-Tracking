import cv2
import mediapipe as mp
import fungsi
import math

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils


# Function to determine if person is standing or lying down
def detect_posture(landmarks):
    left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
    right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
    left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP.value]
    right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value]
    left_ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value]
    right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value]

    # Calculate average y-coordinates for shoulders, hips, and ankles
    avg_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
    avg_hip_y = (left_hip.y + right_hip.y) / 2
    avg_ankle_y = (left_ankle.y + right_ankle.y) / 2

    pinggul_kiri = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
                    landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    lutut_kiri = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                  landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
    angkle_kiri = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                   landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]

    pinggul_kanan = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
                     landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
    lutut_kanan = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
                   landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]
    angkle_kanan = [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x,
                    landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]

    X1 = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x
    Y1 = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y
    Z1 = landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].z

    X2 = landmarks[mp_pose.PoseLandmark.LEFT_EYE_OUTER.value].x
    Y2 = landmarks[mp_pose.PoseLandmark.LEFT_EYE_OUTER.value].y
    Z2 = landmarks[mp_pose.PoseLandmark.LEFT_EYE_OUTER.value].z

    Distance = math.sqrt((X1 - X2)**2 + (Y1 - Y2)**2 + (Z1 - Z2)**2)

    # Logic to determine posture
    if avg_ankle_y > avg_hip_y > avg_shoulder_y:

        angle_kiri = fungsi.calculate_angle(pinggul_kiri, lutut_kiri, angkle_kiri)
        angle_kanan = fungsi.calculate_angle(pinggul_kanan, lutut_kanan, angkle_kanan)

        if (angle_kiri <= 90) and (angle_kanan <= 90):
            if 0 <= Distance <= 0.17:
                return "Jongkok Menembak"
            else:
                return "Jongkok"

        elif (angle_kiri > 110) and (angle_kanan > 110):
            if 0 <= Distance <= 0.17:
                return "Berdiri Menembak"
            else:
                return "Berdiri"

    elif avg_shoulder_y > avg_hip_y:
        if 0 <= Distance <= 0.17:
            return "Tiarap Menembak"
        else:
            return "Tiarap"
    else:
        return "Unknown Posture"


# Open video or camera
cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Convert frame to RGB
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image.flags.writeable = False

    # Detect pose
    results = pose.process(image)

    # Convert image back to BGR for OpenCV
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    # Draw landmarks on frame
    if results.pose_landmarks:
        mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        # Detect posture
        posture = detect_posture(results.pose_landmarks.landmark)
        cv2.putText(image, posture, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

    # Show result
    cv2.imshow('MediaPipe Pose', image)

    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
