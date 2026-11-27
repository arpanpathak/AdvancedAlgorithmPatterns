from collections import defaultdict, deque

def num_matching_subseq(s: str, words: list[str]) -> int:
    """
    @param s:     the string to match against
    @param words: candidate words
    @return:      number of words that are subsequences of s
    """
    waiting = defaultdict(list)                # char -> list of (word_idx, char_idx)

    for wi, w in enumerate(words):             # bucket by first character
        if w:
            waiting[w[0]].append((wi, 0))

    count = 0

    for c in s:
        bucket = waiting[c]                    # words waiting for this char
        waiting[c] = []

        for wi, ci in bucket:
            next_idx = ci + 1
            if next_idx == len(words[wi]):
                count += 1                     # word fully matched
            else:
                waiting[words[wi][next_idx]].append((wi, next_idx))

    return count
