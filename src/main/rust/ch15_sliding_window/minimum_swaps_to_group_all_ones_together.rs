impl Solution {
    pub fn min_swaps(data: Vec<i32>) -> i32 {
        let total_ones: usize = data.iter().filter(|&&x| x == 1).count();

        if total_ones == 0 || total_ones == data.len() {
            return 0;
        }

        let mut current_ones: usize = data[..total_ones]
            .iter()
            .filter(|&&x| x == 1)
            .count();
        let mut max_ones = current_ones;

        for i in total_ones..data.len() {
            if data[i] == 1 {
                current_ones += 1;
            }
            if data[i - total_ones] == 1 {
                current_ones -= 1;
            }
            max_ones = max_ones.max(current_ones);
        }

        (total_ones - max_ones) as i32
    }
}
