impl Solution {
    /// @param s input string
    /// @return  true iff one deletion can make it a palindrome
    pub fn valid_palindrome(s: String) -> bool {
        let bytes: Vec<char> = s.chars().collect();

        fn is_pal(bytes: &Vec<char>, mut l: i32, mut r: i32) -> bool {
            while l < r {
                if bytes[l as usize] != bytes[r as usize] { return false; }
                l += 1;
                r -= 1;
            }

            true
        }

        let (mut left, mut right) = (0i32, bytes.len() as i32 - 1);

        while left < right {
            if bytes[left as usize] != bytes[right as usize] {
                return is_pal(&bytes, left + 1, right) || is_pal(&bytes, left, right - 1);
            }
            left += 1;
            right -= 1;
        }

        true
    }
}
