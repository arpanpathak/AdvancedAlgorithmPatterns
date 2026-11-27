impl Solution {
    /// @param query_ip candidate IP string
    /// @return         "IPv4", "IPv6", or "Neither"
    pub fn valid_ip_address(query_ip: String) -> String {
        fn is_ipv4(ip: &str) -> bool {
            let parts: Vec<&str> = ip.split('.').collect();
            if parts.len() != 4 { return false; }
            for p in parts {
                if p.is_empty() || p.len() > 3 { return false; }
                if p.len() > 1 && p.starts_with('0') { return false; }   // no leading zeros
                if !p.bytes().all(|b| b.is_ascii_digit()) { return false; }
                if p.parse::<i32>().map_or(true, |v| v > 255) { return false; }
            }

            true
        }

        fn is_ipv6(ip: &str) -> bool {
            let parts: Vec<&str> = ip.split(':').collect();
            if parts.len() != 8 { return false; }
            for p in parts {
                if p.is_empty() || p.len() > 4 { return false; }
                if !p.bytes().all(|b| b.is_ascii_hexdigit()) { return false; }
            }

            true
        }

        if is_ipv4(&query_ip) { "IPv4".to_string() }
        else if is_ipv6(&query_ip) { "IPv6".to_string() }
        else { "Neither".to_string() }
    }
}
