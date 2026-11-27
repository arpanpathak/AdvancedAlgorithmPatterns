#[derive(Clone, Copy)]
pub struct Point {
    pub x: i64,
    pub y: i64,
}

impl Solution {
    pub fn segments_intersect(a: Point, b: Point, c: Point, d: Point) -> bool {
        let abc = Self::orientation(a, b, c);
        let abd = Self::orientation(a, b, d);
        let cda = Self::orientation(c, d, a);
        let cdb = Self::orientation(c, d, b);

        if abc != abd && cda != cdb {
            return true;
        }

        (abc == 0 && Self::on_segment(c, a, b))
            || (abd == 0 && Self::on_segment(d, a, b))
            || (cda == 0 && Self::on_segment(a, c, d))
            || (cdb == 0 && Self::on_segment(b, c, d))
    }

    fn orientation(p: Point, q: Point, r: Point) -> i8 {
        let dx1 = (q.x - p.x) as i128;
        let dy1 = (q.y - p.y) as i128;
        let dx2 = (r.x - q.x) as i128;
        let dy2 = (r.y - q.y) as i128;
        let cross = dx1 * dy2 - dy1 * dx2;

        if cross > 0 {
            -1
        } else if cross < 0 {
            1
        } else {
            0
        }
    }

    fn on_segment(p: Point, start: Point, end: Point) -> bool {
        p.x >= start.x.min(end.x)
            && p.x <= start.x.max(end.x)
            && p.y >= start.y.min(end.y)
            && p.y <= start.y.max(end.y)
    }
}
