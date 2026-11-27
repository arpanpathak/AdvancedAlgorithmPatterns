impl Solution {
    /// @return total covered area
    pub fn compute_area(
        ax1: i32, ay1: i32, ax2: i32, ay2: i32,
        bx1: i32, by1: i32, bx2: i32, by2: i32,
    ) -> i32 {
        let a = (ax2 - ax1) * (ay2 - ay1);
        let b = (bx2 - bx1) * (by2 - by1);

        let ox = (ax2.min(bx2) - ax1.max(bx1)).max(0);
        let oy = (ay2.min(by2) - ay1.max(by1)).max(0);

        a + b - ox * oy
    }
}
