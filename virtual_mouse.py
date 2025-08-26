import cv2
import mediapipe as mp
import pyautogui
import time
import math

# Mediapipe Setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
screen_w, screen_h = pyautogui.size()

click_time = 0
dragging = False

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            lm = hand_landmarks.landmark

            # Index Finger Tip
            x1, y1 = int(lm[8].x * screen_w), int(lm[8].y * screen_h)
            # Middle Finger Tip
            x2, y2 = int(lm[12].x * screen_w), int(lm[12].y * screen_h)
            # Thumb Tip
            x3, y3 = int(lm[4].x * screen_w), int(lm[4].y * screen_h)

            # Move Mouse
            pyautogui.moveTo(x1, y1)

            # Distance Calculations
            dist_index_thumb = math.hypot(x1 - x3, y1 - y3)
            dist_middle_thumb = math.hypot(x2 - x3, y2 - y3)
            dist_index_middle = math.hypot(x1 - x2, y1 - y2)

            # ----------------- Mouse Clicks -----------------
            if dist_index_thumb < 40:  # Left Click
                if time.time() - click_time > 0.3:
                    pyautogui.click()
                    click_time = time.time()

            if dist_middle_thumb < 40:  # Right Click
                if time.time() - click_time > 0.5:
                    pyautogui.rightClick()
                    click_time = time.time()

            # Double Click
            if dist_index_thumb < 40 and time.time() - click_time < 0.3:
                pyautogui.doubleClick()

            # ----------------- Drag & Drop -----------------
            if dist_index_thumb < 35 and not dragging:
                pyautogui.mouseDown()
                dragging = True
            elif dist_index_thumb > 50 and dragging:
                pyautogui.mouseUp()
                dragging = False

            # ----------------- Scroll -----------------
            if y1 < screen_h // 3:
                pyautogui.scroll(50)  # Scroll Up
            elif y1 > (2 * screen_h) // 3:
                pyautogui.scroll(-50)  # Scroll Down

            # ----------------- Zoom -----------------
            if dist_index_middle < 40:
                pyautogui.hotkey('ctrl', '+')  # Zoom In
            elif dist_index_middle > 100:
                pyautogui.hotkey('ctrl', '-')  # Zoom Out

            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Virtual Mouse Pro", frame)
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
