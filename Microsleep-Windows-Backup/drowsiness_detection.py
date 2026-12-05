import time
import cv2
import numpy as np
import serial
import serial.tools.list_ports

def connect_arduino():
    for p in serial.tools.list_ports.comports():
        desc = (p.description or "").upper()
        if "CH340" in desc or "USB-SERIAL" in desc or "ARDUINO" in desc:
            ser = serial.Serial(p.device, 9600, timeout=1)
            time.sleep(2)
            print(f"[OK] Connected to Arduino on {p.device}")
            return ser
    raise RuntimeError("Arduino not found! Close Arduino IDE and check USB.")

arduino = connect_arduino()
cap = cv2.VideoCapture(1)
if not cap.isOpened():
    arduino.close()
    raise RuntimeError("Laptop webcam not detected!")

try:
    import mediapipe as mp

    mp_face = mp.solutions.face_mesh
    USE_MEDIAPIPE = True

    print("[OK] Using MediaPipe Face Mesh AI")

except Exception as e:
    USE_MEDIAPIPE = False

    print("[ERROR] MediaPipe failed:", repr(e))
    print("[WARNING] Switching to OpenCV Haar Cascade")

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_eye_tree_eyeglasses.xml"
    )

LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]

def eye_ratio(pts, idx):
    p = [np.array(pts[i]) for i in idx]
    v1 = np.linalg.norm(p[1] - p[5])
    v2 = np.linalg.norm(p[2] - p[4])
    h = np.linalg.norm(p[0] - p[3])
    return (v1 + v2) / (2.0 * h) if h > 0 else 0

closed_since = None
last_sent = None
face_mesh = mp_face.FaceMesh(max_num_faces=1, refine_landmarks=True) if USE_MEDIAPIPE else None

try:
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        eyes_closed = False

        if USE_MEDIAPIPE:
            res = face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            if res.multi_face_landmarks:
                lm = res.multi_face_landmarks[0].landmark
                pts = [(int(p.x * w), int(p.y * h)) for p in lm]
                ear = (eye_ratio(pts, LEFT_EYE) + eye_ratio(pts, RIGHT_EYE)) / 2.0
                eyes_closed = ear < 0.21
                cv2.putText(frame, f"EAR: {ear:.2f}", (25, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        else:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.2, 5, minSize=(100, 100))
            if len(faces) > 0:
                (x, y, fw, fh) = faces[0]
                cv2.rectangle(frame, (x, y), (x + fw, y + fh), (255, 200, 0), 2)
                upper_face = gray[y:y + fh // 2, x:x + fw]
                eyes = eye_cascade.detectMultiScale(upper_face, 1.1, 4, minSize=(20, 20))
                eyes_closed = len(eyes) == 0

        if eyes_closed:
            if closed_since is None:
                closed_since = time.time()
            alert = (time.time() - closed_since) >= 1.5
        else:
            closed_since = None
            alert = False

        cmd = b'1' if alert else b'0'
        if cmd != last_sent:
            arduino.write(cmd)
            last_sent = cmd

        label = "DROWSINESS ALERT!" if alert else "DRIVER ALERT"
        color = (0, 0, 255) if alert else (0, 255, 0)
        cv2.putText(frame, label, (25, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 3)
        cv2.imshow("AI Driver Drowsiness Detection (Press Q to quit)", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
finally:
    arduino.write(b'0')
    arduino.close()
    cap.release()
    cv2.destroyAllWindows()