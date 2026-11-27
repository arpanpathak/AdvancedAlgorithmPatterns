use std::collections::HashMap;

impl Solution {
    pub fn top_k_frequent(nums: Vec<i32>, k: i32) -> Vec<i32> {
        let mut freq: HashMap<i32, usize> = HashMap::new();

        for num in nums {
            *freq.entry(num).or_insert(0) += 1;
        }

        let mut unique: Vec<(i32, usize)> = freq.into_iter().collect();
        let k = k as usize;
        if k >= unique.len() {
            return unique.into_iter().map(|(val, _)| val).collect();
        }

        Self::quick_select_dual(&mut unique, k - 1);
        unique.into_iter().take(k).map(|(val, _)| val).collect()
    }

    fn quick_select_dual(arr: &mut [(i32, usize)], target_index: usize) {
        let mut left = 0usize;
        let mut right = arr.len().saturating_sub(1);
        let mut rng_state: u64 = 0x9E37_79B9_7F4A_7C15;

        while left < right {
            let (p1, p2) = Self::partition_dual(arr, left, right, &mut rng_state);

            if target_index < p1 {
                if p1 == 0 {
                    return;
                }
                right = p1 - 1;
            } else if target_index > p2 {
                left = p2 + 1;
            } else if target_index == p1 || target_index == p2 {
                return;
            } else {
                left = p1 + 1;
                right = p2 - 1;
            }
        }
    }

    fn next_rand(state: &mut u64, bound: usize) -> usize {
        *state ^= *state << 13;
        *state ^= *state >> 7;
        *state ^= *state << 17;
        (*state as usize) % bound
    }

    fn partition_dual(
        arr: &mut [(i32, usize)],
        left: usize,
        right: usize,
        rng_state: &mut u64,
    ) -> (usize, usize) {
        let span = right - left + 1;
        let r1 = left + Self::next_rand(rng_state, span);
        let mut r2 = left + Self::next_rand(rng_state, span);

        while r1 == r2 && left != right {
            r2 = left + Self::next_rand(rng_state, span);
        }

        arr.swap(r1, left);
        if r2 == left {
            r2 = r1;
        }
        arr.swap(r2, right);

        // Descending frequency order: higher frequency comes first
        if arr[left].1 < arr[right].1 {
            arr.swap(left, right);
        }

        let left_pivot_freq = arr[left].1;
        let right_pivot_freq = arr[right].1;

        let mut smaller_boundary = left + 1;
        let mut larger_boundary = right - 1;
        let mut current = left + 1;

        while current <= larger_boundary {
            if arr[current].1 > left_pivot_freq {
                arr.swap(current, smaller_boundary);
                current += 1;
                smaller_boundary += 1;
            } else if arr[current].1 < right_pivot_freq {
                arr.swap(current, larger_boundary);
                if larger_boundary == 0 {
                    break;
                }
                larger_boundary -= 1;
            } else {
                current += 1;
            }
        }

        let p1 = smaller_boundary - 1;
        let p2 = larger_boundary + 1;
        arr.swap(left, p1);
        arr.swap(right, p2);
        (p1, p2)
    }
}
