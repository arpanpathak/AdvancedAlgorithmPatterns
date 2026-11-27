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
