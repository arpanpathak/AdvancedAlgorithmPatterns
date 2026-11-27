// Rust has no implicit-node segment trees in std — the two-level sweep
// (bookings list + double-booked ranges list) is the idiomatic port:

struct MyCalendarTwo {
    bookings: Vec<(i32, i32)>,
    overlaps: Vec<(i32, i32)>,
}

impl MyCalendarTwo {
    fn new() -> Self { Self { bookings: Vec::new(), overlaps: Vec::new() } }

    /// @param startTime booking start
    /// @param endTime   booking end (exclusive)
    /// @return          true if no triple-booking results
    fn book(&mut self, start: i32, end: i32) -> bool {
        for &(os, oe) in &self.overlaps {
            if start < oe && os < end { return false; }   // triple!
        }

        for &(bs, be) in &self.bookings {
            let s = start.max(bs);
            let e = end.min(be);
            if s < e { self.overlaps.push((s, e)); }      // new double-booking
        }
        self.bookings.push((start, end));
        true
    }
}
