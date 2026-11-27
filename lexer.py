from errors import EzyError


KEYWORDS = {
    "say", "ask", "let", "be", "change", "to",
    "if", "otherwise", "repeat", "times", "while",
    "make", "with", "give", "back",
    "and", "or", "not",
    "is", "bigger", "smaller", "greater", "less", "than", "at", "least", "most",
    "text", "number", "length", "of",
    "yes", "no", "true", "false",
}

SYMBOLS = {"+", "-", "*", "/", "(", ")", ","}


class Token:
    def __init__(self, kind, value, line, col):
        self.kind = kind
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self):
        return f"Token({self.kind}, {self.value!r}, line={self.line})"


def tokenize(source):
    """Turn an Ezy program (a string) into a list of Token objects."""
    tokens = []
    indent_stack = [0]            
    source = source.lstrip("﻿")
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    lines = source.split("\n")

    for line_no, raw_line in enumerate(lines, start=1):
        col = 0
        i = 0
        while i < len(raw_line) and raw_line[i] in " \t":
            if raw_line[i] == "\t":
                col += 8 - (col % 8)
            else:
                col += 1
            i += 1

        rest = raw_line[i:]
        if rest == "" or rest.startswith("#"):
            continue

        if col > indent_stack[-1]:
            indent_stack.append(col)
            tokens.append(Token("INDENT", None, line_no, 1))
        else:
            while col < indent_stack[-1]:
                indent_stack.pop()
                tokens.append(Token("DEDENT", None, line_no, 1))
            if col != indent_stack[-1]:
                raise EzyError(
                    "The spacing at the start of this line doesn't line up "
                    "with any block above it.",
                    line_no,
                    hint="Make sure indented lines use a consistent amount of "
                         "spacing. Try lining this line up with the ones around it.",
                )

        _tokenize_line(rest, line_no, i + 1, tokens)

        tokens.append(Token("NEWLINE", None, line_no, len(raw_line) + 1))
    while len(indent_stack) > 1:
        indent_stack.pop()
        tokens.append(Token("DEDENT", None, len(lines), 1))

    tokens.append(Token("EOF", None, len(lines) + 1, 1))
    return tokens


def _tokenize_line(text, line_no, start_col, tokens):
    """Scan one line of code (indentation already removed) into tokens."""
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        col = start_col + i

        if ch in " \t":
            i += 1
            continue

        if ch == "#":
            break

        if ch == '"':
            value, length = _read_string(text, i, line_no)
            tokens.append(Token("STRING", value, line_no, col))
            i += length
            continue

        if ch.isdigit() or (ch == "." and i + 1 < n and text[i + 1].isdigit()):
            value, length = _read_number(text, i, line_no)
            tokens.append(Token("NUMBER", value, line_no, col))
            i += length
            continue

        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            word = text[i:j]
            if word in KEYWORDS:
                tokens.append(Token("KEYWORD", word, line_no, col))
            else:
                tokens.append(Token("NAME", word, line_no, col))
            i = j
            continue

        if ch in SYMBOLS:
            tokens.append(Token("OP", ch, line_no, col))
            i += 1
            continue

        raise EzyError(
            f"I found a character I don't understand: '{ch}'.",
            line_no,
            hint="Ezy uses words like 'say' and 'if', and the symbols + - * / "
                 "( ) and commas. Did you mean something else?",
        )


def _read_string(text, start, line_no):
    """Read a "double quoted" string starting at index `start`."""
    i = start + 1
    chars = []
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            nxt = text[i + 1]
            chars.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(nxt, nxt))
            i += 2
            continue
        if ch == '"':
            return "".join(chars), (i - start + 1)
        chars.append(ch)
        i += 1

    raise EzyError(
        "This piece of text is missing its closing quote mark.",
        line_no,
        hint='Every piece of text needs quotes on both ends, like "hello".',
    )


def _read_number(text, start, line_no):
    """Read an integer or decimal number starting at index `start`."""
    i = start
    seen_dot = False
    while i < len(text) and (text[i].isdigit() or text[i] == "."):
        if text[i] == ".":
            if seen_dot:
                break          # a second dot ends the number
            seen_dot = True
        i += 1
    raw = text[start:i]
    value = float(raw) if seen_dot else int(raw)
    return value, (i - start)
