def is_isomorphic(s: str, t: str) -> bool:
    """
    @param s: first string
    @param t: second string
    @return:  true iff the strings have identical substitution patterns
    """

    def encode(x: str) -> str:
        first = {}
        parts = []

        for c in x:
            if c not in first:
                first[c] = len(first)      # first sighting gets a fresh code
            parts.append(str(first[c]))

        return " ".join(parts)

    return encode(s) == encode(t)
