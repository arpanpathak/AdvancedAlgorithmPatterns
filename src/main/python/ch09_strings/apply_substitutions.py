from collections import deque, defaultdict

def apply_substitutions(replacements, text):
    value = {k: v for k, v in replacements}
    adj = defaultdict(list)
    indeg = defaultdict(int)

    def deps(s):
        out = []
        i = 0

        while i + 2 < len(s):
            if s[i] == '%' and s[i + 2] == '%':
                out.append(s[i + 1]); i += 3
            else:
                i += 1

        return out

    for k, v in replacements:
        for d in deps(v):
            adj[d].append(k)
            indeg[k] += 1

    q = deque(k for k, v in replacements if indeg[k] == 0)

    while q:
        node = q.popleft()

        for d in deps(value[node]):
            value[node] = value[node].replace(f"%{d}%", value.get(d, f"%{d}%"))
        for dep in adj[node]:
            indeg[dep] -= 1
            if indeg[dep] == 0:
                q.append(dep)

    out, i = [], 0

    while i < len(text):
        if i + 2 < len(text) and text[i] == '%' and text[i + 2] == '%':
            out.append(value.get(text[i + 1], f"%{text[i + 1]}%")); i += 3
        else:
            out.append(text[i]); i += 1

    return "".join(out)
