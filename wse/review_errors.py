"""Bilingual recovery instructions safe to return from the local review server and CLI."""

from typing import LiteralString

from adapters.xbrl import XbrlValidationError
from .scope_source import ERRORS


BAD = [
    "Check the record, model version or file type. Restore a trusted copy if damaged.",
    "請檢查紀錄、模型版本或檔案格式。若有損壞，請還原可信的備份。",
]


class ReviewError(ValueError):
    """Use only application copy. Never interpolate input or processor diagnostics."""

    def __init__(self, english: LiteralString, chinese: LiteralString):
        super().__init__(english + " " + chinese)
        self.messages = [english, chinese]


def require(ok, messages: tuple[LiteralString, LiteralString]):
    if not ok:
        raise ReviewError(*messages)


def message(exc):
    if isinstance(exc, ReviewError):
        return exc.messages
    if isinstance(exc, XbrlValidationError):
        return ["Check the WSE Scope 1 XBRL profile and reported fact.",
                "請核對 WSE 範疇一 XBRL 格式與申報事實。"]
    # The extractor raises fixed codes. Never return arbitrary diagnostic text.
    if type(exc) is ValueError and len(exc.args) == 1 and isinstance(exc.args[0], str):
        return ERRORS.get(exc.args[0], BAD)
    return BAD
