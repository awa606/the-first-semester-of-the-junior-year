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
from typing import Dict, List, Tuple, Optional
from flask import Flask, jsonify, render_template, request
from collections import deque
import heapq
import time

app = Flask(__name__)

# ============ 地图编码 ============
# 0: 可走通道
# 1: 障碍/墙
# 2: 车位(空)
# 3: 车位(占用)
# 8: 入口
# 9: 电梯/楼梯厅（寻车时作为起点更合理）

Cell = int
Coord = Tuple[int, int]  # (r, c)
# === 反查表：坐标 -> spot_id ===
coord_to_spot: Dict[Tuple[int, int, int], str] = {}  # (floor, r, c) -> spot_id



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

# ============ 构造一个虚拟多层车库 ============
# 为了演示清晰：每层 12x18 的网格；一些障碍/墙；若干车位分布在左右两侧
ROWS, COLS = 12, 18

# def make_floor_layout(seed: int) -> List[List[Cell]]:
#     # 基础：全通道
#     g = [[0 for _ in range(COLS)] for _ in range(ROWS)]

#     # 边界墙
#     for r in range(ROWS):
#         g[r][0] = 1
#         g[r][COLS - 1] = 1
#     for c in range(COLS):
#         g[0][c] = 1
#         g[ROWS - 1][c] = 1

#     # 中央柱子/墙（制造路径）
#     for r in range(2, ROWS - 2):
#         g[r][COLS // 2] = 1
#     # 开个门洞
#     g[ROWS // 2][COLS // 2] = 0

#     # 入口在左下
#     g[ROWS - 2][1] = 8

#     # 电梯厅在右下（寻车从这里开始好理解）
#     g[ROWS - 2][COLS - 2] = 9

#     # 车位：左右两侧布置
#     # 左侧车位列：2~4；右侧车位列：COLS-5~COLS-3
#     left_cols = [2, 3, 4]
#     right_cols = [COLS - 5, COLS - 4, COLS - 3]
#     spot_rows = [2, 3, 4, 5, 6, 7, 8, 9]

#     # 空位用 2
#     for r in spot_rows:
#         for c in left_cols + right_cols:
#             # 避免把墙覆盖掉
#             if g[r][c] == 0:
#                 g[r][c] = 2

#     # 用 seed 模拟一些占用车位（3）
#     # 不用随机库也能稳定：按 seed 和坐标决定占用
#     for r in spot_rows:
#         for c in left_cols + right_cols:
#             if g[r][c] == 2:
#                 key = (seed * 131 + r * 17 + c * 23) % 10
#                 if key in (0, 1):  # ~20% 占用
#                     g[r][c] = 3

#     return g

# app.py 里替换 make_floor_layout(seed)

# def make_floor_layout(seed: int) -> List[List[Cell]]:
#     g = [[1 for _ in range(COLS)] for _ in range(ROWS)]  # 先全墙


#     # 1) 外圈主车道（环形通道）
#     for r in range(1, ROWS - 1):
#         for c in range(1, COLS - 1):
#             g[r][c] = 0

#     # 2) 中间主通道（横向/纵向）
#     mid_r = ROWS // 2
#     mid_c = COLS // 2
#     for c in range(1, COLS - 1):
#         g[mid_r][c] = 0
#     for r in range(1, ROWS - 1):
#         g[r][mid_c] = 0

#     # 3) 柱子（规则柱网，不封死通路）
#     for r in range(2, ROWS - 2, 3):
#         for c in range(2, COLS - 2, 4):
#             # 只放在非主通道上，避免把主路堵死
#             if r != mid_r and c != mid_c:
#                 g[r][c] = 1

#     # 4) 车位排布：沿车道两侧布置“车位带”
#     # 左侧车位带
#     for r in range(2, ROWS - 2):
#         for c in (2, 3):
#             if g[r][c] == 0 and g[r][c+1] == 0:  # 确保旁边是通道
#                 g[r][c] = 2

#     # 右侧车位带
#     for r in range(2, ROWS - 2):
#         for c in (COLS - 3, COLS - 4):
#             if g[r][c] == 0 and g[r][c-1] == 0:
#                 g[r][c] = 2

