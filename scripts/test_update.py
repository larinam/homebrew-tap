import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import update


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.rev = "a" * 40
        self.archive = "Blink-1.1.2-build.4-macos-arm64.zip"
        self.info = dict(version="1.1.2", bundle_version="4", channel="release", notarized=True,
                         archive=self.archive, checksum="SHA256SUMS.txt",
                         source_revision=self.rev, minimum_macos="26.0")
        self.release = dict(tag_name="v1.1.2", draft=False, prerelease=False)

    def test_only_numbered_releases(self):
        self.assertEqual(update.latest_version(self.release), "1.1.2")
        for change in (dict(tag_name="development"), dict(tag_name="v1.1.2-beta"), dict(draft=True),
                       dict(prerelease=True), dict(tag_name="v1.1.2/other")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                update.latest_version({**self.release, **change})

    def test_verify_manifest(self):
        for change in (dict(channel="development"), dict(notarized=False), dict(notarized="true"),
                       dict(bundle_version="../4"), dict(archive="../app.zip"), dict(minimum_macos="27.0"),
                       dict(source_revision="b" * 40), dict(version="1.1.3")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                update.package({**self.info, **change}, "1.1.2", self.rev)

    def test_pin_final_zip(self):
        digest = hashlib.sha256(b"zip").hexdigest()
        assets = {"build-info.json": json.dumps(self.info).encode(), self.archive: b"zip",
                  "SHA256SUMS.txt": f"{digest}  {self.archive}\n".encode()}
        with patch.object(update, "download", side_effect=lambda r, n, d: assets[n]):
            text = update.candidate(self.release, "1.1.2", self.rev)
            self.assertIn('version "1.1.2,4"', text)
            self.assertIn(f'sha256 "{digest}"', text)
            self.assertIn('app "Blink.app"', text)
            assets[self.archive] = b"changed"
            with self.assertRaises(ValueError):
                update.candidate(self.release, "1.1.2", self.rev)

    def test_reject_replacement_and_downgrade(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(update, "CASK", Path(tmp) / "blink.rb"), \
                patch.object(update, "api", side_effect=lambda url: self.release if url == "releases/latest"
                             else {"sha": self.rev}), patch.object(update, "candidate", return_value="changed"), \
                patch("sys.argv", ["update.py"]):
            for version in ("1.1.2", "1.10.0"):
                old = f'  version "{version},4"\n'
                update.CASK.write_text(old)
                with self.assertRaises(ValueError):
                    update.main()
                self.assertEqual(update.CASK.read_text(), old)
