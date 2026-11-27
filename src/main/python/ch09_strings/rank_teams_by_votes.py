def rank_teams(votes: list[str]) -> str:
    """
    @param votes: ranked votes
    @return:      final team order
    """
    n = len(votes[0])
    counts = {ch: [0] * n for ch in set("".join(votes))}

    for vote in votes:
        for i, ch in enumerate(vote):
            counts[ch][i] += 1

    return "".join(sorted(counts, key=lambda ch: ([-c for c in counts[ch]], ch)))
