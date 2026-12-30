"""Pinned public data. Keep inputs outside version control. No downloaded code."""

import argparse
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from zipfile import ZipFile

from research.round3.sources import check_file, fetch, validate

URL = "https://archive.ics.uci.edu/static/public/81/pen+based+recognition+of+handwritten+digits.zip"
SHA = "1e02bea023613c2b11c9492f6f34caf975420455934f3527d270cee9a1f03b64"


def download(folder):
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / "pen.zip"
    if not path.exists():
        with NamedTemporaryFile() as tmp:
            with urlopen(URL, timeout=60) as source:
                tmp.write(source.read(4000000))
            tmp.flush()
            check_file(Path(tmp.name), SHA)
            with path.open("xb") as output:
                output.write(Path(tmp.name).read_bytes())
    check_file(path, SHA)
    fetch(folder, "motion")


def pen(folder):
    import numpy as np

    check_file(folder / "pen.zip", SHA)
    data = []
    with ZipFile(folder / "pen.zip") as archive:
        for ext, n in [("tra", 7494), ("tes", 3498)]:
            with archive.open("pendigits." + ext) as stream:
                table = np.loadtxt(stream, delimiter=",", dtype=int)
            if (
                table.shape != (n, 17)
                or set(table[:, -1]) != set(range(10))
                or table.min() < 0
                or table.max() > 100
            ):
                raise ValueError("unexpected digit archive")
            data.append((table[:, :-1], table[:, -1]))
    return [f"{d}{i}" for i in range(8) for d in "xy"], data


def motion(folder, *, training_groups=False):
    import numpy as np

    from research.round3.motion import read

    with ZipFile(validate(folder, "har.zip")) as wrapper:
        source = BytesIO(wrapper.read("UCI HAR Dataset.zip"))
    with ZipFile(source) as archive:
        raw = [read(archive, s) for s in ("train", "test")]
    if set(raw[0][1]) & set(raw[1][1]):
        raise ValueError("shared subjects")
    data = []
    for y, _, values in raw:
        x = np.column_stack(
            [values["total_acc"][1][:, [0, 4, 8]], values["body_gyro"][1][:, [1, 5, 9]]]
        )
        data.append((x, y))
    fields = ["ax", "ay", "az", "gx", "gy", "gz"]
    return (fields, data, raw[0][1]) if training_groups else (fields, data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    download(parser.parse_args().folder)
