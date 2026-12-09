"""Command-line argument parsing: .torrent files and magnet links."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass(frozen=True)
class AddRequest:
    kind: Literal["file", "magnet", "link"]  # "link" — http(s), только изнутри программы
    value: str


def parse_args(argv: list[str]) -> list[AddRequest]:
    requests: list[AddRequest] = []
    for arg in argv[1:]:
        if arg.lower().startswith("magnet:?"):
            requests.append(AddRequest("magnet", arg))
        elif arg.lower().endswith(".torrent") and Path(arg).is_file():
            requests.append(AddRequest("file", arg))
    return requests
