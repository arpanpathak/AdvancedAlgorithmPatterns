impl Solution {
    /// @param nums input array
    /// @return     true iff an increasing triplet exists
    pub fn increasing_triplet(nums: Vec<i32>) -> bool {
        let (mut smallest, mut second) = (i32::MAX, i32::MAX);

        for num in nums {
            if num <= smallest {
                smallest = num;
            } else if num <= second {
                second = num;
            } else {
                return true;
            }
        }

        false
    }
}