#     # 上侧车位带
#     for c in range(2, COLS - 2):
#         for r in (2, 3):
#             if g[r][c] == 0 and g[r+1][c] == 0:
#                 g[r][c] = 2

#     # 下侧车位带
#     for c in range(2, COLS - 2):
#         for r in (ROWS - 3, ROWS - 4):
#             if g[r][c] == 0 and g[r-1][c] == 0:
#                 g[r][c] = 2

#     # 5) 入口/出口/电梯厅
#     g[ROWS - 2][1] = 8            # 入口
#     g[ROWS - 2][COLS - 2] = 9     # 电梯厅
#     g[1][COLS - 2] = 8            # 也可以当出口（同样用 8 标识，演示足够）
#     # 坡道点（每层同一坐标，便于跨层连接）
#     g[1][2] = 6


#     # 6) 用 seed 模拟部分占用（约 25%）
#     for r in range(ROWS):
#         for c in range(COLS):
#             if g[r][c] == 2:
#                 key = (seed * 131 + r * 17 + c * 23) % 12
#                 if key in (0, 1, 2):
#                     g[r][c] = 3

#     return g

def find_cell(grid: List[List[Cell]], value: Cell) -> Optional[Coord]:
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] == value:
                return (r, c)
    return None

def in_bounds(r: int, c: int) -> bool:
    return 0 <= r < ROWS and 0 <= c < COLS


# 2D 图
def neighbors(r: int, c: int) -> List[Coord]:
    dirs = [(1,0), (-1,0), (0,1), (0,-1)]
    out = []
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc):
            out.append((nr, nc))
    return out

def passable(cell: Cell) -> bool:
    # 可走：通道0、入口8、电梯9；车位2/3本身不可当作“走道”，
    # 但我们允许“终点”落在车位上（BFS时特殊处理）
    # return cell in (0, 8, 9)
    return cell in (0, 6, 8, 9)

def make_floor_layout(seed: int) -> List[List[Cell]]:
    # 先全部设为墙
    g = [[1 for _ in range(COLS)] for _ in range(ROWS)]

    # ========== 1) 主车道骨架（更真实：横向主道 + 纵向分隔道） ==========
    # 外框可走区域
    for r in range(1, ROWS - 1):
        for c in range(1, COLS - 1):
            g[r][c] = 0

    # 两条纵向主车道（把 A/B/C 分开）
    c1 = COLS // 3
    c2 = 2 * COLS // 3
    for r in range(1, ROWS - 1):
        g[r][c1] = 0
        g[r][c2] = 0

    # 一条横向主车道（贯穿）
    mid_r = ROWS // 2
    for c in range(1, COLS - 1):
        g[mid_r][c] = 0

    # ========== 2) 柱子（规则柱网，但不堵主路） ==========
    for r in range(2, ROWS - 2, 3):
        for c in range(2, COLS - 2, 4):
            if r != mid_r and c not in (c1, c2):
                g[r][c] = 1

    # ========== 3) 车位带：每个分区内沿车道两侧成排布置 ==========
    # 车位用 2 / 3，占用稍后模拟
    # 让车位“贴着通道”，更像真实：车位旁边必须是可走通道
    def try_place_spot(r: int, c: int):
        if g[r][c] != 0:
            return
        # 邻接四方向有通道，才算合理车位（避免车位在死角）
        for nr, nc in neighbors(r, c):
            if passable(g[nr][nc]):
                g[r][c] = 2
                return

    # A区（左 1/3）：在 A 区内部两列做车位带
    for r in range(2, ROWS - 2):
        for c in range(2, c1 - 1):
            # 只在偶数列放车位，形成“车位-车位-车道”的节奏
            if c % 2 == 0 and r != mid_r:
                try_place_spot(r, c)

    # B区（中 1/3）
    for r in range(2, ROWS - 2):
        for c in range(c1 + 1, c2 - 1):
            if c % 2 == 0 and r != mid_r:
                try_place_spot(r, c)

    # C区（右 1/3）
    for r in range(2, ROWS - 2):
        for c in range(c2 + 1, COLS - 2):
            if c % 2 == 0 and r != mid_r:
                try_place_spot(r, c)

    # ========== 4) 入口/电梯/坡道 ==========
    g[ROWS - 2][1] = 8                 # 入口
    g[ROWS - 2][COLS - 2] = 9          # 电梯厅
    g[1][2] = 6                        # 坡道（跨层连接点）

    # ========== 5) 占用模拟：约 25% ==========
    for r in range(ROWS):
        for c in range(COLS):
            if g[r][c] == 2:
                key = (seed * 131 + r * 17 + c * 23) % 12
                if key in (0, 1, 2):
                    g[r][c] = 3

    return g

