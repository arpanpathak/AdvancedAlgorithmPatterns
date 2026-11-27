def detect_capital_use(word: str) -> bool:
    """
    @param word: input word
    @return:     true iff capitalization is correct
    """
    caps = sum(1 for ch in word if ch.isupper())

    return caps == len(word) or caps == 0 or (caps == 1 and word[0].isupper())
