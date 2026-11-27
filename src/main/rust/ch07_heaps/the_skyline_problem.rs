use std::collections::BTreeMap;

impl Solution {
    /// @param buildings [left, right, height]
    /// @return          skyline key points [[x, height], ...]
    pub fn get_skyline(buildings: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let mut points: Vec<(i32, i32)> = Vec::new();

        for b in &buildings {
            points.push((b[0], -b[2]));     // start = negative
            points.push((b[1], b[2]));      // end = positive
        }
        points.sort();

        let mut heights: BTreeMap<i32, i32> = BTreeMap::new();   // height -> count (max at last)
        heights.insert(0, 1);               // the ground
        let mut result = Vec::new();
        let mut prev = 0;

        for (x, h) in points {
            if h < 0 {
                *heights.entry(-h).or_insert(0) += 1;           // start
            } else {
                let entry = heights.entry(h).or_insert(0);
                *entry -= 1;                                    // end
                if *entry == 0 { heights.remove(&h); }
            }

            let current = *heights.last_key_value().unwrap().0; // max active height
            if current != prev {                                // the outline changed
                result.push(vec![x, current]);
                prev = current;
            }
        }

        result
    }
}
