import mediapipe as mp

class HandTracker:
    def __init__(self):
        self.hands = mp.solutions.hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
    
    def get_hands(self, frame_rgb):
        result = self.hands.process(frame_rgb)
        if not result.multi_hand_landmarks:
            return None, None

        hands = result.multi_hand_landmarks
        handedness = result.multi_handedness

        left = None
        right = None

        for h, info in zip(hands, handedness):
            label = info.classification[0].label
            if label == "Left":
                left = h
            elif label == "Right":
                right = h

        return left, right
    
    def is_open_palm(self, hand):
        if hand is None:
            return False

        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]

        extended = 0
        for tip, pip in zip(tips, pips):
            if hand.landmark[tip].y < hand.landmark[pip].y:
                extended += 1

        return extended >= 3

    
    def get_index_finger(self, hand):
        if hand is None:
            return None
        lm = hand.landmark[8]
        return lm.x, lm.y


    def is_pinch(self, hand):
        if hand is None:
            return False

        ix, iy = hand.landmark[8].x, hand.landmark[8].y
        tx, ty = hand.landmark[4].x, hand.landmark[4].y

        dist = ((ix - tx) ** 2 + (iy - ty) ** 2) ** 0.5
        return dist < 0.035

