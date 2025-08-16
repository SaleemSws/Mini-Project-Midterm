"""ค่าคงที่/พารามิเตอร์กลางของระบบ"""

# ===== Map size =====
MAP_WIDTH  = 7
MAP_HEIGHT = 7

# ===== Cell & walls =====
CELL_SIZE = 600              # mm
WALL_THRESHOLD = 500         # mm: <= ถือว่ากำแพง/ตัน

# ===== Exits =====
EXIT_DIST_MM = 500

# ===== Gimbal/ToF =====
GIMBAL_PITCH_SPEED = 480
GIMBAL_YAW_SPEED   = 480
GIMBAL_SETTLE_DELAY = 0.04

TOF_NUM_SAMPLES     = 4
TOF_SETTLE_SEC      = 0.06
TOF_DWELL_SEC       = 0.12
TOF_SAMPLE_INTERVAL = 0.015
OUTLIER_REJECT_PCT  = 0.15
WALL_MARGIN_OPEN    = 80
WALL_MARGIN_CLOSE   = 40
RECHECK_BAND        = 60

# ===== Movement =====
MOVE_SPEED = 3.0
SLEEP_AFTER_MOVE = 0.02
EMERGENCY_BRAKE_MM = 190
EMERGENCY_CHECK_INTERVAL = 0.02

# ===== Centering PD =====
CENTER_KP        = 1.6
CENTER_KD        = 0.10
CENTER_MAX_SPEED = 0.38
CENTER_MIN_SPEED = 0.08
CENTER_TOL_MM    = 25
CENTER_TIMEOUT_S = 1.2
CENTER_DT        = 0.08

# ===== Desired wall distance band =====
TARGET_WALL_MIN_MM = 150
TARGET_WALL_MAX_MM = 260

# ===== Narrow/Corridor handling =====
NARROW_WALL_MIN_MM = 200
NARROW_WALL_MAX_MM = 240
NARROW_ONLY_APPROACH = True
CORRIDOR_WALL_MIN_MM = 200
CORRIDOR_WALL_MAX_MM = 260
CORRIDOR_ONLY_APPROACH = True

# ===== Start pose =====
START_CELL = (2, 0)
START_HEADING = 0  # 0=N, 90=E, 180=S, 270=W

# ===== Camera / Markers =====
CAMERA_HFOV_DEG   = 120.0
CAMERA_RES_WIDTH  = 1280
CAMERA_RES_HEIGHT = 720
MARKER_SIZE_MM    = 70
SNAP_TO_KNOWN_WALLS = True

# ===== Alignment =====
ALIGN_TOLERANCE_DEG = 2.0
ALIGN_Z_SPEED       = 100
NEAR_WALL_ALIGN_SKIP_MM = 450
