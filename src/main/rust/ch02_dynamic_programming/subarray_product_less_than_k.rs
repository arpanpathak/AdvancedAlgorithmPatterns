impl Solution {
    /// @param nums input array
    /// @param k    bound (exclusive)
    /// @return     count of subarrays with product < k
    pub fn num_subarray_product_less_than_k(nums: Vec<i32>, k: i32) -> i32 {
        if k <= 1 {
            return 0;
        }

        let (mut count, mut product, mut left) = (0usize, 1, 0usize);

        for (right, &num) in nums.iter().enumerate() {
            product *= num;

            while product >= k {
                product /= nums[left];
                left += 1;
            }

            count += right - left + 1;
        }
        count as i32
    }
}
