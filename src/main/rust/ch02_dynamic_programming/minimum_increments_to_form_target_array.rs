impl Solution {
    pub fn min_number_operations(target: Vec<i32>) -> i32 {
        let Some(&first) = target.first() else {
            return 0;
        };

        let mut operations = first;

        for pair in target.windows(2) {
            if pair[1] > pair[0] {
                operations += pair[1] - pair[0];
            }
        }

        operations
    }
}
