# 9.0 Pattern Primer: The Three Lenses

A string is a *sequence of characters*, and the properties of that sequence relevant to an algorithm depend on the problem specification. Nearly every string problem in this chapter falls under one of three analytical lenses: character counts, structural patterns, or positional geometry.

<figure>
<img src="../figures/ch09_pattern_primer.svg" alt="Pattern Primer diagram"/>
</figure>

<div class="callout keyidea"><span class="label">Key idea</span> Before writing string manipulation code, classify the problem by what must be preserved: character frequencies (counts), relative mapping shape (patterns), or exact character indices (structure). That classification immediately selects the data structure and time complexity.</div>

## Lens 1: Counts (Multiset Equivalence)

Anagram problems (["Valid Anagram"](valid-anagram.md), ["Group Anagrams"](group-anagrams.md)) disregard character *order* entirely: two strings are anagrams if and only if every character appears with identical frequency. The standard tool is a **frequency table**, often implemented as a single **+1 / -1 counter**: increment counts while scanning the first string, decrement counts while scanning the second, and verify that every entry equals zero. This eliminates the need to allocate and compare two separate maps.

Two counting representations cover virtually all alphabet constraints:

- **`int[26]`**: Lowercase English letters map to indices via `c - 'a'`. This uses $O(1)$ space (a fixed 26-element array) with zero hashing overhead, making it the default choice for ASCII lowercase inputs.
- **`Map<Char, Int>`**: Supports arbitrary Unicode or unbounded alphabets at the cost of hash table overhead and $O(\Sigma)$ space, where $\Sigma$ denotes the alphabet size.

When a frequency vector serves as a grouping *key* (["Group Anagrams"](group-anagrams.md)), the 26-element count array acts as a canonical signature shared exclusively by strings within the same anagram equivalence class.

## Lens 2: Patterns (Mapping Equivalence)

Certain problems depend on the *structural pattern* of a string rather than its literal characters. For example, ["Isomorphic Strings"](isomorphic-strings.md) asks whether two strings share the same bijective *substitution pattern*. The corresponding technique is **first-occurrence encoding**: replace each character with the index of its first appearance in the string. Two strings are isomorphic if and only if their encoded sequences match. Reducing an equivalence relation to *canonical string equality* is a broadly reusable technique that also underpins anagram grouping via sorted strings or frequency-vector keys.

## Lens 3: Structure (Prefixes, Palindromes, and Boundaries)

Other algorithms operate directly on the positional geometry of the sequence:

- **Prefixes** (["Longest Common Prefix"](longest-common-prefix.md)): Compare characters *position by position* across all input strings using a vertical scan.
- **Palindromes** (["Longest Palindromic Substring"](longest-palindromic-substring.md)): Exploit reflectional symmetry around a *center*. A string of length $n$ has $2n - 1$ candidate centers ($n$ single characters and $n - 1$ adjacent gaps). Expanding around each center takes $O(n)$ time, yielding $O(n^2)$ time and $O(1)$ auxiliary space, which improves upon the $O(n^2)$ memory requirement of the two-dimensional dynamic programming formulation.
- **Word boundaries** (["Reverse Words In A String"](reverse-words-in-a-string.md)): Tokenize the string on whitespace delimiters, then reorder the resulting tokens with a two-pointer pass.

## Implementation Considerations

- **Immutability**: In managed languages such as Kotlin, Java, and Python, strings are immutable. Building an output string via repeated `+` concatenation copies the accumulated prefix on every step, degrading runtime to $O(n^2)$. Algorithms should accumulate characters in a mutable buffer (`StringBuilder`, `Vec<char>`, or a Python list) and materialize the final string once.
- **Integer representation of characters**: Characters occupy contiguous numeric ranges in ASCII (`'a'..'z'`, `'A'..'Z'`, `'0'..'9'`). Arithmetic offsets such as `c - 'a'` and `c - '0'` enable direct array indexing and zero-allocation digit extraction.
- **Delimiter splitting edge cases**: Standard `split` operations on repeated delimiters can produce empty string tokens. ["Reverse Words In A String"](reverse-words-in-a-string.md) filters out empty tokens, whereas ["Validate IP Address"](validate-ip-address.md) relies on empty segments to detect malformed consecutive delimiters.

## Complexity Overview

Single-pass counting and pattern-encoding algorithms run in $O(n)$ time with $O(1)$ space for fixed alphabets (`int[26]`) or $O(\Sigma)$ space for general maps. Algorithms that inspect every character across $n$ words of length $L$ require $O(n \cdot L)$ time. Center-expansion palindrome detection runs in $O(n^2)$ time and $O(1)$ auxiliary space, demonstrating a case where geometric structure yields lower memory usage than table-based dynamic programming.
