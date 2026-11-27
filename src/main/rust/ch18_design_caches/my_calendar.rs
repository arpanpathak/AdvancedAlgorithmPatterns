use std::collections::BTreeMap;

struct MyCalendar {
    cal: BTreeMap<i32, i32>,
}

impl MyCalendar {
    fn new() -> Self { Self { cal: BTreeMap::new() } }

    /// @param start_time interval start (inclusive)
    /// @param end_time   interval end (exclusive)
    /// @return           true iff booked without overlap
    fn book(&mut self, start_time: i32, end_time: i32) -> bool {
        if let Some((_, &prev_end)) = self.cal.range(..=start_time).next_back() {
            if start_time < prev_end { return false; }      // prev overlaps
        }
        if let Some((&next_start, _)) = self.cal.range(start_time..).next() {
            if next_start < end_time { return false; }      // next overlaps
        }

        self.cal.insert(start_time, end_time);
        true
    }
}
