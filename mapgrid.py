"""โครงสร้างแมพ กริด 7x7 และ matrix 3x3 ต่อเซลล์ + walls/exits"""
from collections import defaultdict
from .config import CELL_SIZE, EXIT_DIST_MM
from .utils import in_bounds, heading_to_side

# สถานะรวม
visited = set()
known_free = set()
obstacle_map = set()
frontiers = set()
dead_ends = set()
walls = set()    # set of frozenset({(x1,y1),(x2,y2)})
exits = set()    # (x, y, side)

min_x = max_x = 0
min_y = max_y = 0

def update_extents(x, y):
    global min_x, max_x, min_y, max_y
    if not visited and not known_free and not obstacle_map:
        min_x = max_x = x
        min_y = max_y = y
    if x < min_x: min_x = x
    if x > max_x: max_x = x
    if y < min_y: min_y = y
    if y > max_y: max_y = y

def current_width_height():
    return (max_x - min_x + 1), (max_y - min_y + 1)

# ===== per-cell 3x3 =====
cell_details = {}
DIR_TO_MAT_IDX = {0:(0,1), 90:(1,2), 180:(2,1), 270:(1,0)}  # N,E,S,W -> edge index
MAT_TOP    = (0,1)
MAT_RIGHT  = (1,2)
MAT_BOTTOM = (2,1)
MAT_LEFT   = (1,0)

def ensure_cell_matrix(cell):
    if cell not in cell_details:
        cell_details[cell] = [[0,0,0],[0,0,0],[0,0,0]]
    return cell_details[cell]

def set_cell_center_state(cell, value):
    m = ensure_cell_matrix(cell)
    if value == 2:
        m[1][1] = 2
    else:
        if m[1][1] != 2:
            m[1][1] = 1

def print_cell_matrix(cell):
    m = ensure_cell_matrix(cell)
    print(f"🧩 3x3 @ {cell}")
    for r in range(3):
        print(" ".join(f"{m[r][c]:2d}" for c in range(3)))

def update_cell_matrix_edge(cell, rel_dir, can_walk, out_of_bounds=False):
    m = ensure_cell_matrix(cell)
    d = int(rel_dir) % 360
    r, c = DIR_TO_MAT_IDX[d]
    val = -1 if (out_of_bounds or not can_walk) else 1
    m[r][c] = val
    if val == -1:
        if d == 0:
            for cc in range(3):
                if m[0][cc] == 0: m[0][cc] = -1
        elif d == 180:
            for cc in range(3):
                if m[2][cc] == 0: m[2][cc] = -1
        elif d == 270:
            for rr in range(3):
                if m[rr][0] == 0: m[rr][0] = -1
        elif d == 90:
            for rr in range(3):
                if m[rr][2] == 0: m[rr][2] = -1

def get_cell_edge_state(x, y):
    m = cell_details.get((x,y))
    if not m:
        return {'N':0,'E':0,'S':0,'W':0}
    return {
        'N': m[MAT_TOP[0]][MAT_TOP[1]],
        'E': m[MAT_RIGHT[0]][MAT_RIGHT[1]],
        'S': m[MAT_BOTTOM[0]][MAT_BOTTOM[1]],
        'W': m[MAT_LEFT[0]][MAT_LEFT[1]],
    }

def add_wall_between(a, b):
    if abs(a[0]-b[0]) + abs(a[1]-b[1]) != 1:
        return
    walls.add(frozenset((a,b)))

def is_wall_between(a, b):
    return frozenset((a,b)) in walls

def mark_exit(cell, side):
    x, y = cell
    exits.add((x, y, side))
