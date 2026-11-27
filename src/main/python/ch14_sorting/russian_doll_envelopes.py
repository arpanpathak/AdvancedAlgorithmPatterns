import bisect

def max_envelopes(envelopes: list[list[int]]) -> int:
    """
    @param envelopes: [width, height] pairs
    @return:          max number of nestable envelopes
    """
    envelopes.sort(key=lambda e: (e[0], -e[1]))    # width asc, height desc on ties

    tails = []

    for _, h in envelopes:
        i = bisect.bisect_left(tails, h)           # patience sorting
        if i == len(tails):
            tails.append(h)                        # extends the longest sequence
        else:
            tails[i] = h                           # replaces a tail

    return len(tails)
