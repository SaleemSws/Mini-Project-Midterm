"""Frontier, A*, follow_path"""
from collections import deque
import heapq
from .utils import in_bounds, get_next_position
from .mapgrid import (frontiers, visited, obstacle_map, is_wall_between)

def manhattan(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

def find_best_frontier(current):
    if not frontiers: return None
    valid_frontiers = [f for f in frontiers if f not in visited and f not in obstacle_map]
    if not valid_frontiers: return None
    best, best_score = None, float("inf")
    for f in valid_frontiers:
        d = manhattan(current, f)
        unknown = 0  # TODO(merge-from-monolith): คำนวณจำนวน unknown ข้างเคียง
        score = d - (3 * unknown)
        if score < best_score:
            best_score, best = score, f
    return best

def find_path_to(start, goal, in_bounds_fn=in_bounds, is_blocked_fn=is_wall_between):
    if start == goal: return [goal]
    open_set = [(0, start)]
    came = {}
    g = {start: 0}
    f = {start: manhattan(start, goal)}
    while open_set:
        _, cur = heapq.heappop(open_set)
        if cur == goal:
            path = []
            while cur in came:
                path.append(cur)
                cur = came[cur]
            path.append(start)
            return list(reversed(path))
        x,y = cur
        for nb in [(x,y+1),(x+1,y),(x,y-1),(x-1,y)]:
            if not in_bounds_fn(*nb):
                continue
            if is_blocked_fn(cur, nb): 
                continue
            tg = g[cur] + 1
            if nb not in g or tg < g[nb]:
                came[nb] = cur
                g[nb] = tg
                f[nb] = tg + manhattan(nb, goal)
                heapq.heappush(open_set, (f[nb], nb))
    return None
