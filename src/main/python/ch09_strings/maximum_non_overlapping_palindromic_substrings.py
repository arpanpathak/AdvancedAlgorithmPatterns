class MaximumNumberOfNonOverlappingPalindromicSubstring:
    def max_palindromes(self, s: str, k: int) -> int:
        count = 0
        n = len(s)
        last_end = -1

        for i in range(n):
            odd_end = self._expand_from_center(s, i, i, k, last_end)
            even_end = self._expand_from_center(s, i, i + 1, k, last_end)

            if odd_end != -1 and even_end != -1:
                end_pos = min(odd_end, even_end)
            elif odd_end != -1:
                end_pos = odd_end
            else:
                end_pos = even_end

            if end_pos != -1:
                count += 1
                last_end = end_pos

        return count

    def _expand_from_center(
        self, s: str, left: int, right: int, k: int, last_end: int
    ) -> int:
        l, r = left, right
        n = len(s)

        while l >= 0 and l > last_end and r < n and s[l] == s[r]:
            if r - l + 1 >= k:
                return r
            l -= 1
            r += 1

        return -1
