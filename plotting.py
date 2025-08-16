"""Export และ plot (ทางเลือก)"""
import csv
from .mapgrid import visited, known_free, obstacle_map, walls

def export_csv(prefix=""):
    with open(f"{prefix}visited.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["x","y"])
        for x,y in sorted(visited): w.writerow([x,y])
    with open(f"{prefix}free.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["x","y"])
        for x,y in sorted(known_free): w.writerow([x,y])
    with open(f"{prefix}obstacles.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["x","y"])
        for x,y in sorted(obstacle_map): w.writerow([x,y])
    with open(f"{prefix}walls.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["x1","y1","x2","y2"])
        for edge in sorted(walls, key=lambda e: tuple(sorted(list(e)))):
            (x1,y1),(x2,y2) = sorted(list(edge))
            w.writerow([x1,y1,x2,y2])
