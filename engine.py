"""Original WordRavel scoring and filtering functions for five-letter words."""


def get_pattern(clue, answer):
    result = []
    remaining = list(answer)

    for i, c in enumerate(clue):
        if c == answer[i]:
            result.append("g")
            remaining[i] = None
        else:
            result.append("b")

    for i, c in enumerate(clue):
        if result[i] != "g" and c in remaining:
            result[i] = "y"
            remaining.remove(c)

    return result


def find_solutions(clue, pattern, words):
    matches = []

    for word in words:
        if get_pattern(clue, word) == pattern:
            matches.append(word)

    return matches
