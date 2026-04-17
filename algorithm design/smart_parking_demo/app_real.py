# app.py
# 虚拟多层车库 Demo（Flask + Canvas）
# 功能：
# 1) 多层车库网格可视化（空位/占用/入口/电梯/障碍）
# 2) 输入车牌 -> 推荐车位（BFS最短路 + 选最短）-> 返回路径
# 3) 确认停车：绑定 plate <-> spot
# 4) 反向寻车：输入 plate 或 spot_id，定位并给出从电梯到车位路径
# 6: 坡道（可上/下层连接点）



from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Any
from flask import Flask, jsonify, render_template, request ,send_from_directory
from collections import deque
import heapq
import time
import sqlite3
import os
import json
import uuid
import threading
import time
from werkzeug.utils import secure_filename


AGV_TASKS: list[dict[str, Any]] = []
app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "parking.db")
AGV_STEP_PER_TICK = 1  # 每次 tick 走几格（想更快就调大一点）
UPLOAD_DIR = os.path.join(app.root_path, "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
DB_PATH = "parking.db"

def db_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def db_init():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()

        # cars 表
        cur.execute("""
        CREATE TABLE IF NOT EXISTS cars(
            plate TEXT PRIMARY KEY,
            spot_id TEXT,
            floor INTEGER,
            r INTEGER,
            c INTEGER,
            time_in REAL,
            photo_name TEXT
        )
        """)

        # events 表（兼容旧库：自动补字段）
        cur.execute("""
        CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts REAL NOT NULL,
            type TEXT NOT NULL,
            plate TEXT,
            spot_id TEXT,
            floor INTEGER,
            detail_json TEXT
        )
        """)

        # ---- 自动迁移：旧 parking.db 可能缺 plate / detail_json 等列 ----
        cur.execute("PRAGMA table_info(events)")
        existing_cols = {row[1] for row in cur.fetchall()}  # row[1] 是列名

        need_cols = {
            "plate": "TEXT",
            "spot_id": "TEXT",
            "floor": "INTEGER",
            "detail_json": "TEXT",
        }
        for col, col_type in need_cols.items():
            if col not in existing_cols:
                cur.execute(f"ALTER TABLE events ADD COLUMN {col} {col_type}")



        # 车位纠错覆盖表
        cur.execute("""
        CREATE TABLE IF NOT EXISTS spot_overrides(
            spot_id TEXT PRIMARY KEY,
            override_status TEXT NOT NULL,
            updated_at REAL NOT NULL
        )
        """)

        ensure_events_schema(conn)
        conn.commit()


def ensure_events_schema(conn: sqlite3.Connection) -> None:
    """
    兼容旧版 events 表结构：缺列就 ALTER TABLE 补列（只增不减）。
    """
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='events'")
    if not cur.fetchone():
        return

    cur.execute("PRAGMA table_info(events)")
    existing = {row[1] for row in cur.fetchall()}

    # 这些是新代码会用到的列
    needed = {
        "ts": "TEXT",
        "type": "TEXT",
        "plate": "TEXT",
        "spot_id": "TEXT",
        "floor": "INTEGER",
        "detail_json": "TEXT",
        # 兼容旧版 NOT NULL detail
        "detail": "TEXT",
    }

    for col, col_type in needed.items():
        if col not in existing:
            cur.execute(f"ALTER TABLE events ADD COLUMN {col} {col_type}")



# ============ 地图编码 ============
# 0: 可走通道
# 1: 障碍/墙
# 2: 车位(空)
# 3: 车位(占用)
# 8: 入口
# 9: 电梯/楼梯厅（寻车时作为起点更合理）
# 10: 单行 →（只能向右走）
# 11: 单行 ←（只能向左走）
# 12: 单行 ↑（只能向上走）
# 13: 单行 ↓（只能向下走）


Cell = int
Coord = Tuple[int, int]  # (r, c)
# === 反查表：坐标 -> spot_id ===
coord_to_spot: Dict[Tuple[int, int, int], str] = {}  # (floor, r, c) -> spot_id


# drop_id 要唯一，coord 用 [r,c]
AGV_DROPOFFS = {
    1: [
        {"drop_id": "D1", "name": "交接区D1", "coord": [2, 3]},
        {"drop_id": "D2", "name": "交接区D2", "coord": [2, 25]},
        {"drop_id": "D3", "name": "交接区D3", "coord": [2, 55]},
    ],
    2: [
        {"drop_id": "D1", "name": "交接区D1", "coord": [2, 3]},
        {"drop_id": "D2", "name": "交接区D2", "coord": [2, 25]},
        {"drop_id": "D3", "name": "交接区D3", "coord": [2, 55]},
    ],
}

@dataclass
class Task:
    task_id: str
    type: str            # "PARK" | "LEAVE" | "FIND"
    plate: str
    spot_id: Optional[str]
    floor: Optional[int]
    mode: str            # "HUMAN" | "AGV"
    status: str          # "WAITING" | "RUNNING" | "DONE" | "ERROR"
    created_at: float
    finished_at: Optional[float] = None


@dataclass
class Spot:
    spot_id: str
    floor: int
    coord: Coord

@dataclass
class CarRecord:
    plate: str
    spot_id: str
    floor: int
    coord: Coord
    time_in: float
    photo_name: Optional[str] = None


# ===== AGV Simulation =====

@dataclass
class AgvTask:
    task_id: str
    plate: str
    type: str              # "INBOUND" | "OUTBOUND"
    floor: int
    start: Tuple[int,int]  # (r,c) dropoff or spot coord
    goal: Tuple[int,int]   # (r,c) spot or dropoff coord
    spot_id: Optional[str] = None
    status: str = "WAITING"  # WAITING/RUNNING/DONE/ERROR
    msg: str = ""

@dataclass
class Agv:
    agv_id: str
    floor: int
    r: int
    c: int
    status: str = "IDLE"     # IDLE/MOVING/ERROR
    current_task_id: Optional[str] = None
    path: Optional[List[Tuple[int,int]]] = None
    path_idx: int = 0
    speed_cells_per_tick: int = 1  # 每 tick 走几格（先 1 最稳）



# ============ 构造一个虚拟多层车库 ============
# 为了演示清晰：每层 12x18 的网格；一些障碍/墙；若干车位分布在左右两侧
ROWS, COLS = 50, 100

def find_cell(grid: List[List[Cell]], value: Cell) -> Optional[Coord]:
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] == value:
                return (r, c)
    return None


def list_dropoffs() -> list[dict]:
    """
    把每层所有入口(8)当作交接区：IN1/IN2/IN3...
    返回 [{id,floor,coord}, ...]
    """
    items = []
    idx = 1
    for f in range(1, FLOOR_COUNT + 1):
        grid = floors_data[f]
        for r in range(ROWS):
            for c in range(COLS):
                if grid[r][c] == 8:
                    items.append({"id": f"IN{idx}", "floor": f, "coord": [r, c]})
                    idx += 1
    return items



def find_all_cells(grid: List[List[Cell]], value: Cell) -> List[Coord]:
    out: List[Coord] = []
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] == value:
                out.append((r, c))
    return out


def in_bounds(r: int, c: int) -> bool:
    return 0 <= r < ROWS and 0 <= c < COLS

DIRS = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}

ARROW_ALLOWED = {
    10: ["R"],  # →
    11: ["L"],  # ←
    12: ["U"],  # ↑
    13: ["D"],  # ↓
}

# 2D 图
def neighbors_dir(grid: List[List[Cell]], r: int, c: int) -> List[Coord]:
    """
    有向邻居：
    - 普通通道：四方向
    - 单行箭头格：只允许箭头方向出边
    """
    cell = grid[r][c]
    allowed = ARROW_ALLOWED.get(cell)

    out: List[Coord] = []
    if allowed is None:
        # 普通格：四方向
        for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
            nr, nc = r + dr, c + dc
            if in_bounds(nr, nc):
                out.append((nr, nc))
    else:
        # 单行格：只允许某些方向
        for d in allowed:
            dr, dc = DIRS[d]
            nr, nc = r + dr, c + dc
            if in_bounds(nr, nc):
                out.append((nr, nc))
    return out


def passable(cell: Cell) -> bool:
    # 可走：通道0、入口8、电梯9；车位2/3本身不可当作“走道”，
    # 但我们允许“终点”落在车位上（BFS时特殊处理）
    return cell in (0, 6, 8, 9, 10, 11, 12, 13)


