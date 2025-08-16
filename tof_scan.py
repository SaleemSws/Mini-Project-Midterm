"""ToF scanning + gimbal helpers + hysteresis"""
import time
from .config import (TOF_NUM_SAMPLES, TOF_SETTLE_SEC, TOF_DWELL_SEC, TOF_SAMPLE_INTERVAL,
                     OUTLIER_REJECT_PCT, WALL_THRESHOLD, WALL_MARGIN_OPEN, WALL_MARGIN_CLOSE,
                     RECHECK_BAND, EXIT_DIST_MM, GIMBAL_PITCH_SPEED, GIMBAL_YAW_SPEED,
                     GIMBAL_SETTLE_DELAY)
from .utils import rel_dir_to_gimbal_yaw, clamp_heading
from .mapgrid import (update_cell_matrix_edge, ensure_cell_matrix, print_cell_matrix,
                      mark_exit, frontiers, known_free, visited, add_wall_between)
from .markers import detect_and_record_marker

tof_distances = [0,0,0,0]  # update via sub_data_handler()

def sub_data_handler(sub_info):
    global tof_distances
    tof_distances = sub_info

def _read_tof_front():
    try:
        v = tof_distances[0]
        return 0 if v is None else int(v)
    except Exception:
        return 0

def _robust_reduce(samples):
    if not samples:
        return 0
    xs = sorted([max(0,int(s)) for s in samples if s is not None])
    if not xs:
        return 0
    k = max(0, int(len(xs) * OUTLIER_REJECT_PCT))
    core = xs[k: len(xs)-k] if len(xs) - 2*k > 0 else xs
    mid = core[len(core)//2] if core else 0
    return mid

def measure_direction(ep_gimbal, rel_dir):
    yaw = rel_dir_to_gimbal_yaw(rel_dir)
    ep_gimbal.moveto(pitch=-10, yaw=yaw, pitch_speed=GIMBAL_PITCH_SPEED, yaw_speed=GIMBAL_YAW_SPEED).wait_for_completed()
    time.sleep(TOF_SETTLE_SEC)
    samples = []
    t0 = time.time()
    while time.time() - t0 < TOF_DWELL_SEC:
        try:
            samples.append(_read_tof_front())
        except Exception:
            samples.append(0)
        time.sleep(TOF_SAMPLE_INTERVAL)
        if len(samples) >= TOF_NUM_SAMPLES:
            break
    d_est = _robust_reduce(samples)
    try:
        detect_and_record_marker(current_cell=None, heading=0, yaw_cmd_deg=yaw, d_est_mm=d_est)  # จะ override ใน caller
    except Exception:
        pass
    return d_est

def decide_walkable(prev_edge_val, dist):
    if prev_edge_val == 1:
        return dist > (WALL_THRESHOLD + WALL_MARGIN_OPEN)
    elif prev_edge_val == -1:
        return dist > (WALL_THRESHOLD + WALL_MARGIN_CLOSE)
    else:
        return dist > WALL_THRESHOLD
