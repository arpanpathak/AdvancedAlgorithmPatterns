from collections import deque

class HitCounter:
    """@param timestamp: record a hit at this time"""

    def __init__(self):
        self.hits = deque()

    def hit(self, timestamp: int) -> None:
        self.hits.append(timestamp)

    def get_hits(self, timestamp: int) -> int:
        while self.hits and self.hits[0] <= timestamp - 300:
            self.hits.popleft()              # expired: older than the window

        return len(self.hits)
