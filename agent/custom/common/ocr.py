"""OCR helper utilities shared by custom recognitions."""
from __future__ import annotations

from typing import Iterable, TypeVar

T = TypeVar("T")


def sort_ocr_results_by_position(ocr_results: Iterable[T], row_height_threshold: int = 20) -> list[T]:
    rows: dict[int, list[T]] = {}
    for result in ocr_results:
        box = getattr(result, "box")
        y = int(box[1])
        assigned_row: int | None = None
        for row_y in rows:
            if abs(y - row_y) < row_height_threshold:
                assigned_row = row_y
                break
        if assigned_row is None:
            rows[y] = [result]
        else:
            rows[assigned_row].append(result)
    sorted_results: list[T] = []
    for row_y in sorted(rows):
        sorted_results.extend(sorted(rows[row_y], key=lambda item: getattr(item, "box")[0]))
    return sorted_results


def join_ocr_text(ocr_results: Iterable[object]) -> str:
    return "".join(str(getattr(result, "text", "")) for result in sort_ocr_results_by_position(ocr_results) if getattr(result, "text", ""))
