"""Library-backed binary measurements on labelled, isolated generated values."""

import html
import json
import unicodedata
from collections import deque
from itertools import groupby
from pathlib import PurePosixPath
from xml.etree import ElementTree

from .tasks import Task, separated

SEED = 708217


def relation(tokens, transform, *, source=None):
    """One delimiter, with either side allowed to be empty. Inputs are token indices."""

    def render(field):
        return "".join(tokens[i] for i in field)

    def read(w):
        p = separated(w)
        return len(p) == 2 and transform(render(p[0])) == render(p[1])

    alphabet = source or [i for i in range(len(tokens)) if i != 2]

    def draw(rng, n):
        left = tuple(rng.choice(alphabet) for _ in range((n - 1) // 2))
        result = transform(render(left))
        right = []
        while result:
            # Match an entire encoded symbol before any shorter prefix.
            for i, t in sorted(enumerate(tokens), key=lambda pair: -len(pair[1])):
                if i != 2 and result.startswith(t):
                    right.append(i)
                    result = result[len(t) :]
                    break
            else:
                raise AssertionError("unrenderable reference")
        return left + (2,) + tuple(right)

    return Task(len(tokens), read, draw)


def xml_tags(w):
    pieces = separated(w)
    if len(pieces) != 2:
        return False
    left, right = ("".join("ab"[a] for a in part) for part in pieces)
    try:
        ElementTree.fromstring("<x" + left + "></x" + right + ">")
        return True
    except ElementTree.ParseError:
        return False


def two_views(w):
    parts = separated(w)
    if len(parts) != 3:
        return False
    a, b, c = ("".join("ab|AB"[i] for i in p) for p in parts)
    return a.swapcase() == b and "".join(reversed(a)) == c


def multi(x):
    return x + (2,) + tuple((3, 4, 2, 0, 1)[a] for a in x) + (2,) + x[::-1]


def reverse(text):
    d = deque()
    d.extendleft(text)
    return "".join(d)


def path(w):
    parts = separated(w)
    return len(parts) == 2 and PurePosixPath(*("ab|."[k] for k in parts[0])) == PurePosixPath(
        *("ab|."[k] for k in parts[1])
    )


def draw_path(rng, n):
    left = tuple(rng.choice((0, 1, 3)) for _ in range(n // 2 + 1))
    return left + (2,) + tuple(a for a in left if a != 3)


def parser(tokens, parse, build):
    def read(w):
        try:
            parse("".join(tokens[i] for i in w))
            return True
        except (ValueError, ElementTree.ParseError):
            return False

    return Task(len(tokens), read, build)


def layers(rng, n):
    left = tuple(rng.randrange(2) for _ in range((n - 1) // 2))
    return left + (4,) + tuple(k + 2 for k in left[::-1])


def software():
    def draw_pair(rng, n):
        x = tuple(rng.randrange(2) for _ in range((n - 1) // 2))
        return x + (2,) + x

    def draw_views(rng, n):
        return multi(tuple(rng.choice((0, 1, 3, 4)) for _ in range((n - 2) // 3)))

    return {
        "xml_names": Task(3, xml_tags, draw_pair),
        "xml_layers": parser(
            ("<a>", "<b>", "</a>", "</b>", "<x/>"), ElementTree.fromstring, layers
        ),
        "json": parser(("[", '{"v":', "]", "}", "1"), json.loads, layers),
        "html_escape": relation(("<", "&", "|", "&lt;", "&amp;"), html.escape, source=(0, 1)),
        "unicode_nfd": relation(
            ("á", "ö", "|", "a\u0301", "o\u0308"), lambda x: unicodedata.normalize("NFD", x)
        ),
        "deque": relation(("a", "b", "|"), reverse),
        "capitalise": relation(("a", "b", "|", "A", "B"), str.capitalize),
        "group_runs": relation(("a", "b", "|", "c"), lambda s: "".join(k for k, _ in groupby(s))),
        "relative_path": Task(4, path, draw_path),
        "two_views": Task(5, two_views, draw_views, tuple(multi((a,)) for a in (0, 1, 3, 4))),
        "identifier": Task(
            6,
            lambda w: "".join("ab1_-."[a] for a in w).isidentifier(),
            lambda rng, n: (rng.choice((0, 1, 3)),) + tuple(rng.randrange(4) for _ in range(n - 1)),
        ),
        "integer": parser(
            ("0", "1", "-", "+", "_"),
            int,
            lambda rng, n: (
                (rng.choice((0, 1, 2, 3)),) + tuple(rng.randrange(2) for _ in range(n - 1))
            ),
        ),
    }
