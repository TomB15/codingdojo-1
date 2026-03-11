"""Bank OCR kata implementation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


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
STROKE_CHARS = {"|", "_"}


@dataclass(frozen=True)
class AccountResult:
    account_text: str
    status: str | None = None
    candidates: list[str] | None = None


def _normalize_newlines(text: str) -> list[str]:
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def split_entries(ocr_text: str) -> list[list[str]]:
    lines = _normalize_newlines(ocr_text)
    if lines and lines[-1] == "":
        lines = lines[:-1]
    if len(lines) % 4 != 0:
        raise ValueError("OCR input must contain complete 4-line entries")
    entries: list[list[str]] = []
    for i in range(0, len(lines), 4):
        entry = lines[i : i + 4]
        if len(entry) != 4:
            raise ValueError("Incomplete OCR entry")
        entries.append(entry)
    return entries


def _glyphs_from_entry(entry_lines: list[str]) -> list[str]:
    if len(entry_lines) != 4:
        raise ValueError("Each OCR entry must have 4 lines")
    row1, row2, row3, row4 = entry_lines
    if row4.strip():
        raise ValueError("Fourth OCR line must be blank")
    if len(row1) != 27 or len(row2) != 27 or len(row3) != 27:
        raise ValueError("Each OCR text row must be exactly 27 characters")
    glyphs: list[str] = []
    for i in range(0, 27, 3):
        glyphs.append(row1[i : i + 3] + row2[i : i + 3] + row3[i : i + 3])
    return glyphs


def decode_glyph(glyph: str) -> str:
    return GLYPH_TO_DIGIT.get(glyph, "?")


def decode_entry(entry_lines: list[str]) -> tuple[str, list[str]]:
    glyphs = _glyphs_from_entry(entry_lines)
    return "".join(decode_glyph(g) for g in glyphs), glyphs


def checksum_valid(account: str) -> bool:
    if len(account) != 9 or not account.isdigit():
        return False
    total = sum((idx + 1) * int(d) for idx, d in enumerate(reversed(account)))
    return total % 11 == 0


def classify_account(account: str) -> str:
    if "?" in account:
        return "ILL"
    if checksum_valid(account):
        return "OK"
    return "ERR"


def _single_stroke_mutations(glyph: str) -> set[str]:
    mutations: set[str] = set()
    for i, char in enumerate(glyph):
        if char == " ":
            for stroke in STROKE_CHARS:
                mutated = glyph[:i] + stroke + glyph[i + 1 :]
                mutations.add(mutated)
        elif char in STROKE_CHARS:
            mutated = glyph[:i] + " " + glyph[i + 1 :]
            mutations.add(mutated)
    return mutations


def generate_repair_candidates(glyphs: list[str]) -> set[str]:
    candidates: set[str] = set()
    for idx, glyph in enumerate(glyphs):
        for mutated in _single_stroke_mutations(glyph):
            new_glyphs = list(glyphs)
            new_glyphs[idx] = mutated
            account = "".join(decode_glyph(g) for g in new_glyphs)
            if "?" not in account and checksum_valid(account):
                candidates.add(account)
    return candidates


def resolve_account(entry_lines: list[str]) -> AccountResult:
    account_text, glyphs = decode_entry(entry_lines)
    status = classify_account(account_text)
    candidates = sorted(generate_repair_candidates(glyphs))
    if status == "OK":
        if candidates:
            return AccountResult(account_text=account_text, status="AMB", candidates=candidates)
        return AccountResult(account_text=account_text, status=None, candidates=None)

    if len(candidates) == 1:
        return AccountResult(account_text=candidates[0], status=None, candidates=None)
    if len(candidates) > 1:
        return AccountResult(account_text=account_text, status="AMB", candidates=candidates)
    if status == "ILL":
        return AccountResult(account_text=account_text, status="ILL", candidates=None)
    return AccountResult(account_text=account_text, status="ERR", candidates=None)


def format_result(result: AccountResult) -> str:
    if result.status is None:
        return result.account_text
    if result.status == "AMB":
        return f"{result.account_text} AMB {result.candidates}"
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
