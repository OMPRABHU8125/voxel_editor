import time
import numpy as np
from config import STABILITY_RADIUS, STABILITY_TIME

class StabilityTracker:
    def __init__(self):
        self.last_pos = None
        self.start_time = None

    def update(self, pos):
        if self.last_pos is None:
            self.last_pos = pos
            self.start_time = time.time()
            return False

        dist = np.linalg.norm(np.array(pos) - np.array(self.last_pos))

        if dist < STABILITY_RADIUS:
            if self.start_time is None:
                self.start_time = time.time()

            if time.time() - self.start_time >= STABILITY_TIME:
                self.last_pos = pos
                self.start_time = None   # reset after trigger
                return True
        else:
            self.start_time = None

        self.last_pos = pos
        return False

    def get_progress(self):
        if self.start_time is None:
            return 0.0
        elapsed = time.time() - self.start_time
        return min(elapsed / STABILITY_TIME, 1.0)
    
    def reset(self):
        self.last_pos = None
        self.start_time = None


