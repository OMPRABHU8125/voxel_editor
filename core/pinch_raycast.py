
# core/pinch_raycast.py


import math
from core.voxel import Voxel
from config import CUBE_SIZE

GAP = 4  # pixel gap between cubes

def generate_voxel_line(origin, current, max_count=20):
    ox, oy = origin
    cx, cy = current

    dx = cx - ox
    dy = cy - oy
    dist = math.hypot(dx, dy)

    step = CUBE_SIZE * 2 + GAP
    count = int(dist // step)
    count = min(count, max_count)

    if dist == 0:
        return []

    ux = dx / dist
    uy = dy / dist

    voxels = []
    for i in range(1, count + 1):
        x = int(ox + ux * step * i)
        y = int(oy + uy * step * i)
        voxels.append(Voxel(x, y, depth=1))

    return voxels
