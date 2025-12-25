import streamlit as st
import cv2
import mediapipe as mp
import time
import numpy as np

# ================= CONFIG =================
LETTER_GAP = 1.5
WORD_GAP = 3.0
GESTURE_COOLDOWN = 0.7

# ================= MORSE DICTIONARY =================
MORSE_DICT = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D",
    ".": "E", "..-.": "F", "--.": "G", "....": "H",
    "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P",
    "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z"
}

# ================= STREAMLIT UI =================
st.set_page_config(page_title="Hand Morse Translator")
st.title(" Hand Gesture Morse Code Translator")

st.markdown("""
### Controls
- Closed fist → Dot (.)
- Open palm → Dash (-)
- Pause 1.5 sec → End Letter
- Pause 3 sec → End Word
""")

frame_window = st.image([])
morse_box = st.empty()
text_box = st.empty()

# ================= MEDIAPIPE HANDS =================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

# ================= CAMERA =================
cap = cv2.VideoCapture(0)

# ================= VARIABLES =================
last_gesture_time = time.time()
last_action_time = time.time()
morse_code = ""
english_text = ""

# ================= FINGER COUNT FUNCTION =================
def count_fingers(hand_landmarks):
    tips = [8, 12, 16, 20]  # finger tips
    count = 0
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            count += 1
    return count

# ================= MAIN LOOP =================
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)
    now = time.time()

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        fingers = count_fingers(hand)

        if now - last_gesture_time > GESTURE_COOLDOWN:
            # Closed fist → DOT
            if fingers == 0:
                morse_code += "."
                last_action_time = now
                last_gesture_time = now

            # Open palm → DASH
            elif fingers >= 4:
                morse_code += "-"
                last_action_time = now
                last_gesture_time = now

    # -------- Pause detection --------
    gap = now - last_action_time

    if gap > LETTER_GAP and morse_code:
        english_text += MORSE_DICT.get(morse_code, "?")
        morse_code = ""
        last_action_time = now

    elif gap > WORD_GAP and english_text and not english_text.endswith(" "):
        english_text += " "
        last_action_time = now

    frame_window.image(rgb)
    morse_box.markdown(f"### Morse Code: `{morse_code}`")
    text_box.markdown(f"### Output Text: **{english_text}**")