# floors_data[floor] = grid
FLOOR_COUNT = 3
floors_data: Dict[int, List[List[Cell]]] = {f: make_floor_layout(seed=100 + f) for f in range(1, FLOOR_COUNT + 1)}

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

# def build_spots_from_grids() -> None:
#     spots_by_id.clear()
#     spot_status.clear()
#     coord_to_spot.clear()

#     for floor, grid in floors_data.items():
#         idx = 1
#         for r in range(ROWS):
#             for c in range(COLS):
#                 if grid[r][c] in (2, 3):  # spot cell
#                     spot_id = f"F{floor}-S{idx:03d}"
#                     s = Spot(spot_id=spot_id, floor=floor, coord=(r, c))
#                     spots_by_id[spot_id] = s

#                     status = "OCCUPIED" if grid[r][c] == 3 else "FREE"
#                     spot_status[(floor, spot_id)] = status

#                     coord_to_spot[(floor, r, c)] = spot_id

#                     idx += 1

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

build_spots_from_grids()

# 双向哈希表：反向寻车的核心
plate_to_spot: Dict[str, CarRecord] = {}
spot_to_plate: Dict[str, str] = {}  # spot_id -> plate



# def neighbors(r: int, c: int) -> List[Coord]:
#     """
#     返回指定坐标的四邻坐标（上下左右）
#     """
#     dirs = [(1,0), (-1,0), (0,1), (0,-1)]
#     out = []
#     for dr, dc in dirs:
#         nr, nc = r + dr, c + dc
#         if in_bounds(nr, nc):
#             out.append((nr, nc))
#     return out


State = Tuple[int, int, int]  # (floor, r, c)

def neighbors_3d(floor: int, r: int, c: int) -> List[State]:
    """
    3D 邻居：
    1) 同层上下左右移动
    2) 如果当前位置是坡道(6)，允许 floor±1 跨层到“同一坐标的坡道格”
    """
    out: List[State] = []
    grid = floors_data[floor]

    # 同层四邻
    for nr, nc in neighbors(r, c):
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

# def recommend_spot(plate: str) -> Tuple[Optional[Spot], Optional[List[Coord]], str]:
#     """
#     推荐策略：在每层的空位中，计算入口到车位的 BFS 路径长度，选最短的那个。
#     真实系统可以加“拥堵惩罚/换层惩罚/分区惩罚”，这里先做最稳的最短路。
#     """
#     heap: List[Tuple[int, str, List[Coord]]] = []  # (dist, spot_id, path)

#     for floor in range(1, FLOOR_COUNT + 1):
#         grid = floors_data[floor]
#         entry = find_cell(grid, 8)
#         if entry is None:
#             continue

#         for s in list_free_spots_on_floor(floor):
#             path = bfs_shortest_path(grid, entry, s.coord)
#             if path is None:
#                 continue
#             dist = len(path) - 1
#             heapq.heappush(heap, (dist, s.spot_id, path))

#     if not heap:
#         return None, None, "当前没有可达的空闲车位"

#     dist, sid, path = heapq.heappop(heap)
#     spot = spots_by_id[sid]
#     return spot, path, f"推荐 {sid}（预计步数 {dist}）"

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
    entry = find_cell(floors_data[entry_floor], 8)
    if entry is None:
        return None, None, "未找到入口"

    start_state: State = (entry_floor, entry[0], entry[1])
    prev, dist = bfs_3d_all(start_state)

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


