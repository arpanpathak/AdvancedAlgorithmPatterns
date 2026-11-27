from sortedcontainers import SortedDict  # balanced-BST-backed ordered map

class Leaderboard:
    def __init__(self):
        self.scores = {}                        # id -> score
        self.tree = SortedDict()                # score -> set of ids (descending)

    def update_score(self, sid, new_score):
        if sid in self.scores:                  # remove old bucket entry
            old = self.scores[sid]
            self.tree[old].discard(sid)
            if not self.tree[old]:
                del self.tree[old]
        self.scores[sid] = new_score
        self.tree.setdefault(new_score, set()).add(sid)

    def get_streamer_at_rank(self, k):
        seen = 0

        for score in reversed(self.tree):       # high -> low
            bucket = self.tree[score]
            if seen + len(bucket) >= k:
                return sorted(bucket)[k - seen - 1]
            seen += len(bucket)

        return None
