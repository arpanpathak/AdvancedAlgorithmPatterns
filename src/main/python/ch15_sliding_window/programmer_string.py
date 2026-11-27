from collections import Counter

class ProgrammerString:
    def find_non_programmer_string_sections(self, t: str) -> int:
        target_freq = Counter("programmer")
        window_freq: Counter[str] = Counter()

        window_start = 0
        matched_sum = 0

        for i, ch in enumerate(t):
            if ch not in target_freq:
                continue

            window_freq[ch] += 1
            min_window_length: int | None = None

            while window_start <= i and self._is_matched(target_freq, window_freq):
                length = i - window_start + 1
                if min_window_length is None or length < min_window_length:
                    min_window_length = length

                start_char = t[window_start]
                if start_char in window_freq:
                    window_freq[start_char] -= 1
                    if window_freq[start_char] == 0:
                        del window_freq[start_char]
                window_start += 1

            if min_window_length is not None:
                matched_sum += min_window_length
                window_freq.clear()
                window_start = i + 1

        return len(t) - matched_sum

    def _is_matched(
        self, target: Counter[str], window: Counter[str]
    ) -> bool:
        return all(window.get(ch, 0) >= count for ch, count in target.items())
