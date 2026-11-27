impl Solution {
    /// @param haystack the string to search in
    /// @param needle   the pattern to find
    /// @return         first index of needle in haystack, or -1
    pub fn str_str(haystack: String, needle: String) -> i32 {
        let (h, n) = (haystack.as_bytes(), needle.as_bytes());
        if n.is_empty() {
            return 0;
        }
        if h.len() < n.len() {
            return -1;
        }

        const BASE: i64 = 26;
        const MOD: i64 = 1_000_000_007;
        let m = n.len();
        let (mut target, mut window, mut power) = (0i64, 0i64, 1i64);

        for i in 0..m {
            target = (target * BASE + (n[i] - b'a') as i64) % MOD;
            window = (window * BASE + (h[i] - b'a') as i64) % MOD;
            if i < m - 1 {
                power = power * BASE % MOD;
            }
        }

        if window == target && &h[..m] == n {
            return 0;
        }

        for i in m..h.len() {
            let outgoing = (h[i - m] - b'a') as i64;
            let incoming = (h[i] - b'a') as i64;
            window = (window - outgoing * power % MOD + MOD) % MOD;
            window = (window * BASE + incoming) % MOD;

            let start = i - m + 1;
            if window == target && &h[start..start + m] == n {
                return start as i32;
            }
        }
        -1
    }
}
