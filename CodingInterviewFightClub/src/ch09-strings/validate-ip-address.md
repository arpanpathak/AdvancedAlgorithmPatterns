# 9.7 Validate IP Address

> **Source:** [`src/main/kotlin/string/ValidateIPAddress.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidateIPAddress.kt)
> **Pattern:** segment validation · **Core page**

## The Problem

Given a candidate string `queryIP`, classify it as `"IPv4"`, `"IPv6"`, or `"Neither"`:

- **`"IPv4"`**: Four decimal segments separated by `'.'`, where each segment is an integer from `0` to `255` with no leading zeros (for example, `"0"` is valid, whereas `"01"` is invalid).
- **`"IPv6"`**: Eight hexadecimal segments separated by `':'`, where each segment has length `1` to `4` and consists of hexadecimal characters (`'0'`–`'9'`, `'a'`–`'f'`, `'A'`–`'F'`); leading zeros are permitted, but `"::"` shorthand compression is not allowed.
- **`"Neither"`**: Any string that fails both grammars.

- Constraints: `queryIP` consists of English letters, digits, `'.'`, and `':'`; length is at most $100$.

## Examples

```
Input:  queryIP = "172.16.254.1"
Output: "IPv4"
Explanation: Splits on '.' into 4 segments ("172", "16", "254", "1"); each consists of digits in [0, 255]
             with no leading zeros.
```

```
Input:  queryIP = "2001:0db8:85a3:0:0:8A2E:0370:7334"
Output: "IPv6"
Explanation: Splits on ':' into 8 segments, each of length 1..4 containing valid hexadecimal digits only
             (leading zeros such as "0db8" and "0370" are allowed in IPv6).
```

```
Input:  queryIP = "256.256.256.256"
Output: "Neither"
Explanation: Contains 4 dot-separated segments, but 256 exceeds the IPv4 octet upper bound of 255.
```

```
Input:  queryIP = "01.01.01.01"
Output: "Neither"
Explanation: Multi-digit IPv4 segments cannot have leading zeros ("01" is invalid).
```

<figure>
<img src="../figures/ch09_validate_ip_address.svg" alt="Validate IP Address diagram"/>
</figure>

## Intuition: Grammar-Based Segment Validation

Compare `"172.16.254.1"` against `"01.01.01.01"`, `"256.256.256.256"`, and `"2001:0db8:85a3:0:0:8A2E:0370:7334"`. The delimiter immediately separates the two formats: dots (`'.'`) signal a 4-segment IPv4 check where each segment must contain 1 to 3 decimal digits with no leading zero and numeric value at most `255` (rejecting `"01"` by the leading-zero rule and `"256"` by the upper bound), whereas colons (`':'`) signal an 8-segment IPv6 check where each segment has 1 to 4 hexadecimal digits and leading zeros such as `"0db8"` are permitted.

Two common baselines fail on subtle specification boundaries. Monolithic regular expressions obscure individual failure modes and frequently mishandle leading zeros, trailing delimiters, or mixed-case hexadecimal digits while adding engine overhead. Conversely, direct splitting followed immediately by integer parsing (such as `Integer.parseInt`) accepts illegal leading zeros (`"01"` parses to `1`) and leading signs (`"+1"`), overflows on long digit runs, or drops trailing empty tokens when using language defaults such as Java's one-argument `String.split`.

Format validation problems reduce to deterministic grammar checks: because valid IPv4 and IPv6 addresses are disjoint regular languages partitioned by their structural delimiters (`'.'` versus `':'`), validation decomposes into an ordered conjunction of independent, short-circuiting segment invariants. Correctness depends on enumerating every corner case without omission.

For **IPv4**, a valid address satisfies five invariants:
1. Splitting on `'.'` yields exactly four segments.
2. Each segment is non-empty (rejecting consecutive, leading, or trailing dots).
3. Every character in each segment is an ASCII decimal digit (rejecting inputs such as `"1e1"`).
4. No multi-digit segment begins with `'0'` (length is `1`, or `segment[0] != '0'`).
5. The segment length is at most three digits and its parsed integer value lies in `[0, 255]`, ensuring that arbitrarily long numeric strings cannot cause integer overflow (the reference Kotlin implementation also guards `toInt()` with `NumberFormatException`).

For **IPv6**, a valid address satisfies three invariants:
1. Splitting on `':'` yields exactly eight segments (compressed `"::"` notation is disallowed by this specification).
2. Each segment has length between `1` and `4` inclusive.
3. Every character is a hexadecimal digit: `'0'` through `'9'`, `'a'` through `'f'`, or `'A'` through `'F'`.

**Leading and trailing delimiter guards and evaluation order.** On `"1.2.3.4."`, splitting on `'.'` produces five segments (`["1", "2", "3", "4", ""]`), which fails the segment-count check directly. Guarding `startsWith` and `endsWith` explicitly at the top of both helpers provides an immediate rejection and prevents subtle bugs in languages whose default `split` discards trailing empty strings (such as Java's one-argument `String.split`, which requires a `-1` limit argument to retain trailing empties). Equally important is predicate ordering: cheap structural checks (segment count, length bounds, and character-class membership) run before numeric parsing so malformed segments short-circuit early.

<div class="callout keyidea">
<span class="label">Key idea</span>

Ordering segment predicates from structural to numeric (delimiter arity $\to$ length bounds $\to$ character-class membership $\to$ canonical leading-zero rule $\to$ numeric range) guarantees that `toInt()` is invoked only on 1-to-3-digit non-negative decimal strings, eliminating integer overflow and keeping every syntactic rule independently auditable.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Three edge cases account for most validation bugs: (1) leading zeros are forbidden in multi-digit IPv4 octets (`"01.01.01.01"` is `"Neither"`, whereas `"0.0.0.0"` is `"IPv4"`), while leading zeros are permitted in IPv6 groups (`"0db8"` is valid); (2) trailing delimiters (`"1.2.3.4."`) must produce an extra empty segment rather than being stripped by `split`; and (3) compressed IPv6 notation (`"::"`) yields empty segments and is rejected under this specification.

</div>

Evaluating representative inputs against the ordered invariants highlights how each predicate isolates a distinct failure mode:

| Input `queryIP` | Delimiter / Arity | Length & Charset | Leading-Zero / Range | Result |
| :--- | :--- | :--- | :--- | :--- |
| `"172.16.254.1"` | `'.'` $\to$ 4 segments | All 1-3 decimal digits | No leading zeros; all in `[0, 255]` | `"IPv4"` |
| `"01.01.01.01"` | `'.'` $\to$ 4 segments | All 1-3 decimal digits | `"01"` fails leading-zero rule | `"Neither"` |
| `"256.256.256.256"` | `'.'` $\to$ 4 segments | All 1-3 decimal digits | `256 > 255` fails range check | `"Neither"` |
| `"1.2.3.4."` | Ends with `'.'` (5 segments) | Short-circuited | Short-circuited | `"Neither"` |
| `"2001:0db8:85a3:0:0:8A2E:0370:7334"` | `':'` $\to$ 8 segments | All 1-4 hex digits | Leading zeros allowed in IPv6 | `"IPv6"` |
| `"2001:0db8:85a3::8A2E:0370:7334"` | `':'` $\to$ 7 segments (1 empty) | Fails arity and length | Short-circuited | `"Neither"` |

## Approach 1: Regular Expression Matching

Both grammars can be expressed as anchored regular expressions, such as `^((25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(...)$` for IPv4. Although compact, complex regular expressions obscure individual failure modes and are prone to subtle specification errors involving leading zeros, empty tokens, or case sensitivity. Explicit segment validation expresses each syntactic invariant as a readable, independently testable predicate.

## Approach 2: Delimiter Splitting and Segment Validation (Optimal)

The reference implementation dispatches `queryIP` to `isValidIPv4` and `isValidIPv6` in sequence, returning `"Neither"` when both predicates fail. Each helper splits the string on its respective delimiter and applies short-circuiting segment checks.

```kotlin
class ValidateIPAddress {
    /**
     * @param queryIP candidate IP string
     * @return        "IPv4", "IPv6", or "Neither"
     */
    fun validIPAddress(queryIP: String): String {
        return when {
            isValidIPv4(queryIP) -> "IPv4"
            isValidIPv6(queryIP) -> "IPv6"
            else -> "Neither"
        }
    }

    private fun isValidIPv4(ip: String): Boolean {
        if (ip.startsWith('.') || ip.endsWith('.')) return false

        val segments = ip.split('.')
        if (segments.size != 4) return false

        return segments.all { segment ->
            segment.isNotEmpty() &&                      // no empty segments
                segment.all { it.isDigit() } &&          // digits only
                (segment.length == 1 || segment[0] != '0') &&   // no leading zeros
                segment.length <= 3 &&                   // at most 3 digits
                try {
                    segment.toInt() in 0..255            // value range (also catches overflow)
                } catch (e: NumberFormatException) {
                    false
                }
        }
    }

    private fun isValidIPv6(ip: String): Boolean {
        if (ip.startsWith(':') || ip.endsWith(':')) return false

        val segments = ip.split(':')
        if (segments.size != 8) return false

        return segments.all { segment ->
            segment.length in 1..4 &&                    // 1-4 chars per group
                segment.all { char ->
                    char.isDigit() || char.lowercaseChar() in 'a'..'f'   // hex digits
                }
        }
    }
}
```

```java
public class ValidateIPAddress {
    /**
     * @param queryIP candidate IP string
     * @return        "IPv4", "IPv6", or "Neither"
     */
    public String validIPAddress(String queryIP) {
        if (isIPv4(queryIP)) return "IPv4";
        if (isIPv6(queryIP)) return "IPv6";
        return "Neither";
    }

    private boolean isIPv4(String ip) {
        String[] parts = ip.split("\\.", -1);          // -1 keeps trailing empty segments
        if (parts.length != 4) return false;

        for (String p : parts) {
            if (p.isEmpty() || p.length() > 3) return false;
            if (p.length() > 1 && p.charAt(0) == '0') return false;   // no leading zeros
            for (char c : p.toCharArray()) if (!Character.isDigit(c)) return false;
            try {
                if (Integer.parseInt(p) > 255) return false;
            } catch (NumberFormatException e) {
                return false;                          // overflow (very long segment)
            }
        }

        return true;
    }

    private boolean isIPv6(String ip) {
        String[] parts = ip.split(":", -1);
        if (parts.length != 8) return false;

        for (String p : parts) {
            if (p.length() < 1 || p.length() > 4) return false;
            for (char c : p.toLowerCase().toCharArray()) {
                boolean hex = (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f');
                if (!hex) return false;
            }
        }

        return true;
    }
}
```

```cpp
#include <cctype>
#include <string>
#include <vector>

class ValidateIPAddress {
    bool isIPv4(const std::string& ip) {
        std::vector<std::string> parts;
        std::string cur;

        for (char c : ip) {
            if (c == '.') { parts.push_back(cur); cur.clear(); }
            else cur += c;
        }
        parts.push_back(cur);
        if (parts.size() != 4) return false;

        for (auto& p : parts) {
            if (p.empty() || p.size() > 3) return false;
            if (p.size() > 1 && p[0] == '0') return false;        // no leading zeros
            int value = 0;

            for (char c : p) {
                if (!std::isdigit(c)) return false;
                value = value * 10 + (c - '0');
            }
            if (value > 255) return false;
        }

        return true;
    }

    bool isIPv6(const std::string& ip) {
        std::vector<std::string> parts;
        std::string cur;

        for (char c : ip) {
            if (c == ':') { parts.push_back(cur); cur.clear(); }
            else cur += c;
        }
        parts.push_back(cur);
        if (parts.size() != 8) return false;

        for (auto& p : parts) {
            if (p.empty() || p.size() > 4) return false;
            for (char c : p) {
                bool hex = std::isdigit(c) || (std::tolower(c) >= 'a' && std::tolower(c) <= 'f');
                if (!hex) return false;
            }
        }

        return true;
    }

public:
    /**
     * @param queryIP candidate IP string
     * @return        "IPv4", "IPv6", or "Neither"
     */
    std::string validIPAddress(std::string queryIP) {
        if (isIPv4(queryIP)) return "IPv4";
        if (isIPv6(queryIP)) return "IPv6";
        return "Neither";
    }
};
```

```python
def valid_ip_address(query_ip: str) -> str:
    """
    @param query_ip: candidate IP string
    @return:         "IPv4", "IPv6", or "Neither"
    """
    def is_ipv4(ip: str) -> bool:
        parts = ip.split(".")
        if len(parts) != 4:
            return False
        for p in parts:
            if not p or not p.isdigit() or (len(p) > 1 and p[0] == "0"):
                return False
            if int(p) > 255:                 # int() also handles absurd lengths
                return False

        return True

    def is_ipv6(ip: str) -> bool:
        parts = ip.split(":")
        if len(parts) != 8:
            return False
        for p in parts:
            if not (1 <= len(p) <= 4):
                return False
            if not all(c.isdigit() or c.lower() in "abcdef" for c in p):
                return False

        return True

    if is_ipv4(query_ip):
        return "IPv4"
    if is_ipv6(query_ip):
        return "IPv6"

    return "Neither"
```

```rust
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
```

### Declarative Predicate Variant (`ValidateIPAddressBetterImplementation.kt`)

An alternative Kotlin implementation in the repository expresses the validator declaratively using a top-level `when` expression and `all {}` segment predicates with `toIntOrNull()` in place of exception handling:

```kotlin
class ValidateIPAddressBetterImplementation {
    fun validIPAddress(queryIP: String): String = when {
        isValidIPv4(queryIP) -> "IPv4"
        isValidIPv6(queryIP) -> "IPv6"
        else -> "Neither"
    }

    private fun isValidIPv4(ip: String): Boolean {
        val segments = ip.split('.')
        if (segments.size != 4) return false

        return segments.all {
            it.isNotEmpty() &&                       // no empty segments
                    it.length <= 3 &&                // no 4-digit numbers
                    it.all(Char::isDigit) &&
                    (it.length == 1 || it.first() != '0') &&   // no leading zeros
                    (it.toIntOrNull() in 0..255)     // range check
        }
    }
}
```

In this declarative formulation, each of the five IPv4 invariants maps directly to one conjunct inside `segments.all { ... }`, and `toIntOrNull() in 0..255` safely replaces the `try`/`catch` block. The IPv6 predicate mirrors this structure using `split(':')`, eight segments of length `1..4`, and hexadecimal character membership.

## Dry run

**Input:** a spread of cases.

```
"172.16.254.1":  4 segments, all 1-3 digits, no leading zeros, all <= 255 -> IPv4 ✓
"2001:0db8:85a3:0:0:8A2E:0370:7334":  8 segments, each 1-4 hex chars (uppercase A-E fine) -> IPv6 ✓

"256.256.256.256":  segment "256" -> toInt = 256 > 255 -> fail -> Neither ✓
"01.01.01.01":      segment "01": length 2 and starts with '0' -> fail -> Neither ✓
"1e1.4.5.6":        segment "1e1": not all digits -> fail -> Neither ✓
"1.2.3.4.":         split -> ["1","2","3","4",""]: 5 segments -> fail -> Neither ✓
"2001:0db8:85a3::8A2E:0370:7334":  "::" -> empty segment -> fail -> Neither ✓
```

Two edge cases illustrate why every invariant is independent. The input `"01.01.01.01"` satisfies digit-only membership, length bounds, and numeric range (`1 <= 255`), so only the explicit leading-zero check rejects it. Conversely, `"256.256.256.256"` satisfies the digit, length, and leading-zero checks, so only the upper-bound comparison (`<= 255`) catches it.

## Complexity

Let $n$ denote the length of `queryIP`.

**Time.** Splitting the string and validating every character of each segment scans the $n$ characters at most a constant number of times:

$$
T(n) = O(n)
$$

Each predicate inspects each character a bounded number of times and short-circuits on the first violation.

**Space.** Storing the list of split segments requires space proportional to $n$ (or $O(1)$ if implemented with index-based scanning without `split`):

$$
S(n) = O(n)
$$

The split array holds slices whose total length equals the non-delimiter characters of `queryIP`.

## Variants & follow-ups

Several repository problems exercise the same deterministic grammar-validation discipline. **Validate IP Address (declarative variant)** ([`src/main/kotlin/string/ValidateIPAddressBetterImplementation.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidateIPAddressBetterImplementation.kt)) demonstrates predicate composition with `toIntOrNull()`, and an index-scanning variant can further eliminate `split` allocations to achieve $O(1)$ space. **Valid Number** ([`src/main/kotlin/string/ValidNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidNumber.kt)) applies state-machine grammar validation to numeric literals containing signs, decimal points, and exponents. **Excel Sheet Column Number** ([`src/main/kotlin/string/ExcelSheetToColumnNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ExcelSheetToColumnNumber.kt)) applies positional character-to-value conversion under strict alphabet constraints.

A standard interview follow-up asks why explicit segment validation is preferred over a regular expression. Although a regular expression encodes the grammar concisely, it obscures failure diagnostics and is easy to get subtly wrong on edge cases such as leading zeros, trailing delimiters, or integer overflow. Explicit segment validation maps every syntactic requirement to an isolated, auditable predicate and directly corresponds to unit test cases.
