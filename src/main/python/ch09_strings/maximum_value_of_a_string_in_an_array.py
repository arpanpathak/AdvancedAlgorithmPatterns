class MaximumValueOfAStringIsAnArray:
    def maximum_value(self, strs: list[str]) -> int:
        max_val = 0

        for s in strs:
            val = int(s) if s.isdigit() else len(s)
            if val > max_val:
                max_val = val

        return max_val
