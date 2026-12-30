"""Second transfer panel, kept separate from the components that taught the edits."""

import codecs
import io
from html.parser import HTMLParser
from itertools import groupby

from ambiguity_lab.rewrites import compose, rewrite

from .methods import CAP, DEPTH, WIDTH
from .transfer import plans
from .transfer import run as evaluate


def lines(seq):
    f = io.StringIO("a\na\nb\nb\n")
    for a in seq:
        if a == 0:
            result = repr(f.readline())
        elif a == 1:
            result = repr(f.read(1))
        else:
            f.seek(0)
            result = "-"
    return result


def shorten(seq):
    f = io.BytesIO(b"1234")
    for a in seq:
        if a == 0:
            result = repr(f.read(1))
        elif a == 1:
            f.truncate()
            result = "-"
        else:
            f.seek(0)
            result = "-"
    return result


def groups(seq):
    it = groupby("aaabbbcc")
    current = iter(())
    for a in seq:
        if a == 0:
            _, current = next(it, (None, iter(())))
            result = "-"
        elif a == 1:
            result = repr(next(current, None))
        else:
            result = repr(list(current))
    return result


def unicode_le(seq):
    decoder = codecs.getincrementaldecoder("utf-16-le")(errors="replace")
    for a in seq:
        result = decoder.decode((b"\x00", b"\xd8", b"\xdc")[a])
    return repr(result)


class Capture(HTMLParser):
    def handle_data(self, data):
        self.parts.append(data)


def markup(seq):
    parser = Capture()
    for a in seq:
        parser.parts = []
        parser.feed(("<", "a", ">")[a])
    return repr(parser.parts)


def constant(seq):
    return str(seq[-1] ** 2)


PANEL = {f.__name__: f for f in (lines, shorten, groups, unicode_le, markup, constant)}


def run(record, edits):
    policies = {k: v for k, v in plans(record).items() if not k.startswith("shuffle_")}
    prior = policies["transfer"]
    rules = [rewrite(r["lhs"], r["rhs"]) for r in edits["rules"]]
    policies["edits"] = compose(rules, WIDTH, DEPTH)
    policies["revised"] = compose(rules, WIDTH, DEPTH, prior)
    for i, group in enumerate(edits["controls"]):
        shuffled = [rewrite(a, b) for a, b in group]
        policies[f"sham_{i}"] = compose(shuffled, WIDTH, DEPTH, prior)
    extra = sum(CAP + n for n in edits["additional_queries"].values())
    return evaluate(record, components=PANEL, policies=policies, seed=9777, additional=extra)
