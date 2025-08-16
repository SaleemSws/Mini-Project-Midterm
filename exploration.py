"""ลูปสำรวจแบบกองซ้อน (stack-based) + frontier"""
import time
from .mapgrid import (visited, known_free, frontiers, dead_ends,
                      update_extents, set_cell_center_state, add_wall_between,
                      print_cell_matrix)
from .utils import clamp_heading, get_next_position, in_bounds
from .tof_scan import measure_direction, decide_walkable, _read_tof_front
from .config import (WALL_THRESHOLD, RECHECK_BAND, GIMBAL_SETTLE_DELAY, EXIT_DIST_MM)
from .navigation import find_best_frontier, find_path_to
from .markers import detect_and_record_marker

def scan_with_gimbal(ep_gimbal, pos, heading, create_dirs, update_edge, mark_exit_fn):
    directions_data = {}
    order = [(0,"หน้า"), (270,"ซ้าย"), (90,"ขวา"), (180,"หลัง")]
    for rel, direction_name in order:
        world_heading = clamp_heading(heading + rel)
        nx, ny = get_next_position(pos[0], pos[1], world_heading)
        out_of_bounds = not in_bounds(nx, ny)

        dist1 = measure_direction(ep_gimbal, rel)
        pr, pc = create_dirs['edge_idx'](rel)
        prev_val = create_dirs['get_prev'](pos, pr, pc)

        if abs(dist1 - WALL_THRESHOLD) < RECHECK_BAND:
            dist2 = measure_direction(ep_gimbal, rel)
            dist  = int((dist1 + dist2)/2)
        else:
            dist  = dist1

        if out_of_bounds and dist and dist > EXIT_DIST_MM:
            try:
                mark_exit_fn(pos, create_dirs['heading_to_side'](world_heading))
            except Exception:
                pass

        can_walk = decide_walkable(prev_val, dist)
        update_edge(pos, rel, can_walk, out_of_bounds=out_of_bounds)

        if can_walk and not out_of_bounds:
            known_free.add((nx, ny))
            if (nx, ny) not in visited:
                frontiers.add((nx, ny))
        else:
            add_wall_between(pos, (nx, ny))
            frontiers.discard((nx, ny))
            known_free.discard((nx, ny))

        directions_data[rel] = {
            "name": direction_name,
            "world_heading": world_heading,
            "next_pos": (nx, ny),
            "distance": dist,
            "can_walk": can_walk,
            "visited": (nx, ny) in visited
        }
    time.sleep(GIMBAL_SETTLE_DELAY)
    return directions_data
