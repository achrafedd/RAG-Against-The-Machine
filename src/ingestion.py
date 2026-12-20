from collections.abc import Iterator
import pathlib
import sys


def ingest(directory: str) -> Iterator[dict[str, str]]:
    path = pathlib.Path(directory)
    ext = {".py", ".md", ".txt"}
    for file in path.rglob("*"):
        if file.is_file() and file.suffix in ext:
            try:
                yield {
                    "file_path": str(file),
                    "content": file.read_text(encoding="utf-8", errors="replace"),
                }
            except OSError as e:
                print(f"\033[33mSkipping {file}: \n{e}\033[0m", file=sys.stderr)
