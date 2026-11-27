impl Solution {
    /// @param flowerbed 0=empty, 1=planted
    /// @param n         flowers to plant
    /// @return          true iff n flowers can be planted non-adjacently
    pub fn can_place_flowers(mut flowerbed: Vec<i32>, n: i32) -> bool {
        if n <= 0 {
            return true;
        }

        let mut planted = 0;
        let len = flowerbed.len();

        for i in 0..len {
            let left_empty = i == 0 || flowerbed[i - 1] == 0;
            let right_empty = i + 1 == len || flowerbed[i + 1] == 0;

            if flowerbed[i] == 0 && left_empty && right_empty {
                flowerbed[i] = 1;           // plant: block the neighbors
                planted += 1;
                if planted >= n {
                    return true;            // early exit
                }
            }
        }

        false
    }
}
