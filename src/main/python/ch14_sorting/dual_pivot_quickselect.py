from collections import Counter
import random

class DualPivotQuickSelect:
    def top_k_frequent(self, nums: list[int], k: int) -> list[int]:
        freq = Counter(nums)
        unique = list(freq.keys())

        def cmp(a: int, b: int) -> int:
            if freq[a] > freq[b]:
                return -1
            if freq[a] < freq[b]:
                return 1

            return 0

        self._quick_select_dual(unique, k - 1, cmp)
        return unique[:k]

    def _quick_select_dual(self, arr: list[int], target_index: int, cmp) -> None:
        left, right = 0, len(arr) - 1

        while left < right:
            p1, p2 = self._partition_dual(arr, left, right, cmp)
            if target_index < p1:
                right = p1 - 1
            elif target_index > p2:
                left = p2 + 1
            elif target_index == p1 or target_index == p2:
                return
            else:
                left = p1 + 1
                right = p2 - 1

    def _partition_dual(
        self, arr: list[int], left: int, right: int, cmp
    ) -> tuple[int, int]:
        r1 = random.randint(left, right)
        r2 = random.randint(left, right)

        while r1 == r2 and left != right:
            r2 = random.randint(left, right)

        arr[r1], arr[left] = arr[left], arr[r1]
        if r2 == left:
            r2 = r1
        arr[r2], arr[right] = arr[right], arr[r2]

        if cmp(arr[left], arr[right]) > 0:
            arr[left], arr[right] = arr[right], arr[left]

        left_pivot = arr[left]
        right_pivot = arr[right]
        smaller_boundary = left + 1
        larger_boundary = right - 1
        current = left + 1

        while current <= larger_boundary:
            if cmp(arr[current], left_pivot) < 0:
                arr[current], arr[smaller_boundary] = arr[smaller_boundary], arr[current]
                current += 1
                smaller_boundary += 1
            elif cmp(arr[current], right_pivot) > 0:
                arr[current], arr[larger_boundary] = arr[larger_boundary], arr[current]
                larger_boundary -= 1
            else:
                current += 1

        arr[left], arr[smaller_boundary - 1] = arr[smaller_boundary - 1], arr[left]
        arr[right], arr[larger_boundary + 1] = arr[larger_boundary + 1], arr[right]
        return smaller_boundary - 1, larger_boundary + 1
