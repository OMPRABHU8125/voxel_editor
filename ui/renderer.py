import cv2
import numpy as np
from config import *

def draw_ghost_cube(img, cx, cy):
    _draw_cube(img, cx, cy, 1, GHOST_COLOR, None, GHOST_THICKNESS)

def draw_cube(img, voxel):
    _draw_cube(
        img,
        voxel.x,
        voxel.y,
        voxel.depth,
        CUBE_BORDER_COLOR,
        CUBE_FILL_COLOR,
        CUBE_BORDER_THICKNESS
    )

def _draw_cube(img, cx, cy, depth, border_color, fill_color, thickness):
    s = CUBE_SIZE
    d = DEPTH_OFFSET * depth

    f = [
        (cx - s, cy - s),
        (cx + s, cy - s),
        (cx + s, cy + s),
        (cx - s, cy + s)
    ]
    b = [(x - d, y - d) for x, y in f]

    if fill_color:
        cv2.fillConvexPoly(
            img,
            np.array(f),
            fill_color
        )

        cv2.fillConvexPoly(
            img,
            np.array([f[0], f[1], b[1], b[0]]),
            tuple(int(c * 0.9) for c in fill_color)
        )


    for i in range(4):
        cv2.line(img, f[i], f[(i+1)%4], border_color, thickness)
        cv2.line(img, b[i], b[(i+1)%4], border_color, thickness)
        cv2.line(img, f[i], b[i], border_color, thickness)

def draw_loader(img, center, progress, radius=20):
    if progress <= 0:
        return

    start_angle = -90
    end_angle = int(start_angle + 360 * progress)

    cv2.ellipse(
        img,
        center,
        (radius, radius),
        0,
        start_angle,
        end_angle,
        (0, 255, 0),
        3
    )


def draw_ghost_line(img, voxels):
    for v in voxels:
        draw_ghost_cube(img, v.x, v.y)

def draw_eraser_cube(img, x, y):
    draw_ghost_cube(
        img,
        x,
        y    )


