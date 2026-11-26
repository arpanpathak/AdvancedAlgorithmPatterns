# 9.18 Goat Latin

> **Source:** [`src/main/kotlin/string/GoatLatin.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/GoatLatin.kt)
> **Pattern:** word transform · **Core page**

## The Problem

Given a sentence of space-separated words, transform each word according to the following rules:

1. If the word begins with a vowel (`a`, `e`, `i`, `o`, `u`, case-insensitive), append `"ma"` to the end of the word.
2. If the word begins with a consonant, move the first letter to the end of the word and append `"ma"`.
3. Append `'a'` repeated `index + 1` times, where `index` is the 0-based position of the word in the sentence.

- Constraints: at most $150$ characters; English uppercase and lowercase letters separated by single spaces.

## Examples

```
Input:  sentence = "I speak Goat Latin"   -> Output: "Imaa peaksmaaa oatGmaaaa atinLmaaaaa"
```

<figure>
<img src="../figures/ch09_goat_latin.svg" alt="Goat Latin diagram"/>
</figure>

## Intuition: Indexed Split, Transform, and Join

A naive baseline builds the transformed sentence by repeatedly concatenating each converted word onto an immutable result string (`result = result + " " + transformed`). Because each concatenation copies the entire accumulated prefix, building $w$ words incurs $\Theta(w \cdot |O|)$ character copies where $|O|$ is the output length. In addition, checking only lowercase vowels (`"aeiou"`) misclassifies capitalized vowel-initial words such as `"I"` or `"Apple"`, moving their leading vowel to the end.

Because words are delimited by single spaces and each word's output depends solely on its own characters and its 0-based word index $i \in \{0, \dots, w - 1\}$, the sentence transformation decomposes into $w$ independent word morphisms:

$$
f_i(W_i) = \text{stem}(W_i) \mathbin{\Vert} \text{"ma"} \mathbin{\Vert} \text{'a'}^{i + 1}
$$

where $\text{stem}(W_i) = W_i$ if $W_i[0]$ is a vowel (case-insensitive) and $\text{stem}(W_i) = W_i[1..] \mathbin{\Vert} W_i[0]$ otherwise. The exact output length is $|S| + 2w + \frac{w(w + 1)}{2}$, so any algorithm requires $\Omega(|S| + w^2)$ time to write the result. Splitting the sentence on spaces and mapping each indexed word with an $O(1)$ vowel-set lookup achieves this output-sensitive lower bound:

```kotlin
return sentence.split(" ").mapIndexed { index, word ->
    if (word[0] in vowels) {
        word + "ma" + "a".repeat(index + 1)
    } else {
        word.substring(1) + word[0] + "ma" + "a".repeat(index + 1)
    }
}.joinToString(" ")
```

Because the 0-based word index directly determines the number of trailing `'a'` characters (`index + 1`), the transformation requires a single linear pass over the words with no auxiliary state.

<div class="callout keyidea">
<span class="label">Key idea</span>

Tokenizing on spaces decomposes Goat Latin conversion into $w$ independent indexed morphisms $f_i(W_i) = \text{stem}(W_i) \mathbin{\Vert} \text{"ma"} \mathbin{\Vert} \text{'a'}^{i+1}$. Using an $O(1)$ case-insensitive vowel set and joining once achieves optimal output-sensitive complexity $O(|S| + w^2)$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The vowel set must contain both lowercase and uppercase letters (`a, e, i, o, u, A, E, I, O, U`); omitting uppercase vowels misroutes words such as `"I"` into the consonant branch. For single-letter consonant words such as `"b"`, slicing `word.substring(1)` safely yields `""`, whereas indexing `word[1]` directly raises an out-of-bounds error.

</div>

The following table traces the indexed word transformations for `sentence = "I speak Goat Latin"`:

| `index` | `word` | `word[0]` class | `stem(word)` | Suffix (`"ma"` + `'a'` $\times (\text{index} + 1)$) | Transformed word |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `"I"` | Vowel (`'I'`) | `"I"` | `"maa"` | `"Imaa"` |
| `1` | `"speak"` | Consonant (`'s'`) | `"peaks"` | `"maaa"` | `"peaksmaaa"` |
| `2` | `"Goat"` | Consonant (`'G'`) | `"oatG"` | `"maaaa"` | `"oatGmaaaa"` |
| `3` | `"Latin"` | Consonant (`'L'`) | `"atinL"` | `"maaaaa"` | `"atinLmaaaaa"` |

## Approach 1: Indexed Word Transformation (Optimal)

```kotlin
class GoatLatin {
    /**
     * @param sentence input sentence
     * @return         goat-latin transform
     */
    fun toGoatLatin(sentence: String): String {
        val vowels = setOf('a', 'e', 'i', 'o', 'u', 'A', 'E', 'I', 'O', 'U')

        return sentence.split(" ").mapIndexed { index, word ->
            if (word[0] in vowels) {
                word + "ma" + "a".repeat(index + 1)
            } else {
                word.substring(1) + word[0] + "ma" + "a".repeat(index + 1)
            }
        }.joinToString(" ")
    }
}
```

```java
public class GoatLatin {
    private static final String VOWELS = "aeiouAEIOU";

    /**
     * @param sentence input sentence
     * @return         goat-latin transform
     */
    public String toGoatLatin(String sentence) {
        String[] words = sentence.split(" ");

        for (int i = 0; i < words.length; i++) {
            String w = words[i];

            if (VOWELS.indexOf(w.charAt(0)) >= 0) {
                words[i] = w + "ma";
            } else {
                words[i] = w.substring(1) + w.charAt(0) + "ma";
            }

            StringBuilder a = new StringBuilder();
            for (int j = 0; j <= i; j++) a.append('a');
            words[i] += a;
        }
        return String.join(" ", words);
    }
}
```

```cpp
#include <string>
#include <vector>
#include <sstream>

class GoatLatin {
public:
    /**
     * @param sentence input sentence
     * @return         goat-latin transform
     */
    std::string toGoatLatin(std::string sentence) {
        std::istringstream iss(sentence);
        std::vector<std::string> words;
        std::string word;
        while (iss >> word) words.push_back(word);

        auto isVowel = [](char c) {
            c = std::tolower(c);
            return c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u';
        };

        for (int i = 0; i < (int)words.size(); i++) {
            std::string w = words[i];
            if (!isVowel(w[0])) w = w.substr(1) + w[0];

            words[i] = w + "ma" + std::string(i + 1, 'a');
        }

        std::string result;
        for (int i = 0; i < (int)words.size(); i++) {
            if (i) result += ' ';
            result += words[i];
        }
        return result;
    }
};
```

```python
def to_goat_latin(sentence: str) -> str:
    """
    @param sentence: input sentence
    @return:         goat-latin transform
    """
    vowels = set("aeiouAEIOU")

    return " ".join(
        (word if word[0] in vowels else word[1:] + word[0]) + "ma" + "a" * (i + 1)
        for i, word in enumerate(sentence.split())
    )
```

```rust
impl Solution {
    /// @param sentence input sentence
    /// @return         goat-latin transform
    pub fn to_goat_latin(sentence: String) -> String {
        let is_vowel = |c: char| matches!(c.to_ascii_lowercase(), 'a' | 'e' | 'i' | 'o' | 'u');

        sentence
            .split_whitespace()
            .enumerate()
            .map(|(i, word)| {
                let mut chars = word.chars();
                let mut out = match chars.next() {
                    Some(first) if is_vowel(first) => word.to_string(),
                    Some(first) => format!("{}{}", chars.as_str(), first),
                    None => String::new(),
                };
                out.push_str("ma");
                out.push_str(&"a".repeat(i + 1));
                out
            })
            .collect::<Vec<_>>()
            .join(" ")
    }
}
```

## Dry Run

**Input:** `"I speak Goat Latin"`.

```
"I": vowel -> "I" + "ma" + "a" = "Imaa"
"speak": consonant -> "peaks" + "ma" + "aa" = "peaksmaaa"
"Goat": -> "oatG" + "ma" + "aaa" = "oatGmaaaa"
"Latin": -> "atinL" + "ma" + "aaaa" = "atinLmaaaaa"
Output: "Imaa peaksmaaa oatGmaaaa atinLmaaaaa" ✓
```

## Complexity

**Time.** Each character in the input and generated output is processed once. For an input of length $n$ containing $w$ words, the trailing `'a'` suffixes contribute $\sum_{i=1}^{w} i = O(w^2)$ characters, which is $O(n^2)$ in the worst case and $O(n)$ relative to output size:

$$
T(n) = O(n)
$$

**Space.** Proportional to the constructed output string:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Analysis question:** *Why does the trailing `'a'` count use the word index?* The specification requires appending `'a'` repeated `wordIndex + 1` times for the 0-based word index; iterating with an index eliminates the need for a separate counter variable.