def build_dropoff_zones_for_floor(grid: List[List[int]], floor: int):
    """从入口(8)附近找一个交接区坐标，做成多个 dropoff 点"""
    zones = []
    rows, cols = len(grid), len(grid[0])
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 8:
                # 在入口周围找一个可走通道(0)作为 dropoff
                for dr, dc in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
                    rr, cc = r+dr, c+dc
                    if 0 <= rr < rows and 0 <= cc < cols and grid[rr][cc] == 0:
                        zones.append({
                            "drop_id": f"F{floor}-D{len(zones)+1}",
                            "floor": floor,
                            "coord": [rr, cc],
                            "near_entry": [r, c],
                        })
                        break
    # 去重（可能多个入口找到同一个点）
    uniq = {}
    for z in zones:
        key = (z["floor"], z["coord"][0], z["coord"][1])
        uniq[key] = z
    return list(uniq.values())


def neighbors(r: int, c: int) -> List[Coord]:
    dirs = [(1,0), (-1,0), (0,1), (0,-1)]
    out = []
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc):
            out.append((nr, nc))
    return out


def make_floor_layout(seed: int) -> List[List[Cell]]:
    """
    更真实的车库生成（50x100 规模也能跑）：
    - A/B/C 三分区
    - 横向主通道 + 两条纵向主通道（分区隔离）
    - 分区内部：成排车位带 + 车道
    - 规则柱网（不堵主路）
    - 多入口/多电梯/多坡道
    """
    g = [[1 for _ in range(COLS)] for _ in range(ROWS)]

    # ---------- 1) 先开“可走区域” ----------
    for r in range(1, ROWS - 1):
        for c in range(1, COLS - 1):
            g[r][c] = 0  # 通道底色

    # 分区边界（A|B|C）对应两条纵向主通道
    c1 = COLS // 3
    c2 = 2 * COLS // 3

    # 横向主通道（贯穿）
    main_r = ROWS // 2
    for c in range(1, COLS - 1):
        g[main_r][c] = 0

    # 纵向主通道（分隔 A/B/C）
    for r in range(1, ROWS - 1):
        g[r][c1] = 0
        g[r][c2] = 0

    # ---------- 2) 规则柱网（不堵主通道） ----------
    for r in range(3, ROWS - 3, 6):
        for c in range(3, COLS - 3, 8):
            if r != main_r and c not in (c1, c2):
                g[r][c] = 1

    # ---------- 3) 分区内“成排车位带” ----------
    # 真实车库常见：车位成排（两侧是车位，中间是车道）
    # 我们在每个分区内部设置若干“车位带”
    def place_parking_rows(left: int, right: int):
        # 每隔 4 行做一条“车位带”
        # 结构：车位行(2/3) + 车道行(0) + 车位行(2/3)
        # 避开主通道 main_r
        for base_r in range(4, ROWS - 5, 6):
            if abs(base_r - main_r) <= 1:
                continue

            spot_r1 = base_r
            lane_r = base_r + 1
            spot_r2 = base_r + 2

            # lane 保持通道
            for c in range(left, right):
                g[lane_r][c] = 0

            # 在 spot_r1 / spot_r2 放车位（每隔 2 列一个）
            for c in range(left, right):
                if c % 2 == 0:
                    g[spot_r1][c] = 2
                    g[spot_r2][c] = 2

            # 每条带打通若干“竖向连接口”（更像真实支路）
            for rr in range(spot_r1, spot_r2 + 1):
                for cc in range(left, right, 12):
                    g[rr][cc] = 0

    # A 区 / B 区 / C 区范围
    A_left, A_right = 2, c1 - 1
    B_left, B_right = c1 + 1, c2 - 1
    C_left, C_right = c2 + 1, COLS - 2

    place_parking_rows(A_left, A_right)
    place_parking_rows(B_left, B_right)
    place_parking_rows(C_left, C_right)

    # ---------- 4) 多入口 / 多电梯 / 多坡道 ----------
    # 入口（8）建议在边缘靠通道处
    entrances = [(ROWS - 2, 2), (ROWS - 2, COLS - 3), (1, COLS // 2)]
    for (r, c) in entrances:
        g[r][c] = 8

    # 电梯（9）分布在不同区域
    elevators = [(ROWS - 2, COLS // 2), (2, 2), (2, COLS - 3)]
    for (r, c) in elevators:
        g[r][c] = 9

    # 坡道（6）用于跨层连接（同坐标跨层）
    ramps = [(1, 4), (1, COLS - 5), (ROWS - 3, COLS // 2)]
    for (r, c) in ramps:
        g[r][c] = 6

    # ---------- 5) 单行道箭头（10~13）示意 ----------
    # 让主通道部分做单行：10→, 11←, 12↑, 13↓
    # 举例：横向主通道向右单行
    for c in range(2, COLS - 2):
        if g[main_r][c] == 0:
            g[main_r][c] = 10  # → 单行

    # ---------- 6) 按 seed 稳定生成部分占用 ----------
    # 约 30% 占用
    for r in range(ROWS):
        for c in range(COLS):
            if g[r][c] == 2:
                key = (seed * 131 + r * 17 + c * 23) % 10
                if key in (0, 1, 2):
                    g[r][c] = 3

    return g



# floors_data[floor] = grid
FLOOR_COUNT = 3
# 1) 这里：先生成每层网格
floors_data: Dict[int, List[List[Cell]]] = {f: make_floor_layout(seed=100 + f) for f in range(1, FLOOR_COUNT + 1)}

#  2) 就在这里插入：DROPOFFS + AGVS 初始化（你问的这段）
DROPOFFS_BY_FLOOR: Dict[int, List[dict]] = {}
for f in range(1, FLOOR_COUNT + 1):
    DROPOFFS_BY_FLOOR[f] = build_dropoff_zones_for_floor(floors_data[f], f)

AGVS: Dict[str, Agv] = {}
AGV_TASKS: List[AgvTask] = []
AGV_LOCK = threading.Lock()

if DROPOFFS_BY_FLOOR.get(1) and len(DROPOFFS_BY_FLOOR[1]) > 0:
    rr, cc = DROPOFFS_BY_FLOOR[1][0]["coord"]
else:
    rr, cc = 1, 1

AGVS["AGV-1"] = Agv(agv_id="AGV-1", floor=1, r=rr, c=cc)

# spot registry
# spot_status[(floor, spot_id)] = FREE/OCCUPIED
spots_by_id: Dict[str, Spot] = {}
spot_status: Dict[Tuple[int, str], str] = {}

def zone_of_coord(c: int) -> str:
    # 你可以按地图宽度微调阈值
    if c < COLS // 3:
        return "A"
    elif c < 2 * COLS // 3:
        return "B"
    else:
        return "C"


def build_spots_from_grids() -> None:
    spots_by_id.clear()
    spot_status.clear()
    coord_to_spot.clear()

    for floor, grid in floors_data.items():
        # 每个分区各自编号，更符合真实习惯：A-001, A-002...
        zone_counter = {"A": 0, "B": 0, "C": 0}

        for r in range(ROWS):
            for c in range(COLS):
                if grid[r][c] in (2, 3):
                    zone = zone_of_coord(c)
                    zone_counter[zone] += 1
                    spot_id = f"F{floor}-{zone}-{zone_counter[zone]:03d}"

                    s = Spot(spot_id=spot_id, floor=floor, coord=(r, c))
                    spots_by_id[spot_id] = s

                    status = "OCCUPIED" if grid[r][c] == 3 else "FREE"
                    spot_status[(floor, spot_id)] = status
                    coord_to_spot[(floor, r, c)] = spot_id

def db_load_cars_into_memory():
    plate_to_spot.clear()
    spot_to_plate.clear()

    conn = db_conn()
    rows = conn.execute("SELECT * FROM cars").fetchall()
    conn.close()

    for row in rows:
        rec = CarRecord(
            plate=row["plate"],
            spot_id=row["spot_id"],
            floor=row["floor"],
            coord=(row["r"], row["c"]),
            time_in=row["time_in"],
            photo_name=row["photo_name"]
        )
        plate_to_spot[rec.plate] = rec
        spot_to_plate[rec.spot_id] = rec.plate
        # 车位标记占用
        if rec.spot_id in spots_by_id:
            mark_spot_occupied(rec.spot_id, True)


def db_log_event(ev_type: str,
                 plate: Optional[str] = None,
                 spot_id: Optional[str] = None,
                 floor: Optional[int] = None,
                 detail: Optional[dict] = None) -> None:
    payload_json = json.dumps(detail or {}, ensure_ascii=False)

    with sqlite3.connect(DB_PATH) as conn:
        ensure_events_schema(conn)
        cur = conn.cursor()

        cur.execute("PRAGMA table_info(events)")
        cols = {row[1] for row in cur.fetchall()}

        fields = ["ts", "type"]
        values = [now_ts(), ev_type]

        if "plate" in cols:
            fields.append("plate"); values.append(plate)
        if "spot_id" in cols:
            fields.append("spot_id"); values.append(spot_id)
        if "floor" in cols:
            fields.append("floor"); values.append(floor)

        if "detail_json" in cols:
            fields.append("detail_json"); values.append(payload_json)
        if "detail" in cols:
            # 避免旧表 detail NOT NULL 导致插入失败
            fields.append("detail"); values.append(payload_json)

        q = f"INSERT INTO events ({', '.join(fields)}) VALUES ({', '.join(['?']*len(values))})"
        cur.execute(q, values)
        conn.commit()



build_spots_from_grids()

# 双向哈希表：反向寻车的核心
plate_to_spot: Dict[str, CarRecord] = {}
spot_to_plate: Dict[str, str] = {}  # spot_id -> plate
agv_state = {
    "busy": False,
    "pos": (1, 0, 0),     # (floor,r,c) 初始位置：后面会在 dropoff 里初始化
    "path": [],           # 当前要走的 [[f,r,c],...]
    "path_i": 0,          # 走到第几步
    "task": None,         # 当前任务 dict
}

agv_queue = deque()  # 任务队列：先进先出


db_init()
db_load_cars_into_memory()


State = Tuple[int, int, int]  # (floor, r, c)

def neighbors_3d(floor: int, r: int, c: int) -> List[State]:
    """
    3D 邻居：
    1) 同层上下左右移动
    2) 如果当前位置是坡道(6)，允许 floor±1 跨层到“同一坐标的坡道格”
    """
    out: List[State] = []
    grid = floors_data[floor]

    # 同层有向四邻（支持单行道）
    grid2 = floors_data[floor]
    for nr, nc in neighbors_dir(grid2, r, c):
        out.append((floor, nr, nc))


    # 跨层：坡道连接
    if grid[r][c] == 6:
        if floor < FLOOR_COUNT:
            out.append((floor + 1, r, c))
        if floor > 1:
            out.append((floor - 1, r, c))

    return out

def bfs_shortest_path(grid: List[List[Cell]], start: Coord, goal: Coord) -> Optional[List[Coord]]:
    """
    BFS 最短路：网格无权
    允许 goal 是车位格子（2或3），其余时候只能走 passable
    """
    sr, sc = start
    gr, gc = goal

    q = deque([start])
    prev: Dict[Coord, Optional[Coord]] = {start: None}

    while q:
        cur = q.popleft()
        if cur == goal:
            break
        for nb in neighbors(*cur):
            if nb in prev:
                continue
            r, c = nb
            cell = grid[r][c]
            if nb == goal:
                # 终点允许落在车位上
                prev[nb] = cur
                q.append(nb)
            else:
                if passable(cell):
                    prev[nb] = cur
                    q.append(nb)

    if goal not in prev:
        return None

    # reconstruct
    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path

def bfs_3d_all(start: State) -> Tuple[Dict[State, Optional[State]], Dict[State, int]]:
    """
    从 start 出发做 3D BFS，返回：
    - prev：回溯路径用
    - dist：最短距离（步数）
    说明：同层移动/跨层移动都算 1 步（简单且好讲）
    """
    q = deque([start])
    prev: Dict[State, Optional[State]] = {start: None}
    dist: Dict[State, int] = {start: 0}

    while q:
        cur = q.popleft()
        cf, cr, cc = cur

        for nf, nr, nc in neighbors_3d(cf, cr, cc):
            if (nf, nr, nc) in prev:
                continue

            cell = floors_data[nf][nr][nc]

            # 非终点格：必须 passable
            # 终点如果是车位（2/3）我们也允许到达（由上层逻辑决定）
            if passable(cell):
                prev[(nf, nr, nc)] = cur
                dist[(nf, nr, nc)] = dist[cur] + 1
                q.append((nf, nr, nc))
            else:
                # 车位格不允许当通道，但允许作为“终点”使用：
                # 这里不入队，终点判断在推荐/找车时用“邻接到车位”的方式处理更稳。
                pass

    return prev, dist


def bfs_3d_all_multi(starts: List[State]) -> Tuple[Dict[State, Optional[State]], Dict[State, int]]:
    """
    多源 BFS：把多个 start 同时入队，得到“到最近起点”的最短路
    """
    q = deque()
    prev: Dict[State, Optional[State]] = {}
    dist: Dict[State, int] = {}

    for s in starts:
        q.append(s)
        prev[s] = None
        dist[s] = 0

    while q:
        cf, cr, cc = q.popleft()

        for nf, nr, nc in neighbors_3d(cf, cr, cc):
            if (nf, nr, nc) in prev:
                continue

            cell = floors_data[nf][nr][nc]
            if passable(cell):
                prev[(nf, nr, nc)] = (cf, cr, cc)
                dist[(nf, nr, nc)] = dist[(cf, cr, cc)] + 1
                q.append((nf, nr, nc))

    return prev, dist


def reconstruct_path_3d(prev: Dict[State, Optional[State]], goal: State) -> Optional[List[State]]:
    if goal not in prev:
        return None
    path: List[State] = []
    cur: Optional[State] = goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path


def list_free_spots_on_floor(floor: int) -> List[Spot]:
    free_spots = []
    for (f, sid), st in spot_status.items():
        if f == floor and st == "FREE":
            free_spots.append(spots_by_id[sid])
    return free_spots


def _new_agv_task_id():
    return "A" + uuid.uuid4().hex[:8].upper()


def recommend_spot(plate: str) -> Tuple[Optional[Spot], Optional[List[List[int]]], str]:
    """
    跨层推荐：
    - 从“入口所在楼层”的入口格出发做一次 3D BFS（只在通道/坡道/入口/电梯上走）
    - 对每个空车位：取它周围四邻中 dist 最小的那个，再 +1 作为到车位距离
    - 选全场最短的车位
    - 回溯通道路径 + 最后补上车位格（便于前端画到车位上）
    """
    # 入口默认在 1 楼（你也可以扩展：每层都有入口）
    entry_floor = 1
    entries = find_all_cells(floors_data[entry_floor], 8)
    if not entries:
        return None, None, "未找到入口"

    starts: List[State] = [(entry_floor, r, c) for (r, c) in entries]
    prev, dist = bfs_3d_all_multi(starts)


    heap: List[Tuple[int, str, State]] = []  # (total_dist, spot_id, best_neighbor_state)

    for (f, sid), st in spot_status.items():
        if st != "FREE":
            continue
        s = spots_by_id[sid]
        sf, (sr, sc) = s.floor, s.coord

        # 找到车位周围可达的通道格
        best_nb: Optional[State] = None
        best_d = None

        for nr, nc in neighbors(sr, sc):
            nb = (sf, nr, nc)
            if nb in dist:  # nb 是可达通道格
                d = dist[nb] + 1  # 再走一步进车位
                if best_d is None or d < best_d:
                    best_d = d
                    best_nb = nb

        if best_d is not None and best_nb is not None:
            heapq.heappush(heap, (best_d, sid, best_nb))

    if not heap:
        return None, None, "当前没有可达的空闲车位"

    best_d, sid, best_nb = heapq.heappop(heap)
    spot = spots_by_id[sid]

    # 回溯到 best_nb 的路径（通道路径）
    path_states = reconstruct_path_3d(prev, best_nb)
    if not path_states:
        return None, None, "路径回溯失败"

    # 最后补上车位格（车位本身不在 prev/dist 里）
    goal_state: State = (spot.floor, spot.coord[0], spot.coord[1])
    path_states.append(goal_state)

    # 前端要画：把 (floor,r,c) 变成 [floor,r,c]
    path_out = [[f, r, c] for (f, r, c) in path_states]
    return spot, path_out, f"推荐 {sid}（跨层预计步数 {best_d}）"

def recommend_for_plate(plate: str) -> dict:
    plate = (plate or "").strip().upper()
    if not plate:
        return {"ok": False, "msg": "缺少车牌"}

    if plate in plate_to_spot:
        rec = plate_to_spot[plate]
        return {"ok": True, "msg": "该车已在库内", "spot_id": rec.spot_id, "floor": rec.floor, "goal": rec.coord}

    spot, path, msg = recommend_spot(1)  # 或按你的逻辑取 floor
    if not spot:
        return {"ok": False, "msg": msg or "无可用车位"}

    return {"ok": True, "msg": msg or "推荐成功", "spot_id": spot.spot_id, "floor": spot.floor, "goal": spot.coord}

def find_path_on_floor(floor: int, start: tuple[int, int], goal: tuple[int, int]):
    if floor not in floors_data:
        return None
    grid = floors_data[floor]
    rows, cols = len(grid), len(grid[0])

    def inb(r, c): return 0 <= r < rows and 0 <= c < cols

    # goal 不可通行：换成 goal 周围可通行点
    if not passable(grid, goal[0], goal[1]):
        candidates = []
        for nr, nc in neighbors_dir(grid, goal[0], goal[1]):
            if passable(grid, nr, nc):
                candidates.append((nr, nc))
        if not candidates:
            return None
        # 离 start 最近的那个
        candidates.sort(key=lambda p: abs(p[0]-start[0]) + abs(p[1]-start[1]))
        real_goal = candidates[0]
        append_goal = True
    else:
        real_goal = goal
        append_goal = False

    q = deque([start])
    prev = {start: None}

    while q:
        cur = q.popleft()
        if cur == real_goal:
            break
        for nr, nc in neighbors_dir(grid, cur[0], cur[1]):
            nxt = (nr, nc)
            if nxt in prev:
                continue
            if not passable(grid, nr, nc):
                continue
            prev[nxt] = cur
            q.append(nxt)

    if real_goal not in prev:
        return None

    # 还原路径
    path = []
    cur = real_goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()

    if append_goal:
        path.append(goal)
    return path

def agv_tick_once():
    """让 AGV 按队列执行任务，每次 tick 走一格"""
    with AGV_LOCK:
        agv = AGVS.get("AGV-1")
        if not agv:
            return

        # 1) 如果空闲，取一个 WAITING 任务
        if agv.status == "IDLE":
            for t in AGV_TASKS:
                if t.status == "WAITING":
                    # 给AGV分配任务
                    t.status = "RUNNING"
                    agv.current_task_id = t.task_id
                    agv.floor = t.floor

                    # 规划路径（start->goal）
                    path = find_path_on_floor(t.floor, t.start, t.goal)
                    if not path:
                        t.status = "ERROR"
                        t.msg = "路径不可达"
                        agv.current_task_id = None
                        return

                    # path 统一成 [(r,c), ...]
                    # 如果你返回的是 [floor,r,c]，这里做兼容
                    norm = []
                    for p in path:
                        if isinstance(p, (list, tuple)) and len(p) == 3:
                            _, r, c = p
                        else:
                            r, c = p
                        norm.append((r,c))

                    agv.path = norm
                    agv.path_idx = 0
                    agv.r, agv.c = norm[0]
                    agv.status = "MOVING"
                    t.msg = "AGV 开始执行"
                    break

        # 2) 正在移动：走一步
        if agv.status == "MOVING" and agv.path:
            t = next((x for x in AGV_TASKS if x.task_id == agv.current_task_id), None)
            if not t:
                agv.status = "IDLE"
                agv.current_task_id = None
                agv.path = None
                return

            # 前进
            step = agv.speed_cells_per_tick
            agv.path_idx = min(len(agv.path)-1, agv.path_idx + step)
            agv.r, agv.c = agv.path[agv.path_idx]

            # 到达
            if agv.path_idx >= len(agv.path)-1:
                # 任务完成：INBOUND 就自动入库（调用你已有 do_park）
                if t.type == "INBOUND" and t.spot_id:
                    try:
                        do_park_car(t.plate, t.spot_id)  # 你已有的入库逻辑
                        t.status = "DONE"
                        t.msg = f"入库完成：{t.spot_id}"
                    except Exception as e:
                        t.status = "ERROR"
                        t.msg = f"入库写入失败：{e}"
                else:
                    t.status = "DONE"
                    t.msg = "任务完成"

                agv.status = "IDLE"
                agv.current_task_id = None
                agv.path = None


def agv_loop():
    while True:
        try:
            agv_tick_once()
        except Exception:
            pass
        time.sleep(0.05)  # 50ms

threading.Thread(target=agv_loop, daemon=True).start()


# ===== 统一路径封装（你现在是 BFS，不是 A*/Dijkstra）=====

def find_path_same_floor(floor: int, start: tuple[int,int], goal: tuple[int,int]) -> list[list[int]]:
    """
    单层最短路：返回 [[floor,r,c], ...]
    注意：goal 如果是车位格(2/3)，bfs_shortest_path 走不进去（因为 passable 只允许通道/入口/电梯/坡道/箭头）
    所以“去车位”要去车位旁边的通道格，再手动 append 车位格。
    """
    grid = floors_data[floor]
    raw = bfs_shortest_path(grid, start, goal)
    if not raw:
        return []
    return [[floor, r, c] for (r, c) in raw]

def find_path_3d(start_state: State, goal_state: State) -> list[list[int]]:
    """
    跨层最短路：返回 [[floor,r,c], ...]
    """
    prev, dist = bfs_3d_all(start_state)
    if goal_state not in dist:
        return []
    path_states = reconstruct_path_3d(prev, goal_state)
    if not path_states:
        return []
    return [[f, r, c] for (f, r, c) in path_states]

@app.get("/favicon.ico", endpoint="favicon_unique")
def favicon_unique():
    # 你的 favicon 放在 static/favicon.ico
    return send_from_directory(
        os.path.join(app.root_path, "static"),
        "favicon.ico",
        mimetype="image/vnd.microsoft.icon"
    )



def mark_spot_occupied(spot_id: str, occupied: bool) -> None:
    s = spots_by_id[spot_id]
    floor = s.floor
    r, c = s.coord
    floors_data[floor][r][c] = 3 if occupied else 2
    spot_status[(floor, spot_id)] = "OCCUPIED" if occupied else "FREE"

def db_get_spot_override(spot_id: str) -> Optional[str]:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT override_status FROM spot_overrides WHERE spot_id=?", (spot_id,))
        row = cur.fetchone()
        return row[0] if row else None

def db_set_spot_override(spot_id: str, override_status: str) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO spot_overrides(spot_id, override_status, updated_at) VALUES(?,?,?) "
            "ON CONFLICT(spot_id) DO UPDATE SET override_status=excluded.override_status, updated_at=excluded.updated_at",
            (spot_id, override_status, time.time())
        )
        conn.commit()

TASKS = []          # 所有任务
TASK_COUNTER = 0


def find_path(floor: int, start: tuple[int,int], goal: tuple[int,int]):
    """
    统一路径接口：返回 [(floor,r,c), ...]
    你把内部改成调用你现有的 A*/Dijkstra 即可
    """
    # TODO: 替换成你已有的寻路函数
    raw = astar_path(floor, start, goal)  # 例如你已有 astar_path
    if not raw:
        return []
    return [(floor, r, c) for (r, c) in raw]


def new_task(task_type, plate, spot_id=None, floor=None, mode="HUMAN"):
    global TASK_COUNTER
    TASK_COUNTER += 1
    t = Task(
        task_id=f"T{TASK_COUNTER:04d}",
        type=task_type,
        plate=plate,
        spot_id=spot_id,
        floor=floor,
        mode=mode,
        status="WAITING",
        created_at=time.time()
    )
    TASKS.append(t)
    return t

def parse_floor_from_spot(spot_id: str) -> int:
    # "F2-A-014" -> 2
    try:
        if spot_id.startswith("F"):
            return int(spot_id.split("-")[0][1:])
    except Exception:
        pass
    return 1


def do_park_car(plate: str, spot_id: str, photo_name: Optional[str]=None):
    plate = plate.strip().upper()
    spot_id = spot_id.strip().upper()

    if spot_id not in spots_by_id:
        raise ValueError("spot_id 不存在")

    # 已停直接报错或提示
    if plate in plate_to_spot:
        raise ValueError("该车已在库内")

    s = spots_by_id[spot_id]
    if spot_status.get((s.floor, spot_id)) != "FREE":
        raise ValueError("该车位不是空闲")

    # 写入内存映射
    rec = CarRecord(
        plate=plate,
        spot_id=spot_id,
        floor=s.floor,
        coord=s.coord,
        time_in=time.time(),
        photo_name=photo_name
    )
    plate_to_spot[plate] = rec
    spot_to_plate[spot_id] = plate
    mark_spot_occupied(spot_id, True)

    # 写 DB
    conn = db_conn()
    conn.execute(
        "INSERT OR REPLACE INTO cars(plate, spot_id, floor, r, c, time_in, photo_name) VALUES(?,?,?,?,?,?,?)",
        (rec.plate, rec.spot_id, rec.floor, rec.coord[0], rec.coord[1], rec.time_in, rec.photo_name)
    )
    conn.commit()
    conn.close()

    db_log_event("PARK", plate=plate, spot_id=spot_id, floor=s.floor, detail={"mode": "HUMAN"})


@app.get("/")
def index():
    return render_template("index.html", floors=list(range(1, FLOOR_COUNT + 1)))
def build_search_candidates() -> List[Dict]:
    """
    统一搜索候选池：
    - 已登记车辆：plate
    - 所有车位：spot_id（含 FREE/OCCUPIED）
    返回 list[dict]，便于前端下拉展示
    """
    items: List[Dict] = []

    # 1) 已登记车辆（plate -> spot）
    for plate, rec in plate_to_spot.items():
        items.append({
            "type": "plate",
            "key": plate,                 # 用于匹配
            "title": plate,               # 下拉显示主标题
            "subtitle": f"{rec.spot_id} | F{rec.floor}",
            "plate": plate,
            "spot_id": rec.spot_id,
            "floor": rec.floor,
            "coord": list(rec.coord),
        })

    # 2) 所有车位（spot_id）
    for spot_id, s in spots_by_id.items():
        st = spot_status.get((s.floor, spot_id), "UNKNOWN")
        bound_plate = spot_to_plate.get(spot_id)  # 如果已登记
        sub = f"{st} | F{s.floor}"
        if bound_plate:
            sub += f" | {bound_plate}"

        items.append({
            "type": "spot",
            "key": spot_id,
            "title": spot_id,
            "subtitle": sub,
            "plate": bound_plate,         # 可能为 None
            "spot_id": spot_id,
            "floor": s.floor,
            "coord": list(s.coord),
        })

    return items

@app.get("/api/state")
def api_state():
    # 返回所有楼层 grid + spot状态 + 已停车辆
    cars = [
        {
            "plate": rec.plate,
            "spot_id": rec.spot_id,
            "floor": rec.floor,
            "coord": list(rec.coord),
            "time_in": rec.time_in,
            "photo_name": rec.photo_name,
        }
        for rec in plate_to_spot.values()
    ]

    final = {}
    for (f, sid), st in spot_status.items():
        override = db_get_spot_override(sid)
        final[f"{f}:{sid}"] = override if override else st


    return jsonify({
        "rows": ROWS,
        "cols": COLS,
        "floors": {str(f): floors_data[f] for f in floors_data},
        "spot_status": {f"{f}:{sid}": st for (f, sid), st in spot_status.items()},
        "coord_to_spot": {f"{f},{r},{c}": sid for (f, r, c), sid in coord_to_spot.items()},
        "cars": cars,
        "spot_final_status": final,
    })

@app.get("/api/search")
def api_search():
    """
    GET /api/search?q=xxx
    返回 top5 匹配候选（plate / spot_id）
    匹配策略：
    - 前缀匹配加分
    - 包含匹配次之
    - 更短更精确加分
    """
    q = (request.args.get("q") or "").strip().upper()
    if not q:
        return jsonify({"ok": True, "items": []})

    candidates = build_search_candidates()

    scored = []
    for item in candidates:
        key = (item.get("key") or "").upper()

        # 过滤太弱的匹配，避免全表返回
        if q not in key:
            continue

        score = 0
        if key.startswith(q):
            score += 100
        if q in key:
            score += 50

        # 越短越像“精确命中”
        score += max(0, 30 - (len(key) - len(q)))

        # plate 优先一点（管理员更常搜车牌）
        if item["type"] == "plate":
            score += 5

        scored.append((score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_items = [it for _, it in scored[:5]]

    return jsonify({"ok": True, "items": top_items})


@app.post("/api/spot_at")
def api_spot_at():
    data = request.get_json(silent=True)
    if not data:
        return jsonify(ok=False, msg="no json body"), 400

    try:
        floor = int(data.get("floor"))
        r = int(data.get("r"))
        c = int(data.get("c"))
    except Exception:
        return jsonify(ok=False, msg="invalid floor/r/c"), 400

    # 基本合法性检查
    if floor not in floors_data:
        return jsonify(ok=False, msg=f"floor {floor} not exist"), 400

    grid = floors_data[floor]
    rows = len(grid)
    cols = len(grid[0])

    if r < 0 or c < 0 or r >= rows or c >= cols:
        return jsonify(ok=False, msg="coord out of range"), 400

    cell = grid[r][c]

    # 判断是不是车位
    is_spot = (cell == 2 or cell == 3)
    if not is_spot:
        return jsonify(ok=True, is_spot=False)

    spot_id = coord_to_spot.get((floor, r, c))
    status = spot_status.get((floor, spot_id), "FREE") if spot_id else "FREE"

    plate = spot_to_plate.get(spot_id) if spot_id else None

    return jsonify(
        ok=True,
        is_spot=True,
        spot_id=spot_id,
        status=status,
        coord=[r, c],
        floor=floor,
        plate=plate
    )



@app.post("/api/recommend")
def api_recommend():
    data = request.get_json(silent=True) or {}
    plate = (data.get("plate") or "").strip().upper()
    if not plate:
        return jsonify({"ok": False, "msg": "请输入车牌号"}), 400

    try:
        # 如果车已经在库内，直接返回其位置
        if plate in plate_to_spot:
            rec = plate_to_spot[plate]
            db_log_event(
                "RECOMMEND",
                plate=plate,
                spot_id=rec.spot_id,
                floor=rec.floor,
                detail={"already_parked": True}
            )
            return jsonify({
                "ok": True,
                "already_parked": True,
                "msg": f"该车已停在 {rec.spot_id}",
                "spot_id": rec.spot_id,
                "floor": rec.floor,
                "coord": list(rec.coord),
                "path": None
            })

        spot, path, msg = recommend_spot(plate)
        if spot is None or path is None:
            return jsonify({"ok": False, "msg": msg}), 200

        db_log_event(
            "RECOMMEND",
            plate=plate,
            spot_id=spot.spot_id,
            floor=spot.floor,
            detail={"msg": msg, "path_len": len(path) if path else None}
        )

        return jsonify({
            "ok": True,
            "already_parked": False,
            "msg": msg,
            "spot_id": spot.spot_id,
            "floor": spot.floor,
            "coord": list(spot.coord),
            "path": [list(p) for p in path],
        })

    except Exception as e:
        # 关键：别让 Flask 返回 HTML 错误页，统一返回 JSON
        app.logger.exception("api_recommend failed")
        return jsonify({"ok": False, "msg": f"内部错误：{e}"}), 500


@app.get("/api/events")
def api_events():
    limit = int(request.args.get("limit", "30"))
    conn = db_conn()
    rows = conn.execute("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    items = []
    for r in rows:
        dj = r["detail_json"]
        items.append({
            "id": r["id"],
            "ts": r["ts"],
            "type": r["type"],
            "plate": r["plate"],
            "spot_id": r["spot_id"],
            "floor": r["floor"],
            "detail": json.loads(dj) if dj else None
        })

    return jsonify({"ok": True, "items": items})


UPLOAD_DIR = os.path.join(app.root_path, "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/api/upload_photo")
def api_upload_photo():
    if "file" not in request.files:
        return jsonify({"ok": False, "msg": "missing file"}), 400

    f = request.files["file"]
    if not f or f.filename == "":
        return jsonify({"ok": False, "msg": "empty filename"}), 400

    filename = secure_filename(f.filename)
    ts = int(time.time() * 1000)
    save_name = f"{ts}_{filename}"
    save_path = os.path.join(UPLOAD_DIR, save_name)
    f.save(save_path)

    return jsonify({"ok": True, "filename": save_name})


@app.post("/api/reset_db")
def api_reset_db():
    """
    清空并重置数据库（用于 demo 环境）：
    - 删除 parking.db
    - 重新 db_init() 建表
    """
    try:
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
        db_init()
        return jsonify(ok=True, msg="数据库已清空并重置")
    except Exception as e:
        return jsonify(ok=False, msg=f"reset_db failed: {e}"), 500


@app.post("/api/park")
def api_park():
    data = request.json
    plate = data.get("plate")
    spot_id = data.get("spot_id")
    photo_name = data.get("photo_name")


    if not plate or not spot_id:
        return jsonify(ok=False, msg="参数不完整")

    # 创建任务
    task = new_task(
        task_type="PARK",
        plate=plate,
        spot_id=spot_id,
        floor=parse_floor_from_spot(spot_id),
        mode="HUMAN"
    )

    # 执行任务（人工=立即完成）
    task.status = "RUNNING"

    # 原有入库逻辑（你现在已有的）
    do_park_car(plate, spot_id, photo_name=photo_name)


    task.status = "DONE"
    task.finished_at = time.time()

    return jsonify(
        ok=True,
        msg=f"入库完成（任务 {task.task_id}）",
        task_id=task.task_id
    )

@app.get("/api/tasks")
def api_tasks():
    return jsonify(ok=True, tasks=[
        {
            "task_id": t.task_id,
            "type": t.type,
            "plate": t.plate,
            "spot_id": t.spot_id,
            "status": t.status,
            "mode": t.mode
        }
        for t in TASKS[-20:]
    ])




@app.post("/api/find")
def api_find():
    """
    反向寻车：plate 或 spot_id 任填其一
    返回车辆信息 + 在对应楼层给出电梯到车位的路径
    """
    data = request.get_json(force=True)
    plate = (data.get("plate") or "").strip().upper()
    spot_id = (data.get("spot_id") or "").strip().upper()

    rec: Optional[CarRecord] = None

    if plate:
        rec = plate_to_spot.get(plate)
        if rec is None:
            return jsonify({"ok": False, "msg": "未找到该车牌记录"}), 200

    elif spot_id:
        p = spot_to_plate.get(spot_id)
        if not p:
            return jsonify({"ok": False, "msg": "未找到该车位记录"}), 200
        rec = plate_to_spot[p]

    else:
        return jsonify({"ok": False, "msg": "请输入车牌号或车位号"}), 400

    # ✅ 放到这里：此时 rec 一定不是 None
    find_latency = time.time() - rec.time_in



    # 从 1 楼电梯厅出发（跨层），找车位
    start_floor = 1
    start_floor = 1
    elevs = find_all_cells(floors_data[start_floor], 9)
    if not elevs:
        # 兜底：从多个入口出发
        elevs = find_all_cells(floors_data[start_floor], 8)
    if not elevs:
        return jsonify({"ok": False, "msg": "未找到电梯厅/入口作为起点"}), 200

    starts: List[State] = [(start_floor, r, c) for (r, c) in elevs]
    prev, dist = bfs_3d_all_multi(starts)


    sf, (sr, sc) = rec.floor, rec.coord

    # 找到车位周围可达通道格
    best_nb = None
    best_d = None
    for nr, nc in neighbors(sr, sc):
        nb = (sf, nr, nc)
        if nb in dist:
            d = dist[nb] + 1
            if best_d is None or d < best_d:
                best_d = d
                best_nb = nb

    path_states = None
    if best_nb is not None:
        path_states = reconstruct_path_3d(prev, best_nb)
        if path_states:
            path_states.append((sf, sr, sc))  # 最后一步进车位

    path = [[f, r, c] for (f, r, c) in path_states] if path_states else None

    db_log_event("FIND", plate=rec.plate, spot_id=rec.spot_id, floor=rec.floor,
                detail={"since_park_sec": find_latency,
                        "path_len": len(path) if path else None})


    return jsonify({
        "ok": True,
        "msg": f"找到车辆：{rec.plate} 停在 {rec.spot_id}",
        "record": {
            "plate": rec.plate,
            "spot_id": rec.spot_id,
            "floor": rec.floor,
            "coord": list(rec.coord),
            "time_in": rec.time_in,
            "photo_name": rec.photo_name,
        },
        "path": [list(p) for p in path] if path else None
    })


@app.get("/api/agv/dropoffs")
def api_agv_dropoffs():
    return jsonify({"ok": True, "items": list_dropoffs()})


def agv_start_next_task():
    """
    如果 AGV 空闲且队列有任务，就取一个任务启动。
    """
    if agv_state["busy"]:
        return
    if not agv_queue:
        return
    task = agv_queue.popleft()
    agv_state["task"] = task
    agv_state["busy"] = True
    agv_state["path"] = task["path"]
    agv_state["path_i"] = 0

@app.post("/api/agv/park_request")
def api_agv_park_request():
    """
    入库：plate + dropoff_id -> 分配车位 -> 生成任务(交接区 -> 车位)
    """
    data = request.get_json(force=True)
    plate = (data.get("plate") or "").strip().upper()
    dropoff_id = (data.get("dropoff_id") or "").strip().upper()
    if not plate or not dropoff_id:
        return jsonify({"ok": False, "msg": "plate/dropoff_id 不能为空"}), 400

    # 已经在库里就拒绝
    if plate in plate_to_spot:
        rec = plate_to_spot[plate]
        return jsonify({"ok": False, "msg": f"该车已在库：{rec.spot_id}"}), 200

    dropoffs = list_dropoffs()
    d = next((x for x in dropoffs if x["id"].upper() == dropoff_id), None)
    if not d:
        return jsonify({"ok": False, "msg": "dropoff_id 不存在"}), 200

    # 复用你现成 recommend_spot：它返回 spot + 跨层 path（从 1 楼电梯出发）
    # 但 AGV 入库应该从 dropoff 出发，所以这里我们直接用 bfs_3d_all 从 dropoff 作为起点
    start_state: State = (int(d["floor"]), int(d["coord"][0]), int(d["coord"][1]))
    prev, dist = bfs_3d_all(start_state)

    # 在所有 FREE spot 里找最优（逻辑复制 recommend_spot 的后半段）
    heap = []
    for (f, sid), st in spot_status.items():
        if st != "FREE":
            continue
        s = spots_by_id[sid]
        sf, (sr, sc) = s.floor, s.coord

        best_nb = None
        best_d = None
        for nr, nc in neighbors(sr, sc):
            nb = (sf, nr, nc)
            if nb in dist:
                d2 = dist[nb] + 1
                if best_d is None or d2 < best_d:
                    best_d = d2
                    best_nb = nb

        if best_d is not None and best_nb is not None:
            heapq.heappush(heap, (best_d, sid, best_nb))

    if not heap:
        return jsonify({"ok": False, "msg": "当前没有可达的空闲车位"}), 200

    best_d, sid, best_nb = heapq.heappop(heap)
    spot = spots_by_id[sid]

    path_states = reconstruct_path_3d(prev, best_nb)
    if not path_states:
        return jsonify({"ok": False, "msg": "路径回溯失败"}), 200
    path_states.append((spot.floor, spot.coord[0], spot.coord[1]))

    path = [[f, r, c] for (f, r, c) in path_states]

    task = {
        "type": "PARK",
        "plate": plate,
        "dropoff_id": dropoff_id,
        "spot_id": sid,
        "path": path,
    }
    agv_queue.append(task)
    agv_start_next_task()

    return jsonify({"ok": True, "msg": f"已创建入库任务：{plate} -> {sid}", "task": task})

@app.post("/api/agv/retrieve_request")
def api_agv_retrieve_request():
    """
    出库：plate + dropoff_id -> 生成任务(车位 -> 交接区)
    """
    data = request.get_json(force=True)
    plate = (data.get("plate") or "").strip().upper()
    dropoff_id = (data.get("dropoff_id") or "").strip().upper()
    if not plate or not dropoff_id:
        return jsonify({"ok": False, "msg": "plate/dropoff_id 不能为空"}), 400

    rec = plate_to_spot.get(plate)
    if not rec:
        return jsonify({"ok": False, "msg": "该车不在库内（无记录）"}), 200

    dropoffs = list_dropoffs()
    d = next((x for x in dropoffs if x["id"].upper() == dropoff_id), None)
    if not d:
        return jsonify({"ok": False, "msg": "dropoff_id 不存在"}), 200

    # 从车位所在格开始，但车位格不可走（3），所以要从车位邻接通道格出发
    sf, (sr, sc) = rec.floor, rec.coord
    start_candidates = []
    for nr, nc in neighbors(sr, sc):
        if passable(floors_data[sf][nr][nc]):
            start_candidates.append((sf, nr, nc))
    if not start_candidates:
        return jsonify({"ok": False, "msg": "车位周围没有可通行通道，无法出库"}), 200

    goal_state: State = (int(d["floor"]), int(d["coord"][0]), int(d["coord"][1]))

    # 选一个最短的邻接起点
    best_path = None
    best_len = None
    for st in start_candidates:
        p = find_path_3d(st, goal_state)
        if not p:
            continue
        if best_len is None or len(p) < best_len:
            best_len = len(p)
            best_path = p

    if not best_path:
        return jsonify({"ok": False, "msg": "无法规划出库路径"}), 200

    # 为了视觉更像“从车位出来”，在路径最前面插入车位格（仅用于画，不代表可通行）
    best_path = [[sf, sr, sc]] + best_path

    task = {
        "type": "RETRIEVE",
        "plate": plate,
        "dropoff_id": dropoff_id,
        "spot_id": rec.spot_id,
        "path": best_path,
    }
    agv_queue.append(task)
    agv_start_next_task()

    return jsonify({"ok": True, "msg": f"已创建出库任务：{plate} -> {dropoff_id}", "task": task})

@app.post("/api/agv/tick")
def api_agv_tick():
    """
    前端定时调用：让 AGV 走一步，并在任务结束时写入“入库/出库结果”
    """
    # 如果空闲且队列还有任务，启动
    agv_start_next_task()

    if not agv_state["busy"]:
        return jsonify({"ok": True, "busy": False, "msg": "AGV 空闲"})

    path = agv_state["path"]
    i = agv_state["path_i"]

    # 走 N 步
    for _ in range(AGV_STEP_PER_TICK):
        if i >= len(path):
            break
        agv_state["pos"] = tuple(path[i])
        i += 1

    agv_state["path_i"] = i

    # 到终点：执行“落库/出库”的状态变更
    if agv_state["path_i"] >= len(path):
        task = agv_state["task"]
        agv_state["busy"] = False
        agv_state["task"] = None
        agv_state["path"] = []
        agv_state["path_i"] = 0

        if task["type"] == "PARK":
            # 自动完成入库登记（相当于调用 /api/park）
            spot_id = task["spot_id"]
            if spot_id in spots_by_id and (spot_id not in spot_to_plate):
                s = spots_by_id[spot_id]
                rec = CarRecord(
                    plate=task["plate"],
                    spot_id=spot_id,
                    floor=s.floor,
                    coord=s.coord,
                    time_in=time.time(),
                    photo_name=None
                )
                plate_to_spot[task["plate"]] = rec
                spot_to_plate[spot_id] = task["plate"]
                mark_spot_occupied(spot_id, True)

        elif task["type"] == "RETRIEVE":
            # 自动完成出库（释放车位）
            plate = task["plate"]
            rec = plate_to_spot.get(plate)
            if rec:
                spot_id = rec.spot_id
                plate_to_spot.pop(plate, None)
                spot_to_plate.pop(spot_id, None)
                mark_spot_occupied(spot_id, False)

        # tick 完成后可能还有队列任务
        agv_start_next_task()

        return jsonify({"ok": True, "busy": agv_state["busy"], "msg": "任务完成并已更新车位/车辆记录"})

    return jsonify({"ok": True, "busy": True, "pos": list(agv_state["pos"]), "i": agv_state["path_i"]})




@app.post("/api/leave")
def api_leave():
    """
    出库：plate
    """
    data = request.get_json(force=True)
    plate = (data.get("plate") or "").strip().upper()
    if not plate:
        return jsonify({"ok": False, "msg": "请输入车牌号"}), 400
    rec = plate_to_spot.get(plate)
    if not rec:
        return jsonify({"ok": False, "msg": "未找到该车牌记录"}), 200

    # 解除绑定
    spot_id = rec.spot_id
    plate_to_spot.pop(plate, None)
    spot_to_plate.pop(spot_id, None)
    mark_spot_occupied(spot_id, False)
    conn = db_conn()
    conn.execute("DELETE FROM cars WHERE plate = ?", (plate,))
    conn.commit()
    conn.close()

    db_log_event("LEAVE", plate=plate, spot_id=spot_id, floor=rec.floor,
                detail={"msg": f"{plate} freed {spot_id}"})

    db_log_event("LEAVE", plate=plate, spot_id=spot_id, floor=rec.floor,
                detail={"park_duration_sec": time.time() - rec.time_in})


    return jsonify({"ok": True, "msg": f"{plate} 已出库，释放 {spot_id}"})

# 管理员纠错
@app.post("/api/admin/fix_spot")
def api_admin_fix_spot():
    data = request.get_json(force=True)
    spot_id = (data.get("spot_id") or "").strip().upper()
    status = (data.get("status") or "").strip().upper()  # FREE/OCCUPIED/UNKNOWN_OCCUPIED
    reason = (data.get("reason") or "").strip()

    if spot_id not in spots_by_id:
        return jsonify({"ok": False, "msg": "spot_id 不存在"}), 400
    if status not in ("FREE", "OCCUPIED", "UNKNOWN_OCCUPIED"):
        return jsonify({"ok": False, "msg": "status 只能是 FREE/OCCUPIED/UNKNOWN_OCCUPIED"}), 400

    db_set_spot_override(spot_id, status)

    s = spots_by_id[spot_id]
    db_log_event("FIX_SPOT", spot_id=spot_id, floor=s.floor,
                 detail={"status": status, "reason": reason})

    return jsonify({"ok": True, "msg": f"已纠错：{spot_id} -> {status}"})

# 统计报表接口
@app.get("/api/report")
def api_report():
    rng = (request.args.get("range") or "today").lower()
    now = time.time()
    if rng == "week":
        start = now - 7*24*3600
    else:
        start = now - 24*3600

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT ts, type, plate, spot_id, floor, detail_json FROM events WHERE ts>=?", (start,))
        rows = cur.fetchall()

    events = []
    for ts, typ, plate, sid, floor, dj in rows:
        detail = json.loads(dj) if dj else None
        events.append({"ts": ts, "type": typ, "plate": plate, "spot_id": sid, "floor": floor, "detail": detail})

    # 统计：高峰时段（按小时计数）
    hour_cnt = {}
    for e in events:
        hr = time.localtime(e["ts"]).tm_hour
        hour_cnt[hr] = hour_cnt.get(hr, 0) + 1
    peak_hour = max(hour_cnt.items(), key=lambda x: x[1])[0] if hour_cnt else None

    # 平均找车时间（用 FIND.detail.since_park_sec）
    find_secs = []
    for e in events:
        if e["type"] == "FIND" and e["detail"] and "since_park_sec" in e["detail"]:
            find_secs.append(float(e["detail"]["since_park_sec"]))
    avg_find = sum(find_secs)/len(find_secs) if find_secs else None

    # 周转率（简化：LEAVE 数量 / PARK 数量）
    park_n = sum(1 for e in events if e["type"] == "PARK")
    leave_n = sum(1 for e in events if e["type"] == "LEAVE")
    turnover = (leave_n/park_n) if park_n else None

    return jsonify({
        "ok": True,
        "range": rng,
        "kpi": {
            "events": len(events),
            "park_count": park_n,
            "leave_count": leave_n,
            "turnover": turnover,
            "avg_find_sec": avg_find,
            "peak_hour": peak_hour,
        },
        "hour_hist": hour_cnt,   # {0:12, 1:5, ...}
        "recent_events": events[-50:],  # 最后50条（可前端做表格）
    })



@app.post("/api/agv/create_inbound")
def api_agv_create_inbound():
    data = request.json or {}
    plate = (data.get("plate") or "").strip().upper()
    drop_id = (data.get("drop_id") or "").strip().upper()

    if not plate:
        return jsonify(ok=False, msg="缺少车牌")
    if not drop_id:
        return jsonify(ok=False, msg="缺少交接区 drop_id")

    # 1) 用你已有的推荐逻辑（直接调用你当前的 recommend 函数/代码块）
    #    这里我假设你有一个函数可以返回推荐 spot 信息
    rec = recommend_for_plate(plate)  # 你需要把 /api/recommend 里面算推荐的部分抽成函数
    # rec: {"ok":True,"spot_id":...,"floor":...,"coord":[r,c],"path":[...]}
    if not rec.get("ok"):
        return jsonify(ok=False, msg=rec.get("msg","推荐失败"))

    spot_id = rec["spot_id"]
    floor = rec["floor"]
    goal = tuple(rec["coord"])

    # 2) 找 dropoff 坐标
    drop_list = DROPOFFS_BY_FLOOR.get(floor, [])
    drop = None
    for z in drop_list:
        if z["drop_id"].upper() == drop_id:
            drop = z
            break
    if not drop:
        return jsonify(ok=False, msg=f"找不到交接区：{drop_id}（注意楼层要一致）")

    start = tuple(drop["coord"])

    # 3) 生成路径：复用你现有寻路函数（A* / Dijkstra）
    path = find_path_on_floor(floor, start, goal)  # 你已有的最短路函数抽出来即可
    if not path:
        return jsonify(ok=False, msg="AGV 无法规划路径（start->goal 不可达）")

    # 4) 入队
    task = AgvTask(
        task_id=_new_agv_task_id(),
        plate=plate,
        type="INBOUND",
        floor=floor,
        start=start,
        goal=goal,
        spot_id=spot_id,
        status="WAITING",
        msg="已创建入库任务"
    )

    with AGV_LOCK:
        AGV_TASKS.append(task)

    return jsonify(ok=True, msg=f"已创建AGV入库任务 {task.task_id}", task_id=task.task_id, spot_id=spot_id, floor=floor, start=list(start), goal=list(goal), path=path)



@app.get("/api/agv/state")
def api_agv_state():
    f, r, c = agv_state["pos"]
    return jsonify({
        "ok": True,
        "busy": agv_state["busy"],
        "pos": [f, r, c],
        "task": agv_state["task"],
        "path": agv_state["path"],
        "path_i": agv_state["path_i"],
        "queue_len": len(agv_queue),
    })


@app.get("/api/dropoffs")
def api_dropoffs():
    floor = int(request.args.get("floor", "1"))

    # 你自己项目里：交接区一般就是入口 cell===8 的点
    # 这里返回：[{id, floor, coord:[r,c], title}]
    items = []

    # TODO: 你用你自己的 floors_data / grid 变量
    grid = floors_data[floor]  # 示例：按你的变量改

    idx = 1
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == 8:
                items.append({
                    "id": f"IN{idx}",
                    "floor": floor,
                    "coord": [r, c],
                    "title": f"IN{idx}（F{floor}）"
                })
                idx += 1

    return jsonify({"ok": True, "items": items})


def _find_dropoff(floor: int, drop_id: str):
    arr = AGV_DROPOFFS.get(floor, [])
    for d in arr:
        if d["drop_id"] == drop_id:
            return d
    return None


@app.post("/api/agv/outbound")
def api_agv_outbound():
    """
    出库：车位 -> 交接区
    body: { plate: "ABC123" , drop_id: "D1" }
       或 { spot_id: "F1-A-001", drop_id:"D1" }
    """
    data = request.get_json(force=True) or {}
    plate = (data.get("plate") or "").strip().upper()
    spot_id = (data.get("spot_id") or "").strip().upper()
    drop_id = (data.get("drop_id") or "D1").strip().upper()

    # 1) 找到车辆所在车位
    # 你项目里一般有 plate_to_spot / cars_db / spot_status 等结构
    # 这里优先 plate，其次 spot_id
    if plate:
        if "plate_to_spot" not in globals() or plate not in plate_to_spot:
            return {"ok": False, "msg": "未找到该车牌的停车记录"}, 400
        spot_id = plate_to_spot[plate]

    if not spot_id:
        return {"ok": False, "msg": "缺少 plate 或 spot_id"}, 400

    # spot_id -> floor + coord
    # 你的系统里一般有 spot_to_coord / spot_meta 之类
    if "spot_to_coord" not in globals() or spot_id not in spot_to_coord:
        return {"ok": False, "msg": f"未知车位：{spot_id}"}, 400

    floor, r, c = spot_to_coord[spot_id]  # 约定 (floor, r, c)

    # 2) 找交接区（同层）
    drop = _find_dropoff(floor, drop_id)
    if not drop:
        return {"ok": False, "msg": f"该楼层没有交接区 {drop_id}"}, 400

    gr, gc = drop["coord"]

    # 3) 算路径（复用你已有的 A*/Dijkstra 的函数）
    # 你项目里应该有类似 find_path / astar / dijkstra 之类
    # 我这里假设你有：find_path(floor:int, start:(r,c), goal:(r,c)) -> list[[floor,r,c],...]
    if "find_path" not in globals():
        return {"ok": False, "msg": "后端缺少 find_path() 路径规划函数，请把你现有的 A*/Dijkstra 封装成 find_path(floor,start,goal)"}, 500

    path = find_path(floor, (r, c), (gr, gc))  # 期待返回 [(floor,r,c),...]
    if not path:
        return {"ok": False, "msg": "路径规划失败：该车位无法到达交接区"}, 400

    # 4) 创建任务入队
    task_id = f"T{int(time.time()*1000)}"
    task = {
        "task_id": task_id,
        "type": "OUTBOUND",
        "status": "QUEUED",
        "plate": plate,
        "spot_id": spot_id,
        "floor": floor,
        "from": {"floor": floor, "coord": [r, c]},
        "to": {"floor": floor, "coord": [gr, gc], "drop_id": drop_id},
        "path": path,
        "ts": time.time(),
    }
    AGV_TASKS.insert(0, task)

    # 可选：写事件日志（你如果已有 db_log_event，就用）
    if "db_log_event" in globals():
        db_log_event("AGV_OUTBOUND_CREATE", plate or "", spot_id, floor)

    return {"ok": True, "msg": f"已创建AGV出库任务 {task_id}", "task": task, "path": path}


@app.post("/api/agv/complete")
def api_agv_complete():
    """
    前端动画跑完后调用：释放车位、车辆离场、写事件
    body: { task_id: "T..." }
    """
    data = request.get_json(force=True) or {}
    task_id = (data.get("task_id") or "").strip()
    if not task_id:
        return {"ok": False, "msg": "缺少 task_id"}, 400

    # 找任务
    task = None
    for t in AGV_TASKS:
        if t.get("task_id") == task_id:
            task = t
            break
    if not task:
        return {"ok": False, "msg": "任务不存在"}, 404

    if task.get("status") == "DONE":
        return {"ok": True, "msg": "任务已完成"}

    task["status"] = "DONE"

    # 模拟车辆离场（复用你 leave 逻辑）
    plate = (task.get("plate") or "").strip().upper()
    spot_id = (task.get("spot_id") or "").strip().upper()
    floor = int(task.get("floor") or 1)

    # 如果你的系统用 plate_to_spot / spot_status / car_records / sqlite 等，按你的结构改
    if plate and "plate_to_spot" in globals() and plate in plate_to_spot:
        plate_to_spot.pop(plate, None)

    # 释放车位状态（如果你有 spot_status）
    if "spot_status" in globals():
        # 你的 spot_status 可能 key 是 "floor:spot_id" 或类似
        # 按你的实际 key 来改
        key1 = f"{floor}:{spot_id}"
        if key1 in spot_status:
            spot_status[key1] = "FREE"
        elif spot_id in spot_status:
            spot_status[spot_id] = "FREE"

    if "db_log_event" in globals():
        db_log_event("AGV_OUTBOUND_DONE", plate or "", spot_id, floor)

    return {"ok": True, "msg": f"任务完成：{task_id}（车辆已送达交接区）"}


@app.get("/api/agv/tasks")
def api_agv_tasks():
    return {"ok": True, "tasks": AGV_TASKS[:30]}






if __name__ == "__main__":
    # 开发模式：本地运行
    app.run(host="127.0.0.1", port=5000, debug=True)
