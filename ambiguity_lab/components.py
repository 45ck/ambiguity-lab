"""Local replay adapters for discovery experiments. Each query starts from scratch."""

import codecs
import io
import sqlite3
import tempfile
from contextlib import closing


def reader(word):
    with tempfile.TemporaryFile() as f:
        f.write(b"aaaa")
        f.seek(0)
        for k in word:
            if k == 0:
                reply = repr(f.read(1))
            elif k == 1:
                f.seek(0)
                reply = "-"
            else:
                f.seek(1, 1)
                reply = "-"
        return reply


def inspector(word):
    with tempfile.TemporaryFile() as f:
        f.write(b"aaaa")
        for k in word:
            reply = "-"
            if k == 0:
                f.seek(0)
            elif k == 1:
                f.seek(1, 1)
            else:
                pos = f.tell()
                reply = repr(f.read(1))
                f.seek(pos)
        return reply


def newline(word):
    decoder = io.IncrementalNewlineDecoder(None, translate=True)
    for k in word:
        reply = decoder.decode(("\r", "\n", "x")[k])
    return repr(reply)


def signature(word):
    decoder = codecs.getincrementaldecoder("utf-8-sig")(errors="replace")
    for k in word:
        reply = decoder.decode((b"\xef", b"\xbb", b"\xbf")[k])
    return repr(reply)


def transaction(word):
    with closing(sqlite3.connect(":memory:", isolation_level="DEFERRED")) as db:
        db.execute("CREATE TABLE items (id INTEGER PRIMARY KEY)")
        for k in word:
            reply = "-"
            if k == 0:
                db.execute("INSERT OR IGNORE INTO items VALUES (1)")
            elif k == 1:
                db.rollback()
            else:
                reply = str(db.execute("SELECT COUNT(*) FROM items").fetchone()[0])
        return reply


def cursor(word):
    with closing(sqlite3.connect(":memory:")) as db:
        c = db.cursor()
        for k in word:
            if k == 0:
                c.execute("VALUES (1), (1), (1), (1)")
                reply = "-"
            elif k == 1:
                reply = repr(c.fetchone())
            else:
                reply = repr(c.fetchmany(2))
        return reply


def stateless(word):
    return "abc"[word[-1]].upper()


COMPONENTS = {
    f.__name__: f for f in (reader, inspector, newline, signature, transaction, cursor, stateless)
}