def mark_spot_occupied(spot_id: str, occupied: bool) -> None:
    s = spots_by_id[spot_id]
    floor = s.floor
    r, c = s.coord
    floors_data[floor][r][c] = 3 if occupied else 2
    spot_status[(floor, spot_id)] = "OCCUPIED" if occupied else "FREE"

@app.get("/")
def index():
    return render_template("index.html", floors=list(range(1, FLOOR_COUNT + 1)))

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
    return jsonify({
        "rows": ROWS,
        "cols": COLS,
        "floors": {str(f): floors_data[f] for f in floors_data},
        "spot_status": {f"{f}:{sid}": st for (f, sid), st in spot_status.items()},
        "coord_to_spot": {f"{f},{r},{c}": sid for (f, r, c), sid in coord_to_spot.items()},
        "cars": cars,
    })

@app.post("/api/spot_at")
def api_spot_at():
    """
    输入：floor, r, c
    输出：该坐标是否为车位，以及 spot_id / 当前状态
    """
    data = request.get_json(force=True)
    try:
        floor = int(data.get("floor"))
        r = int(data.get("r"))
        c = int(data.get("c"))
    except Exception:
        return jsonify({"ok": False, "msg": "floor/r/c 参数错误"}), 400

    if floor not in floors_data:
        return jsonify({"ok": False, "msg": "floor 不存在"}), 400
    if not (0 <= r < ROWS and 0 <= c < COLS):
        return jsonify({"ok": False, "msg": "坐标越界"}), 400

    spot_id = coord_to_spot.get((floor, r, c))
    if not spot_id:
        return jsonify({"ok": True, "is_spot": False})

    status = spot_status.get((floor, spot_id), "UNKNOWN")
    plate = spot_to_plate.get(spot_id)  # 如果登记过，会有车牌
    return jsonify({
        "ok": True,
        "is_spot": True,
        "spot_id": spot_id,
        "status": status,
        "plate": plate,
    })

@app.post("/api/recommend")
def api_recommend():
    data = request.get_json(force=True)
    plate = (data.get("plate") or "").strip().upper()
    if not plate:
        return jsonify({"ok": False, "msg": "请输入车牌号"}), 400

    # 如果车已经在库内，直接返回其位置
    if plate in plate_to_spot:
        rec = plate_to_spot[plate]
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

    return jsonify({
        "ok": True,
        "already_parked": False,
        "msg": msg,
        "spot_id": spot.spot_id,
        "floor": spot.floor,
        "coord": list(spot.coord),
        "path": [list(p) for p in path],
    })

@app.post("/api/park")
def api_park():
    """
    确认停车：plate + spot_id 绑定
    """
    data = request.get_json(force=True)
    plate = (data.get("plate") or "").strip().upper()
    spot_id = (data.get("spot_id") or "").strip().upper()
    photo_name = (data.get("photo_name") or "").strip() or None

    if not plate or not spot_id:
        return jsonify({"ok": False, "msg": "plate 与 spot_id 都不能为空"}), 400
    if spot_id not in spots_by_id:
        return jsonify({"ok": False, "msg": "spot_id 不存在"}), 400

    # spot 已被占用？
    s = spots_by_id[spot_id]
    if spot_status[(s.floor, spot_id)] == "OCCUPIED" and spot_id not in spot_to_plate:
        # grid占用但没登记，视为已占
        return jsonify({"ok": False, "msg": "该车位已占用"}), 200

    # 同一车牌重复停车：先提示
    if plate in plate_to_spot:
        return jsonify({"ok": False, "msg": f"该车牌已登记在 {plate_to_spot[plate].spot_id}"}), 200

    # 车位被别的车登记？
    if spot_id in spot_to_plate:
        return jsonify({"ok": False, "msg": f"该车位已登记给 {spot_to_plate[spot_id]}"}), 200

    # 绑定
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

    return jsonify({"ok": True, "msg": f"已记录：{plate} -> {spot_id}"})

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

    # grid = floors_data[rec.floor]
    # elevator = find_cell(grid, 9)  # 从电梯厅出发找车
    # if elevator is None:
    #     elevator = find_cell(grid, 8)  # 兜底：入口
    # path = bfs_shortest_path(grid, elevator, rec.coord) if elevator else None

    # 从 1 楼电梯厅出发（跨层），找车位
    start_floor = 1
    start_elev = find_cell(floors_data[start_floor], 9)
    if start_elev is None:
        start_elev = find_cell(floors_data[start_floor], 8)  # 兜底入口
    if start_elev is None:
        return jsonify({"ok": False, "msg": "未找到电梯厅/入口作为起点"}), 200

    start_state: State = (start_floor, start_elev[0], start_elev[1])
    prev, dist = bfs_3d_all(start_state)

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


