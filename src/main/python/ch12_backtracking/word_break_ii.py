from functools import lru_cache

def word_break(s: str, word_dict: list[str]) -> list[str]:
    """
    @param s:        input string
    @param word_dict: dictionary
    @return:         all valid segmentations
    """
    word_set = set(word_dict)

    @lru_cache(None)
    def solve(start: int) -> list[str]:
        if start == len(s):
            return [""]

        sentences = []

        for end in range(start + 1, len(s) + 1):
            word = s[start:end]
            if word in word_set:
                for suffix in solve(end):
                    sentences.append(word + ("" if not suffix else " " + suffix))

        return sentences

    return solve(0)
