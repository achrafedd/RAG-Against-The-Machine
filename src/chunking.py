import ast
from collections.abc import Iterator


def chunk_text(
    text: str,
    size: int,
    overlap: int,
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
            "first_character_index": i,
            "last_character_index": last,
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


def chunk_python(text: str) -> Iterator[dict[str, str | int]]:
    tree = ast.parse(text)
    offsets = _get_line_offsets(text)
    lines = text.split("\n")
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            # if node.lineno is None or node.col_offset is None:
            #    continue
            if node.end_lineno is None or node.end_col_offset is None:
                continue
            start_index = offsets[node.lineno - 1] + _byte_to_char_offset(
                lines[node.lineno - 1], node.col_offset
            )
            end_index = offsets[node.end_lineno - 1] + _byte_to_char_offset(
                lines[node.end_lineno - 1], node.end_col_offset
            )

            yield {
                "content": text[start_index:end_index],
                "first_character_index": start_index,
                "last_character_index": end_index,
            }
