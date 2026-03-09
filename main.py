import cv2
import mediapipe as mp
import pyautogui

# Setup
cap = cv2.VideoCapture(0)
hand_detector = mp.solutions.hands.Hands()
drawing_utils = mp.solutions.drawing_utils
screen_width, screen_height = pyautogui.size()

# Smoothing variables
ploc_x, ploc_y = 0, 0
cloc_x, cloc_y = 0, 0
smooth_factor =  8

while True:
    _, frame = cap.read()
    frame = cv2.flip(frame, 1) # Mirror image
    h, w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    output = hand_detector.process(rgb_frame)
    hands = output.multi_hand_landmarks

    if hands:
        for hand in hands:
            drawing_utils.draw_landmarks(frame, hand)
            landmarks = hand.landmark
            
            # 1. Index Finger Tip (ID 8)
            index_x = int(landmarks[8].x * screen_width)
            index_y = int(landmarks[8].y * screen_height)

            # 2. Thumb Tip (ID 4) for clicking
            thumb_x = int(landmarks[4].x * screen_width)
            thumb_y = int(landmarks[4].y * screen_height)

            # 3. Smoothing (Mathematical Interpolation)
            cloc_x = ploc_x + (index_x - ploc_x) / smooth_factor
            cloc_y = ploc_y + (index_y - ploc_y) / smooth_factor
            
            # Move Mouse
            pyautogui.moveTo(cloc_x, cloc_y)
            ploc_x, ploc_y = cloc_x, cloc_y

            # 4. Click Detection: If index and thumb are close together
            distance = ((index_x - thumb_x)**2 + (index_y - thumb_y)**2)**0.5
            if distance < 50: # Adjust this number based on your camera distance
                pyautogui.click()
                pyautogui.sleep(0.1) # Prevent multiple clicks

    cv2.imshow('Virtual Mouse', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()