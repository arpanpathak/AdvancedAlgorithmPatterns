from bisect import bisect_left

class MyCalendar:
    """start-time sorted list of (start, end)"""

    def __init__(self):
        self.bookings = []

    def book(self, start_time: int, end_time: int) -> bool:
        i = bisect_left(self.bookings, (start_time, end_time))

        if i > 0 and start_time < self.bookings[i - 1][1]:
            return False                       # prev overlaps
        if i < len(self.bookings) and self.bookings[i][0] < end_time:
            return False                       # next overlaps

        self.bookings.insert(i, (start_time, end_time))
        return True
