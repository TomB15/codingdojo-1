import tempfile
import unittest
from pathlib import Path

from bank_ocr import (
    AccountResult,
    DIGIT_TO_GLYPH,
    checksum_valid,
    classify_account,
    decode_entry,
    format_result,
    process_file,
    process_text,
    resolve_account,
)


def build_entry_for_account(account: str) -> list[str]:
    rows = ["", "", ""]
    for digit in account:
        glyph = DIGIT_TO_GLYPH[digit]
        rows[0] += glyph[0:3]
        rows[1] += glyph[3:6]
        rows[2] += glyph[6:9]
    return [rows[0], rows[1], rows[2], ""]


def build_text_for_accounts(accounts: list[str]) -> str:
    lines: list[str] = []
    for account in accounts:
        lines.extend(build_entry_for_account(account))
    return "\n".join(lines) + "\n"


class TestBankOcrParsing(unittest.TestCase):
    def test_decode_each_repeated_digit(self) -> None:
        for digit in "0123456789":
            account = digit * 9
            decoded, _ = decode_entry(build_entry_for_account(account))
            self.assertEqual(account, decoded)

    def test_decode_mixed_123456789(self) -> None:
        entry = [
            "    _  _     _  _  _  _  _ ",
            "  | _| _||_||_ |_   ||_||_|",
            "  ||_  _|  | _||_|  ||_| _|",
            "",
        ]
        decoded, _ = decode_entry(entry)
        self.assertEqual("123456789", decoded)


class TestBankOcrValidation(unittest.TestCase):
    def test_checksum_valid_and_invalid_examples(self) -> None:
        self.assertTrue(checksum_valid("345882865"))
        self.assertFalse(checksum_valid("664371495"))

    def test_classification(self) -> None:
        self.assertEqual("OK", classify_account("457508000"))
        self.assertEqual("ERR", classify_account("664371495"))
        self.assertEqual("ILL", classify_account("86110??36"))


class TestBankOcrRepair(unittest.TestCase):
    def test_ambiguous_case(self) -> None:
        entry = build_entry_for_account("888888888")
        resolved = resolve_account(entry)
        self.assertEqual("AMB", resolved.status)
        self.assertEqual(
            ["888886888", "888888880", "888888988"],
            resolved.candidates,
        )

    def test_unique_repair(self) -> None:
        entry = [
            " _     _  _  _  _  _  _    ",
            "| || || || || || || ||_   |",
            "|_||_||_||_||_||_||_| _|  |",
            "",
        ]
        resolved = resolve_account(entry)
        self.assertIsNone(resolved.status)
        self.assertEqual("000000051", resolved.account_text)

    def test_unrecoverable_ill(self) -> None:
        entry = [
            "    _  _  _  _  _  _     _ ",
            "|_||_|| || ||_   |  |  | _ ",
            "  | _||_||_||_|  |  |  | _|",
            "",
        ]
        resolved = resolve_account(entry)
        self.assertEqual("49006771?", resolved.account_text)
        self.assertEqual("ILL", resolved.status)


class TestBankOcrEndToEnd(unittest.TestCase):
    def test_process_text_two_accounts(self) -> None:
        ocr_text = (
            "    _  _     _  _  _  _  _ \n"
            "  | _| _||_||_ |_   ||_||_|\n"
            "  ||_  _|  | _||_|  ||_| _|\n"
            "                           \n"
            " _  _  _  _  _  _  _  _  _ \n"
            "| || || || || || || || || |\n"
            "|_||_||_||_||_||_||_||_||_|\n"
            "                           \n"
        )
        self.assertEqual(["123456789", "000000000"], process_text(ocr_text))

    def test_process_file_writes_rows(self) -> None:
        text = build_text_for_accounts(["123456789"])
        with tempfile.TemporaryDirectory() as tmpdir:
            src = Path(tmpdir) / "input.txt"
            dst = Path(tmpdir) / "output.txt"
            src.write_text(text, encoding="utf-8")
            process_file(str(src), str(dst))
            self.assertEqual("123456789\n", dst.read_text(encoding="utf-8"))

    def test_format_contract_for_all_status_types(self) -> None:
        self.assertEqual("123456789", format_result(AccountResult("123456789")))
        self.assertEqual("664371495 ERR", format_result(AccountResult("664371495", "ERR")))
        self.assertEqual("86110??36 ILL", format_result(AccountResult("86110??36", "ILL")))
        self.assertEqual(
            "888888888 AMB ['888886888', '888888880']",
            format_result(
                AccountResult(
                    "888888888",
                    "AMB",
                    ["888886888", "888888880"],
                )
            ),
        )


if __name__ == "__main__":
    unittest.main()
