"""การควบคุมการเคลื่อนที่, emergency, centering PD, alignment"""
import time, math
from .config import (MOVE_SPEED, SLEEP_AFTER_MOVE, EMERGENCY_BRAKE_MM,
                     TARGET_WALL_MIN_MM, TARGET_WALL_MAX_MM,
                     CENTER_KP, CENTER_KD, CENTER_MAX_SPEED, CENTER_MIN_SPEED,
                     CENTER_TOL_MM, CENTER_TIMEOUT_S, CENTER_DT,
                     GIMBAL_PITCH_SPEED, GIMBAL_YAW_SPEED, GIMBAL_SETTLE_DELAY)
from .utils import rel_dir_to_gimbal_yaw
from .tof_scan import _read_tof_front
from .markers import detect_and_record_marker
from .mapgrid import get_cell_edge_state

def move_with_emergency(ep_chassis, ep_gimbal, rel_dir, distance_m=0.6, speed=MOVE_SPEED, heading=None, current_cell=None):
    try:
        yaw_cmd = rel_dir_to_gimbal_yaw(rel_dir)
        ep_gimbal.moveto(pitch=0, yaw=yaw_cmd, pitch_speed=GIMBAL_PITCH_SPEED, yaw_speed=GIMBAL_YAW_SPEED).wait_for_completed()
        time.sleep(0.02)
        try:
            detect_and_record_marker(current_cell or (0,0), heading or 0, yaw_cmd_deg=yaw_cmd, d_est_mm=_read_tof_front())
        except Exception:
            pass
    except Exception:
        pass

    v_mm = _read_tof_front()
    if v_mm > 0 and v_mm <= EMERGENCY_BRAKE_MM:
        print(f"🧱 Emergency brake before move at ~{v_mm} mm; movement aborted")
        return False

    d = int(rel_dir) % 360
    try:
        if d == 0:
            ep_chassis.move(x=distance_m, y=0, z=0, xy_speed=speed).wait_for_completed()
        elif d == 180:
            ep_chassis.move(x=-distance_m, y=0, z=0, xy_speed=speed).wait_for_completed()
        elif d == 90:
            ep_chassis.move(x=0, y=distance_m, z=0, xy_speed=speed).wait_for_completed()
        elif d == 270:
            ep_chassis.move(x=0, y=-distance_m, z=0, xy_speed=speed).wait_for_completed()
    except Exception as e:
        print(f"⚠️ Move failed: {e}")
        return False

    ep_chassis.drive_speed(x=0,y=0,z=0)
    time.sleep(SLEEP_AFTER_MOVE)
    return True

def center_in_cell_pd(ep_chassis, ep_gimbal, is_real_wall_rel, quick_distance, emergency_limit_mm=EMERGENCY_BRAKE_MM):
    t0 = time.time()
    last_ex = 0.0
    last_ey = 0.0
    target = float((TARGET_WALL_MIN_MM + TARGET_WALL_MAX_MM)/2)

    def with_min(v):
        if abs(v) < 1e-6:
            return 0.0
        s = CENTER_MIN_SPEED
        return math.copysign(max(s, min(abs(v), CENTER_MAX_SPEED)), v)

    while True:
        dF = quick_distance(0)   if is_real_wall_rel(0)   else 0
        dB = quick_distance(180) if is_real_wall_rel(180) else 0
        dR = quick_distance(90)  if is_real_wall_rel(90)  else 0
        dL = quick_distance(270) if is_real_wall_rel(270) else 0

        any_mm = [v for v in (dF,dB,dR,dL) if v>0]
        if any_mm and min(any_mm) <= emergency_limit_mm:
            break

        ex_mm = 0.0; ey_mm = 0.0
        have_FB = (dF > 0) or (dB > 0)
        have_RL = (dR > 0) or (dL > 0)
        if have_FB:
            if dF > 0 and dB > 0:
                ex_mm = (target - dF) - (target - dB)
            elif dF > 0:
                ex_mm = (target - dF)
            elif dB > 0:
                ex_mm = -(target - dB)
        if have_RL:
            if dR > 0 and dL > 0:
                ey_mm = (target - dR) - (target - dL)
            elif dR > 0:
                ey_mm = (target - dR)
            elif dL > 0:
                ey_mm = -(target - dL)

        if ((not have_FB) or abs(ex_mm) <= CENTER_TOL_MM) and ((not have_RL) or abs(ey_mm) <= CENTER_TOL_MM):
            break

        ex_m = ex_mm / 1000.0
        ey_m = ey_mm / 1000.0
        dex = (ex_m - last_ex) / max(1e-3, CENTER_DT)
        dey = (ey_m - last_ey) / max(1e-3, CENTER_DT)
        vx = CENTER_KP * ex_m + CENTER_KD * dex
        vy = CENTER_KP * ey_m + CENTER_KD * dey
        last_ex, last_ey = ex_m, ey_m

        if have_FB: vx = with_min(vx)
        else:       vx = 0.0
        if have_RL: vy = with_min(vy)
        else:       vy = 0.0

        ep_chassis.drive_speed(x=vx, y=vy, z=0)
        time.sleep(CENTER_DT)
        if time.time() - t0 > CENTER_TIMEOUT_S:
            break

    ep_chassis.drive_speed(x=0,y=0,z=0)
