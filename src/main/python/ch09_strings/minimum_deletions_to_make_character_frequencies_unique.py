class MinimumDeletionToMakeCharacterFrequenciesUnique:
    def min_deletions(self, s: str) -> int:
        freq = [0] * 26

        for ch in s:
            freq[ord(ch) - ord("a")] += 1

        seen: set[int] = set()
        deletions = 0

        for f in freq:
            current_freq = f

            while current_freq > 0 and current_freq in seen:
                current_freq -= 1
                deletions += 1
            if current_freq > 0:
                seen.add(current_freq)

        return deletions
