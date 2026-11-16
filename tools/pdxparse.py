import re
TOK = re.compile(r'#[^\n]*|"(?:[^"\\\n]|\\.)*"|[{}=]|[<>]=?|[^\s{}=#"<>]+')


def tokens(text):
    for m in TOK.finditer(text):
        t = m.group(0)
        if t[0] == '#':
            continue
        yield m.start(), m.end(), t


def blocks(text):
    """yield (path_tuple, block_id, key, value) scalars with unique id of the innermost block."""
    toks = list(tokens(text))
    stack = []
    ids = [0]
    nid = 0
    i = 0
    n = len(toks)
    while i < n:
        t = toks[i][2]
        if t == '}':
            if stack:
                stack.pop()
                ids.pop()
            i += 1
            continue
        if t == '{':
            nid += 1
            stack.append('')
            ids.append(nid)
            i += 1
            continue
        if i + 2 < n and toks[i + 1][2] == '=':
            v = toks[i + 2][2]
            if v == '{':
                nid += 1
                stack.append(t.lower())
                ids.append(nid)
                i += 3
                continue
            yield tuple(stack), ids[-1], t, v
            i += 3
            continue
        i += 1


def walk(text):
    """yield (path_tuple, key, value, start, end) for scalar assignments"""
    toks = list(tokens(text))
    stack = []
    i = 0
    n = len(toks)
    while i < n:
        s, e, t = toks[i]
        if t == '}':
            if stack:
                stack.pop()
            i += 1
            continue
        if t == '{':
            stack.append('')
            i += 1
            continue
        if i + 2 < n and toks[i + 1][2] == '=':
            v = toks[i + 2]
            if v[2] == '{':
                stack.append(t.lower())
                i += 3
                continue
            yield tuple(stack), t, v[2], v[0], v[1]
            i += 3
            continue
        i += 1
