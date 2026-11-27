from collections import deque

def ladder_length(begin_word: str, end_word: str, word_list: list[str]) -> int:
    """
    @param begin_word: starting word of the chain
    @param end_word:   target word
    @param word_list:  dictionary of allowed intermediate words
    @return:           shortest chain length (words in the sequence), 0 if impossible
    """
    word_set = set(word_list)
    if end_word not in word_set:
        return 0

    queue = deque([(begin_word, 1)])          # state = (word, level)

    while queue:
        word, level = queue.popleft()

        for i in range(len(word)):
            for c in "abcdefghijklmnopqrstuvwxyz":
                next_word = word[:i] + c + word[i + 1:]
                if next_word == end_word:
                    return level + 1
                if next_word in word_set:
                    word_set.remove(next_word)  # visited == removed
                    queue.append((next_word, level + 1))

    return 0
