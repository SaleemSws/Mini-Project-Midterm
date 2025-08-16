"""ฟังก์ชันอรรถประโยชน์ทั่วไป"""
import math
from .config import MAP_WIDTH, MAP_HEIGHT

SIDE_ORDER = ["N","E","S","W"]

def clamp_heading(deg: float) -> int:
    return int((deg + 360) % 360)

def in_bounds(x: int, y: int) -> bool:
    return 0 <= x < MAP_WIDTH and 0 <= y < MAP_HEIGHT

def get_next_position(x, y, direction):
    d = clamp_heading(direction)
    if d == 0:    return x, y + 1
    if d == 90:   return x + 1, y
    if d == 180:  return x, y - 1
    if d == 270:  return x - 1, y
    return x, y

def heading_to_side(world_heading_deg):
    h = int(world_heading_deg) % 360
    return SIDE_ORDER[(h // 90) % 4]

def ang_diff_deg(a, b):
    return (a - b + 180) % 360 - 180

def rel_dir_to_gimbal_yaw(rel_dir: int) -> int:
    return ((int(rel_dir) % 360) + 180) % 360 - 180
