use std::collections::HashSet;

impl Solution {
    /// @param trees point coordinates
    /// @return      the convex hull (fence posts)
    pub fn outer_trees(mut trees: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        if trees.len() <= 3 {
            return trees;
        }
        trees.sort_unstable();

        let cross = |a: &[i32], b: &[i32], c: &[i32]| {
            (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        };

        let build_half = |iter: Box<dyn Iterator<Item = &Vec<i32>>>| -> Vec<Vec<i32>> {
            let mut hull: Vec<Vec<i32>> = Vec::new();

            for p in iter {
                while hull.len() >= 2 && cross(&hull[hull.len() - 2], &hull[hull.len() - 1], p) < 0
                {
                    hull.pop();
                }
                hull.push(p.clone());
            }

            hull
        };

        let lower = build_half(Box::new(trees.iter()));
        let upper = build_half(Box::new(trees.iter().rev()));

        lower
            .into_iter()
            .chain(upper)
            .collect::<HashSet<_>>()
            .into_iter()
            .collect()
    }
}
