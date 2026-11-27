from bisect import insort
from dataclasses import dataclass

@dataclass
class Rectangle:
    bottomX: int; bottomY: int; topX: int; topY: int

def count_overlapping_pairs_sweep_line(rects):
    # events: (x, type, rect) with type START before END on equal x
    events = []

    for r in rects:
        events.append((r.bottomX, 1, r))   # START
        events.append((r.topX, -1, r))     # END
    events.sort(key=lambda e: (e[0], -e[1]))

    def y_overlap(r1, r2):
        return not (r1.topY <= r2.bottomY or r1.bottomY >= r2.topY)

    active = []   # sorted by bottomY (kept with insort)
    count = 0

    for x, typ, r in events:
        if typ == 1:
            # candidates: active rects with bottomY < r.topY
            for a in active:
                if a.bottomY >= r.topY:
                    break
                if a.topY > r.bottomY and y_overlap(r, a):
                    count += 1
            insort(active, r, key=lambda a: a.bottomY)
        else:
            active.remove(r)

    return count