# app.py 追加：全局搜索（按车牌 / 车位号 模糊查）
@app.get("/api/search")
def api_search():
    q = (request.args.get("q") or "").strip().upper()
    if not q:
        return jsonify({"ok": True, "items": []})

    items = []

    # 1) 车牌匹配
    for plate, rec in plate_to_spot.items():
        if q in plate:
            items.append({
                "type": "plate",
                "title": plate,
                "subtitle": f"{rec.spot_id} · F{rec.floor} · {rec.coord}",
                "plate": plate,
                "spot_id": rec.spot_id,
                "floor": rec.floor,
                "coord": list(rec.coord),
            })

    # 2) 车位匹配
    for sid, spot in spots_by_id.items():
        if q in sid:
            st = spot_status.get((spot.floor, sid), "UNKNOWN")
            plate = spot_to_plate.get(sid)
            items.append({
                "type": "spot",
                "title": sid,
                "subtitle": f"{st}" + (f" · {plate}" if plate else ""),
                "plate": plate,
                "spot_id": sid,
                "floor": spot.floor,
                "coord": list(spot.coord),
            })

    # 简单排序：更短/更匹配的排前
    items.sort(key=lambda x: (0 if x["title"].startswith(q) else 1, len(x["title"])))
    return jsonify({"ok": True, "items": items[:12]})


# app.py 追加：管理员纠错车位状态
@app.post("/api/admin/fix_spot")
def api_admin_fix_spot():
    data = request.get_json(force=True)
    spot_id = (data.get("spot_id") or "").strip().upper()
    status = (data.get("status") or "").strip().upper()
    reason = (data.get("reason") or "").strip()

    if not spot_id:
        return jsonify({"ok": False, "msg": "请输入 spot_id"}), 400
    if spot_id not in spots_by_id:
        return jsonify({"ok": False, "msg": "spot_id 不存在"}), 400
    if status not in ("FREE", "OCCUPIED"):
        return jsonify({"ok": False, "msg": "status 只能是 FREE 或 OCCUPIED"}), 400
    
    # app.py：增强 spot_id 解析（支持 "A-001"）
    floor = data.get("floor", 1)
    try:
        floor = int(floor)
    except Exception:
        floor = 1

    if spot_id and (not spot_id.startswith("F")):
        # 支持 "A-001"
        if len(spot_id) == 5 and spot_id[1] == "-" and spot_id[0] in ("A","B","C"):
            spot_id = f"F{floor}-" + spot_id


    # 1) 修改车位网格 + spot_status
    occupied = (status == "OCCUPIED")
    mark_spot_occupied(spot_id, occupied)

    # 2) 同步“登记表”的一致性（关键！）
    #    - 管理员把车位改 FREE：必须解除 spot_to_plate（否则前端仍显示绑定）
    #    - 管理员把车位改 OCCUPIED：可以不绑车牌（表示“外部占用/坏位”）
    if not occupied:
        plate = spot_to_plate.pop(spot_id, None)
        if plate:
            plate_to_spot.pop(plate, None)

    return jsonify({
        "ok": True,
        "msg": f"已纠错：{spot_id} -> {status}" + (f"（原因：{reason}）" if reason else "")
    })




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

    return jsonify({"ok": True, "msg": f"{plate} 已出库，释放 {spot_id}"})


if __name__ == "__main__":
    # 开发模式：本地运行
    app.run(host="127.0.0.1", port=5000, debug=True)