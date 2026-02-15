import cv2
import math
from core.hand_tracker import HandTracker
from core.stability import StabilityTracker
from core.scene import Scene
from core.voxel import Voxel
from ui.renderer import (
    draw_ghost_cube,
    draw_cube,
    draw_loader,
    draw_ghost_line,
    draw_eraser_cube
)
from config import CUBE_SIZE, MODE_PLACE, MODE_ERASE
import time

cap = cv2.VideoCapture(0)

tracker = HandTracker("models/hand_landmarker.task")
stability = StabilityTracker()
scene = Scene()

cv2.namedWindow("AR", cv2.WINDOW_FULLSCREEN)
cv2.setWindowProperty("AR", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)


placed_this_cycle = False
base_voxel = None
pinch_active = False
preview_voxels = []

def generate_voxel_line(origin, current, max_count=15):
    ox, oy = origin
    cx, cy = current

    dx = cx - ox
    dy = cy - oy
    dist = math.hypot(dx, dy)

    step = CUBE_SIZE * 2 + 4
    count = min(int(dist // step), max_count)

    if dist == 0:
        return []

    ux, uy = dx / dist, dy / dist

    return [
        Voxel(
            int(ox + ux * step * i),
            int(oy + uy * step * i),
            1
        )
        for i in range(1, count + 1)
    ]

while True:
    ret, frame = cap.read()
    
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    timestamp_ms = int(time.time() * 1000)
    right_hand, left_hand = tracker.get_hands(rgb,timestamp_ms)
    mode = MODE_PLACE
    if tracker.is_open_palm(left_hand):
        mode = MODE_ERASE
    finger = tracker.get_index_finger(right_hand)
    pinch = tracker.is_pinch(right_hand)
    if mode == MODE_ERASE:
        cv2.putText(frame, "ERASE MODE", (30, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
    else:
        cv2.putText(frame, "PLACE MODE", (30, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)


    if finger:
        x = int(finger[0] * w)
        y = int(finger[1] * h)

        #  ERASE MODE
        if mode == MODE_ERASE:
            draw_eraser_cube(frame, x, y)
            scene.remove_at(x, y)
            stability.reset()
            placed_this_cycle = False
            pinch_active = False
            preview_voxels.clear()
            base_voxel = None

        #  PLACE MODE
        else:
            draw_ghost_cube(frame, x, y)
            if not placed_this_cycle:
                stable = stability.update((x, y))
                progress = stability.get_progress()
                draw_loader(frame, (x, y), progress)

                if stable:
                    base_voxel = Voxel(x, y, 1)
                    scene.add(base_voxel)
                    placed_this_cycle = True
                    stability.reset()
            else:
                if pinch:
                    pinch_active = True
                    preview_voxels = generate_voxel_line(
                        (base_voxel.x, base_voxel.y),
                        (x, y)
                    )
                elif pinch_active:
                    for v in preview_voxels:
                        scene.add(v)

                    preview_voxels.clear()
                    pinch_active = False
                    placed_this_cycle = False
                    base_voxel = None

    else:
        stability.reset()
        placed_this_cycle = False
        pinch_active = False
        preview_voxels.clear()
        base_voxel = None

    # DRAW PLACED VOXELS
    for v in scene.voxels:
        draw_cube(frame, v)

    # DRAW PREVIEW LINE
    if pinch_active:
        draw_ghost_line(frame, preview_voxels)

    cv2.imshow("AR", frame)
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
