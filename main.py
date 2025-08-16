"""จุดเริ่มต้นการรัน — โชว์ตัวอย่างการเรียกใช้โมดูลย่อย
หมายเหตุ: ต้องมี RoboMaster SDK ติดตั้งและเชื่อมต่อฮาร์ดแวร์ก่อน
"""
import time

try:
    from robomaster import robot, vision, camera
except Exception:
    robot = None

from .config import START_CELL, START_HEADING
from .mapgrid import (visited, known_free, frontiers, update_extents,
                      print_cell_matrix, set_cell_center_state)
from .tof_scan import sub_data_handler
from .markers import on_detect_marker
from .control import move_with_emergency

def run():
    print("EP Maze (modular) starting...")
    if robot is None:
        print("⚠️ RoboMaster SDK not available in this environment. Exiting demo.")
        return
    ep_robot = robot.Robot()
    ep_robot.initialize(conn_type="ap")  # ปรับตามการเชื่อมต่อของคุณ
    ep_chassis = ep_robot.chassis
    ep_gimbal  = ep_robot.gimbal
    ep_vision  = ep_robot.vision

    ep_robot.sensor.adaptor.sub_distance(freq=10, callback=sub_data_handler)
    ep_vision.sub_detect_info(name="marker", callback=on_detect_marker)

    current_cell = list(START_CELL)
    heading = START_HEADING
    visited.add(tuple(current_cell))
    known_free.add(tuple(current_cell))
    set_cell_center_state(tuple(current_cell), 1)
    update_extents(current_cell[0], current_cell[1])

    print("ลองขยับ 1 เซลล์ไปข้างหน้า (0.6m) แบบมี emergency check") 
    ok = move_with_emergency(ep_chassis, ep_gimbal, rel_dir=0, distance_m=0.6, heading=heading, current_cell=tuple(current_cell))
    print("move ok?", ok)

    print("เสร็จสิ้นตัวอย่าง")
    try:
        ep_robot.close()
    except Exception:
        pass

if __name__ == "__main__":
    run()
