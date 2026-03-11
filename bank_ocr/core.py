"""Bank OCR kata implementation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


OCR_ROW_WIDTH = 27
GLYPH_WIDTH = 3
ACCOUNT_DIGIT_COUNT = OCR_ROW_WIDTH // GLYPH_WIDTH
OCR_ENTRY_LINE_COUNT = 4
OCR_CONTENT_LINE_COUNT = 3

UNKNOWN_DIGIT = "?"
STATUS_OK = "OK"
STATUS_ERR = "ERR"
STATUS_ILL = "ILL"
STATUS_AMB = "AMB"

SPACE_CHAR = " "
PIPE_CHAR = "|"
UNDERSCORE_CHAR = "_"

DIGIT_TO_GLYPH = {
    "0": " _ " "| |" "|_|",
    "1": "   " "  |" "  |",
    "2": " _ " " _|" "|_ ",
    "3": " _ " " _|" " _|",
    "4": "   " "|_|" "  |",
    "5": " _ " "|_ " " _|",
    "6": " _ " "|_ " "|_|",
    "7": " _ " "  |" "  |",
    "8": " _ " "|_|" "|_|",
    "9": " _ " "|_|" " _|",
}

GLYPH_TO_DIGIT = {glyph: digit for digit, glyph in DIGIT_TO_GLYPH.items()}
STROKE_CHARS = {PIPE_CHAR, UNDERSCORE_CHAR}


@dataclass(frozen=True)
class AccountResult:
    account_text: str
    status: str | None = None
    candidates: list[str] | None = None


def _normalize_newlines(text: str) -> list[str]:
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def _trim_terminal_empty_line(lines: list[str]) -> list[str]:
    if lines and lines[-1] == "":
        return lines[:-1]
    return lines


def split_entries(ocr_text: str) -> list[list[str]]:
    all_lines = _trim_terminal_empty_line(_normalize_newlines(ocr_text))
    if len(all_lines) % OCR_ENTRY_LINE_COUNT != 0:
        raise ValueError("OCR input must contain complete 4-line entries")
    return [
        all_lines[idx : idx + OCR_ENTRY_LINE_COUNT]
        for idx in range(0, len(all_lines), OCR_ENTRY_LINE_COUNT)
    ]


def _validate_entry_shape(entry_lines: list[str]) -> None:
    if len(entry_lines) != OCR_ENTRY_LINE_COUNT:
        raise ValueError("Each OCR entry must have 4 lines")
    row1, row2, row3, row4 = entry_lines
    if row4.strip():
        raise ValueError("Fourth OCR line must be blank")
    if any(len(row) != OCR_ROW_WIDTH for row in (row1, row2, row3)):
        raise ValueError("Each OCR text row must be exactly 27 characters")


def _extract_digit_glyphs(entry_lines: list[str]) -> list[str]:
    _validate_entry_shape(entry_lines)
    row1, row2, row3 = entry_lines[:OCR_CONTENT_LINE_COUNT]
    glyphs: list[str] = []
    for offset in range(0, OCR_ROW_WIDTH, GLYPH_WIDTH):
        glyph = (
            row1[offset : offset + GLYPH_WIDTH]
            + row2[offset : offset + GLYPH_WIDTH]
            + row3[offset : offset + GLYPH_WIDTH]
        )
        glyphs.append(glyph)
    return glyphs


def decode_glyph(glyph: str) -> str:
    return GLYPH_TO_DIGIT.get(glyph, UNKNOWN_DIGIT)


def decode_entry(entry_lines: list[str]) -> tuple[str, list[str]]:
    glyphs = _extract_digit_glyphs(entry_lines)
    return "".join(decode_glyph(g) for g in glyphs), glyphs


def _checksum_total(account: str) -> int:
    return sum((index + 1) * int(digit) for index, digit in enumerate(reversed(account)))


def checksum_valid(account: str) -> bool:
    if len(account) != ACCOUNT_DIGIT_COUNT or not account.isdigit():
        return False
    return _checksum_total(account) % 11 == 0


def classify_account(account: str) -> str:
    if UNKNOWN_DIGIT in account:
        return STATUS_ILL
    if checksum_valid(account):
        return STATUS_OK
    return STATUS_ERR


def _single_stroke_mutations(glyph: str) -> set[str]:
    mutations: set[str] = set()
    for index, char in enumerate(glyph):
        if char == SPACE_CHAR:
            for stroke in STROKE_CHARS:
                mutated = glyph[:index] + stroke + glyph[index + 1 :]
                mutations.add(mutated)
        elif char in STROKE_CHARS:
            mutated = glyph[:index] + SPACE_CHAR + glyph[index + 1 :]
            mutations.add(mutated)
    return mutations


def _decode_glyph_sequence(glyphs: list[str]) -> str:
    return "".join(decode_glyph(glyph) for glyph in glyphs)


def generate_repair_candidates(glyphs: list[str]) -> set[str]:
    candidates: set[str] = set()
    for glyph_index, glyph in enumerate(glyphs):
        for mutated in _single_stroke_mutations(glyph):
            new_glyphs = list(glyphs)
            new_glyphs[glyph_index] = mutated
            account = _decode_glyph_sequence(new_glyphs)
            if UNKNOWN_DIGIT not in account and checksum_valid(account):
                candidates.add(account)
    return candidates


def resolve_account(entry_lines: list[str]) -> AccountResult:
    account_text, glyphs = decode_entry(entry_lines)
    status = classify_account(account_text)
    candidates = sorted(generate_repair_candidates(glyphs))
    if status == STATUS_OK:
        if candidates:
            return AccountResult(account_text=account_text, status=STATUS_AMB, candidates=candidates)
        return AccountResult(account_text=account_text, status=None, candidates=None)

    if len(candidates) == 1:
        return AccountResult(account_text=candidates[0], status=None, candidates=None)
    if len(candidates) > 1:
        return AccountResult(account_text=account_text, status=STATUS_AMB, candidates=candidates)
    if status == STATUS_ILL:
        return AccountResult(account_text=account_text, status=STATUS_ILL, candidates=None)
    return AccountResult(account_text=account_text, status=STATUS_ERR, candidates=None)


def format_result(result: AccountResult) -> str:
    if result.status is None:
        return result.account_text
    if result.status == STATUS_AMB:
        return f"{result.account_text} {STATUS_AMB} {result.candidates}"
    return f"{result.account_text} {result.status}"


def process_entries(entries: Iterable[list[str]]) -> list[AccountResult]:
    return [resolve_account(entry) for entry in entries]


def process_text(ocr_text: str) -> list[str]:
    entries = split_entries(ocr_text)
    results = process_entries(entries)
    return [format_result(result) for result in results]


def process_file(input_path: str, output_path: str) -> None:
    with open(input_path, "r", encoding="utf-8") as in_file:
        rows = process_text(in_file.read())
    with open(output_path, "w", encoding="utf-8", newline="\n") as out_file:
        out_file.write("\n".join(rows))
        out_file.write("\n")
