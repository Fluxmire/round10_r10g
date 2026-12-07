"""`-x ** 2` is a SyntaxError in JavaScript (a unary operator may not sit directly on the left of `**`); models write it
from the habit of mathematics. `parenthesized` rewrites it as `-(x ** 2)`, which is what was meant, so the mistake does
not cost a repair call. Only code outside strings and comments is looked at, only a sign that is unary is touched, and on
anything it cannot read safely the source is returned as it was, so valid code never changes."""
from __future__ import annotations

_WORDS = ("return", "typeof", "case", "yield", "void", "in", "of", "else", "do", "delete", "await", "throw")
_OPEN = {")": "(", "]": "["}
_CLOSE = {"(": ")", "[": "]"}


def _code_mask(text: str) -> list[bool]:
    """True where a character is code (not inside a string, a template literal or a comment)."""
    mask = [True] * len(text)
    i, n = 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if two == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
        elif two == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
        elif text[i] in "'\"`":
            quote, j = text[i], i + 1
            while j < n and text[j] != quote:
                j += 2 if text[j] == "\\" else 1
            j = min(n, j + 1)
        else:
            i += 1
            continue
        for k in range(i, j):
            mask[k] = False
        i = j
    return mask


def _word(ch: str) -> bool:
    return ch.isalnum() or ch in "_$"


def _operand_start(text: str, end: int) -> int | None:
    """Start of the postfix expression that ends just before `end` (a number, a name, a member / call / index chain or a
    parenthesized group), or None."""
    i = end
    while i > 0 and text[i - 1] in " \t":
        i -= 1
    if i == 0:
        return None
    seen = False
    while i > 0:
        ch = text[i - 1]
        if ch in _OPEN:
            depth, j = 0, i - 1
            while j >= 0:
                if text[j] in ")]":
                    depth += 1
                elif text[j] in "([":
                    depth -= 1
                    if depth == 0:
                        break
                j -= 1
            if j < 0 or text[j] != _OPEN[ch]:
                return None
            i, seen = j, True
        elif _word(ch):
            while i > 0 and _word(text[i - 1]):
                i -= 1
            seen = True
            if i > 0 and text[i - 1] == ".":
                i -= 1
                if i == 0 or not (_word(text[i - 1]) or text[i - 1] in ")]"):
                    return None
                continue
            break
        else:
            break
    return i if seen else None


def _operand_end(text: str, start: int) -> int | None:
    """End of the exponent that starts at `start`: optional signs, then a postfix expression, then any further `** ...`."""
    i, n = start, len(text)
    while True:
        while i < n and text[i] in " \t":
            i += 1
        while i < n and text[i] in "-+!~":
            i += 1
            while i < n and text[i] in " \t":
                i += 1
        begin = i
        if i < n and text[i] == "(":
            pass
        else:
            while i < n and (_word(text[i]) or (text[i] == "." and i + 1 < n and _word(text[i + 1]))):
                i += 1
            if i == begin:
                return None
        while i < n and text[i] in "([":
            depth, j = 0, i
            while j < n:
                if text[j] in "([":
                    depth += 1
                elif text[j] in ")]":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            if j >= n or text[j] != _CLOSE[text[i]]:
                return None
            i = j + 1
            while i < n and text[i] == "." and i + 1 < n and _word(text[i + 1]):
                i += 1
                while i < n and _word(text[i]):
                    i += 1
        j = i
        while j < n and text[j] in " \t":
            j += 1
        if text[j:j + 2] == "**" and text[j + 2:j + 3] != "=":
            i = j + 2
            continue
        return i


def _unary_sign(text: str, mask: list[bool], operand: int) -> int | None:
    """Index of a unary + or - that sits directly before the operand, or None."""
    u = operand - 1
    while u >= 0 and text[u] in " \t":
        u -= 1
    if u < 0 or text[u] not in "+-" or not mask[u]:
        return None
    if u > 0 and text[u - 1] == text[u]:
        return None  # ++ or --
    p = u - 1
    while p >= 0 and text[p] in " \t\r\n":
        p -= 1
    if p < 0:
        return u
    if not mask[p]:
        return None  # after a string or a comment: leave it alone
    ch = text[p]
    if _word(ch):
        q = p
        while q > 0 and _word(text[q - 1]):
            q -= 1
        return u if text[q:p + 1] in _WORDS else None
    return u if ch in "(,=:?[{;!&|*/%<>+-~^" else None


def parenthesized(source: str) -> str:
    try:
        text = source
        for _ in range(200):
            mask = _code_mask(text)
            at = len(text)
            done = True
            while True:
                at = text.rfind("**", 0, at)
                if at < 0:
                    break
                if not mask[at] or text[at + 2:at + 3] == "=" or (at > 0 and text[at - 1] == "*") or text[at + 2:at + 3] == "*":
                    continue
                left = _operand_start(text, at)
                if left is None:
                    continue
                sign = _unary_sign(text, mask, left)
                if sign is None:
                    continue
                end = _operand_end(text, at + 2)
                if end is None:
                    continue
                text = text[:sign + 1] + "(" + text[left:end] + ")" + text[end:]
                done = False
                break
            if done:
                return text
        return source
    except Exception:  # noqa: BLE001  this only adds parentheses; it must never cost a module
        return source
