def simplify_path(path: str) -> str:
    """
    @param path: absolute path
    @return:     canonical path
    """
    stack = []

    for token in path.split("/"):
        if token in ("", "."):
            continue
        if token == "..":
            if stack:
                stack.pop()
        else:
            stack.append(token)

    return "/" + "/".join(stack)
