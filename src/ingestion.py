from collections.abc import Iterator
from .models import Document
import pathlib
import sys


def ingest(directory: str) -> Iterator[Document]:
    path = pathlib.Path(directory)
    ext = {".py", ".md", ".txt"}
    for file in path.rglob("*"):
        if not file.is_file() or file.suffix not in ext:
            continue

        try:
            content = file.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"\033[33mSkipping {file}: \n{e}\033[0m", file=sys.stderr)
            continue

        yield Document(
            file_path=str(file),
            content=content,
        )
