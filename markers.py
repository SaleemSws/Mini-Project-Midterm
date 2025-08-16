"""งานกล้องและมาร์คเกอร์"""
import math, time
from .config import (CAMERA_HFOV_DEG, CAMERA_RES_WIDTH, CAMERA_RES_HEIGHT,
                     MARKER_SIZE_MM, CELL_SIZE, SNAP_TO_KNOWN_WALLS)
from .utils import clamp_heading
from .mapgrid import set_cell_center_state

# shared states (updated from vision callback)
markers_latest = []
markers_by_id = {}
markers_found = {}  # {(xf, yf): marker_id}

def on_detect_marker(marker_info):
    global markers_latest
    try:
        count = len(marker_info)
    except Exception:
        count = 0
    latest = []
    for i in range(0, count):
        try:
            x, y, w, h, info = marker_info[i]
            latest.append({"x": float(x), "y": float(y), "w": float(w), "h": float(h), "info": str(info)})
        except Exception:
            continue
    markers_latest = latest

def _update_marker_position(marker_id, xf, yf, bearing_deg=None):
    now = time.time()
    rec = markers_by_id.get(marker_id)
    if rec is None:
        markers_by_id[marker_id] = {"x": xf, "y": yf, "bearing": bearing_deg, "count": 1, "last": now}
    else:
        alpha = 0.4
        rec["x"] = (1 - alpha) * rec["x"] + alpha * xf
        rec["y"] = (1 - alpha) * rec["y"] + alpha * yf
        if bearing_deg is not None:
            rec["bearing"] = bearing_deg
        rec["count"] += 1
        rec["last"] = now
    # sync to markers_found (float keys, rounded)
    try:
        for k in [k for k, v in list(markers_found.items()) if str(v) == str(marker_id)]:
            try:
                del markers_found[k]
            except Exception:
                pass
        markers_found[(round(markers_by_id[marker_id]["x"], 4), round(markers_by_id[marker_id]["y"], 4))] = marker_id
    except Exception:
        pass

def detect_and_record_marker(current_cell, heading, yaw_cmd_deg=None, d_est_mm=None):
    if d_est_mm is None or d_est_mm <= 0:
        return
    if not markers_latest:
        return
    if yaw_cmd_deg is not None:
        base_deg = clamp_heading(heading + float(yaw_cmd_deg))
    else:
        base_deg = heading
    for mk in markers_latest:
        try:
            mx = float(mk.get("x", 0.5))
            my = float(mk.get("y", 0.5))
            mw = float(mk.get("w", 0.0))
            mh = float(mk.get("h", 0.0))
            marker_id = str(mk.get("info", "?"))

            d_tof = float(d_est_mm)
            if mh > 0.0:
                vfov = CAMERA_HFOV_DEG * (float(CAMERA_RES_HEIGHT) / float(CAMERA_RES_WIDTH))
                c = 1.4
                d_size = max(0.0, MARKER_SIZE_MM / max(1e-3, mh * c))
            else:
                d_size = 0.0

            if d_tof > 0 and d_size > 0:
                d_mm = 0.65 * d_tof + 0.35 * d_size
            elif d_tof > 0:
                d_mm = d_tof
            else:
                d_mm = d_size
            if d_mm <= 0:
                continue

            offset_deg = (mx - 0.5) * CAMERA_HFOV_DEG
            bearing_deg = (base_deg + offset_deg) % 360
            rad = math.radians(90.0 - bearing_deg)
            d_cells = float(d_mm) / float(CELL_SIZE)
            x0 = current_cell[0] + 0.5
            y0 = current_cell[1] + 0.5
            xf = x0 + math.cos(rad) * d_cells
            yf = y0 + math.sin(rad) * d_cells

            _update_marker_position(marker_id, xf, yf, bearing_deg=bearing_deg)
            set_cell_center_state(current_cell, 2)
        except Exception:
            continue
