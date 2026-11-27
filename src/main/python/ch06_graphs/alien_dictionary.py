def alien_order(words: list[str]) -> str:
    """
    @param words: words sorted by the alien alphabet
    @return:      a valid letter order, or "" if inconsistent
    """
    graph = {c: set() for w in words for c in w}
    state = {c: 0 for w in words for c in w}      # 0 not, 1 visiting, 2 done

    for a, b in zip(words, words[1:]):
        if a.startswith(b) and len(a) > len(b):
            return ""                              # prefix contradiction
        for ca, cb in zip(a, b):
            if ca != cb:
                graph[ca].add(cb)                  # ca before cb
                break

    result = []

    def dfs(node: str) -> bool:
        if state[node] == 1:
            return False                           # cycle
        if state[node] == 2:
            return True
        state[node] = 1

        for nxt in graph[node]:
            if not dfs(nxt):
                return False
        state[node] = 2
        result.append(node)                        # post-order
        return True

    for c in list(state):
        if state[c] == 0 and not dfs(c):
            return ""

    return "".join(reversed(result))               # reverse the post-order
