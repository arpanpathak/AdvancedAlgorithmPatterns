class MinimumSwapsToGroupAllOnesTogether:
    def min_swaps(self, data: list[int]) -> int:
        total_ones = sum(data)

        if total_ones == 0 or total_ones == len(data):
            return 0

        current_ones = sum(data[:total_ones])
        max_ones = current_ones

        for i in range(total_ones, len(data)):
            current_ones += data[i] - data[i - total_ones]
            if current_ones > max_ones:
                max_ones = current_ones

        return total_ones - max_ones
