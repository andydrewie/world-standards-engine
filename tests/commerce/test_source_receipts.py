"""An index can be intact while every publisher document is missing."""
from contextlib import redirect_stdout
from copy import deepcopy
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research.commerce.record import receipts


class SourceReceipts(unittest.TestCase):
    def setUp(self):
        self.book = json.loads(receipts.BOOK.read_bytes())

    def test_one_announcement(self):
        data = receipts.check(self.book)
        pair = self.book["twoCaptures"]
        rows = [r for r in data["receipts"] if r["digest"] in pair["digests"]]
        self.assertEqual(len(rows), 2)
        self.assertEqual({r["bytes"] for r in rows}, {106750, 106751})
        self.assertEqual({k for r in rows for k in r["observations"]},
                         {"UP-067", "UP-068", "UP-069", "DN-030", "DN-031"})
        self.assertEqual({u for r in rows for u in r["urls"]}, {pair["url"]})

    def test_different_observation_same_counts(self):
        # The number of documents and digest identities need not change.
        swapped = deepcopy(self.book)
        a, b = swapped["inventory"]["receipts"][:2]
        a["observations"], b["observations"] = b["observations"], a["observations"]
        with self.assertRaisesRegex(ValueError, "independent source mapping differs"):
            receipts.check(swapped)

    def test_index_is_not_a_body(self):
        data = receipts.check(self.book)
        log = io.StringIO()
        with TemporaryDirectory() as folder, redirect_stdout(log):
            Path(folder, "index.json").write_bytes(receipts.BOOK.read_bytes())
            self.assertFalse(receipts.compare([Path(folder)],data["receipts"],self.book["twoCaptures"]))
        self.assertIn("matched 0/232",log.getvalue())

    def test_archive_wrap_and_missing_copy(self):
        # No need for a real source, or an HTML parser, to check these two paths.
        with TemporaryDirectory() as folder:
            body = b"a controlled test\n"
            expected = sha256(body).hexdigest()
            root = Path(folder)
            raw = root / "x"
            raw.write_bytes(body)
            self.assertEqual(list(receipts.versions(raw)), [(expected,False)])
            other = root / "archive"
            other.write_bytes(gzip.compress(body))
            self.assertIn((expected,True),list(receipts.versions(other)))
            with patch.object(receipts, "MAX_BODY",len(body)-1):
                self.assertNotIn((expected,True),list(receipts.versions(other)))
            other.write_bytes(b"\x1f\x8b")
            self.assertEqual(len(list(receipts.versions(other))),1)
            raw.write_bytes(body+b"!")
            self.assertNotIn((expected,False),list(receipts.versions(raw)))

    def test_no_traversal_into_hidden_or_linked_folders(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            src = root / "allowed"
            src.mkdir()
            (src / "note").write_text("public test")
            (src / ".hidden").write_text("do not read")
            (root / "other").mkdir()
            (root / "other" / "file").write_text("not in scope")
            (src / "copy").symlink_to(root / "other"/"file")
            (src / "link").symlink_to(root / "other",target_is_directory=True)
            self.assertEqual(list(receipts.candidates([src])),[src/"note"])
            with self.assertRaisesRegex(ValueError,"ordinary"):
                list(receipts.candidates([src/"link"]))


if __name__ == "__main__":
    unittest.main()
