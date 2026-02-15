
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import time
import os



MODEL_PATH = os.path.join(
    os.path.dirname(__file__),  
    "..",                        
    "models",
    "hand_landmarker.task"
)
MODEL_PATH = os.path.abspath(MODEL_PATH)


class HandTracker:
    def __init__(self, model_path=MODEL_PATH):
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = vision.HandLandmarker
        HandLandmarkerOptions = vision.HandLandmarkerOptions
        RunningMode = vision.RunningMode

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.7,
            min_tracking_confidence=0.7,
        )

        self.detector = HandLandmarker.create_from_options(options)

    def get_hands(self, frame_rgb, timestamp_ms):
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=frame_rgb
        )

        result = self.detector.detect_for_video(mp_image, timestamp_ms)

        if not result.hand_landmarks:
            return None, None

        left = None
        right = None

        for hand_landmarks, handedness in zip(
            result.hand_landmarks, result.handedness
        ):
            label = handedness[0].category_name
            if label == "Left":
                left = hand_landmarks
            elif label == "Right":
                right = hand_landmarks

        return left, right

    # ---------------- GESTURES ---------------- #

    def is_open_palm(self, hand):
        if hand is None:
            return False

        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]

        extended = 0
        for tip, pip in zip(tips, pips):
            if hand[tip].y < hand[pip].y:
                extended += 1

        return extended >= 3

    def is_pinch(self, hand):
        if hand is None:
            return False

        ix, iy = hand[8].x, hand[8].y
        tx, ty = hand[4].x, hand[4].y

        dist = ((ix - tx) ** 2 + (iy - ty) ** 2) ** 0.5
        return dist < 0.035

    def get_index_finger(self, hand):
        if hand is None:
            return None

        lm = hand[8]
        return lm.x, lm.y
    