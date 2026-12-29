import ast
from collections.abc import Iterator
import pathlib
from .models import Document, Chunk


def chunk_text(
    text: str,
    size: int,
    overlap: int,
    base_offset: int = 0,
) -> Iterator[dict[str, str | int]]:
    if size < 1 or size > 2000:
        raise ValueError(f"Error: Chunk size {size} is invalid")
    if overlap < 0 or overlap >= size:
        raise ValueError(f"Error: Overlap {overlap} is invalid")

    for i in range(0, len(text), size - overlap):
        content = text[i : i + size]
        last = i + len(content)
        yield {
            "content": content,
            "first_character_index": i + base_offset,
            "last_character_index": last + base_offset,
        }
        if last >= len(text):
            break


def _get_line_offsets(text: str) -> list[int]:
    lines = text.split("\n")
    offsets = [0]
    for idx in range(len(lines) - 1):
        offset = len(lines[idx]) + 1
        offsets.append(offset + offsets[-1])
    return offsets


def _byte_to_char_offset(line: str, byte_offset: int) -> int:
    encoded = line.encode("utf-8")
    encoded = encoded[:byte_offset]
    decoded = encoded.decode("utf-8")
    return len(decoded)


def chunk_python(
    text: str,
    size: int = 2000,
    overlap: int | None = None,
) -> Iterator[dict[str, str | int]]:
    if overlap is None:
        overlap = size // 10
    try:
        tree = ast.parse(text)
    except SyntaxError:
        yield from chunk_text(text, size, overlap)
        return

    offsets = _get_line_offsets(text)
    lines = text.split("\n")
    prev_end = 0
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.end_lineno is None or node.end_col_offset is None:
                continue
            if node.decorator_list:
                start_index = offsets[node.decorator_list[0].lineno - 1]
            else:
                start_index = offsets[node.lineno - 1] + _byte_to_char_offset(
                    lines[node.lineno - 1], node.col_offset
                )
            end_index = offsets[node.end_lineno - 1] + _byte_to_char_offset(
                lines[node.end_lineno - 1], node.end_col_offset
            )
            content = text[prev_end:start_index]
            if content.strip():
                yield from chunk_text(content, size, overlap, prev_end)
            node_content = text[start_index:end_index]
            yield from chunk_text(node_content, size, overlap, start_index)
            prev_end = end_index

    content = text[prev_end:]
    if content.strip():
        yield from chunk_text(content, size, overlap, prev_end)


def _is_heading(line: str) -> bool:
    count_space = 0
    for c in line:
        if c == " ":
            count_space += 1
        else:
            break
    if count_space > 3:
        return False
    hashes = 0
    for c in line[count_space:]:
        if c == "#":
            hashes += 1
        else:
            break
    if not 0 < hashes <= 6:
        return False

    next_idx = count_space + hashes
    return len(line) == next_idx or line[next_idx] in " \t\n"


def _get_fence(line: str) -> tuple[str, int, str] | None:
    if len(line) < 3:
        return None
    count = 0
    for c in line:
        if c == " ":
            count += 1
        else:
            break
    if count > 3 or len(line) == count:
        return None

    if line[count] not in "`~":
        return None

    char = line[count]
    count_chars = 0

    for c in line[count:]:
        if c == char:
            count_chars += 1
        else:
            break

    info = line[count + count_chars :].strip()
    if char == "`" and char in info:
        return None

    return (char, count_chars, info) if count_chars >= 3 else None


def _is_closing_fence(
    opening: tuple[str, int],
    candidate: tuple[str, int, str],
) -> bool:
    if opening[0] != candidate[0]:
        return False
    if opening[1] > candidate[1]:
        return False
    return candidate[2] == ""


def chunk_markdown(
    text: str,
    size: int = 2000,
    overlap: int | None = None,
) -> Iterator[dict[str, str | int]]:
    if overlap is None:
        overlap = size // 10
    lines = text.splitlines(keepends=True)
    start_index = 0
    fence = None
    offset = 0
    for line in lines:
        offset += len(line)
        if fence is not None:
            candidate = _get_fence(line)
            if candidate is not None and _is_closing_fence(fence, candidate):
                fence = None
            continue

        if _is_heading(line):
            end_index = offset - len(line)
            content = text[start_index:end_index]
            if content.strip():
                yield from chunk_text(content, size, overlap, start_index)
            start_index = end_index

        result = _get_fence(line)
        if result is not None:
            fence = (result[0], result[1])

    content = text[start_index:offset]
    if content.strip():
        yield from chunk_text(content, size, overlap, start_index)


def chunk_document(
    document: Document,
    size: int = 2000,
    overlap: int | None = None,
) -> Iterator[Chunk]:
    if overlap is None:
        overlap = size // 10

    file = pathlib.Path(document.file_path)
    chunkers = {".py": chunk_python, ".txt": chunk_text, ".md": chunk_markdown}
    chunker = chunkers.get(file.suffix)

    if chunker is None:
        raise ValueError(f"Invalid file {file}")

    for chunk in chunker(document.content, size, overlap):
        yield Chunk(file_path=document.file_path, **chunk)
