impl Solution {
    /// @param image pixel grid
    /// @param sr    start row
    /// @param sc    start column
    /// @param color new color for the connected region
    /// @return      the painted grid
    pub fn flood_fill(image: Vec<Vec<i32>>, sr: i32, sc: i32, color: i32) -> Vec<Vec<i32>> {
        let mut image = image;
        let start = image[sr as usize][sc as usize];
        if start == color { return image; }              // nothing to do

        fn dfs(image: &mut Vec<Vec<i32>>, r: i32, c: i32, start: i32, color: i32) {
            let (m, n) = (image.len() as i32, image[0].len() as i32);
            if r < 0 || r >= m || c < 0 || c >= n || image[r as usize][c as usize] != start {
                return;
            }
            image[r as usize][c as usize] = color;       // paint
            dfs(image, r + 1, c, start, color);          // down, up, right, left
            dfs(image, r - 1, c, start, color);
            dfs(image, r, c + 1, start, color);
            dfs(image, r, c - 1, start, color);
        }

        dfs(&mut image, sr, sc, start, color);
        image
    }
}
