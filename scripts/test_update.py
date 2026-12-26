import hashlib
import re
import unittest

from update import FORMULA, TARGETS, VERSION, update


class UpdateTest(unittest.TestCase):
    def setUp(self):
        self.original = re.sub(rf'version "{VERSION}"', 'version "0.9.0"', FORMULA.read_text())
        self.release = {"draft": False, "prerelease": False, "tag_name": "v0.10.0", "assets": []}
        self.files = {"VERSION": b"0.10.0\r\n", "v0.10.0.tar.gz": b"source"}
        for target in TARGETS:
            name = f"toggl-{target}-0.10.0.zip"
            digest = hashlib.sha256(target.encode()).hexdigest()
            self.files[f"{target}.sha256"] = f"{digest}  {name}\n".encode()
            self.release["assets"].append({"name": name, "digest": f"sha256:{digest}"})

    def render(self, formula=None, tag="v0.10.0"):
        return update(formula or self.original, tag, self.release,
                      lambda url: self.files[url.rsplit("/", 1)[1]])

    def test_updates_each_platform_and_reruns_cleanly(self):
        candidate = self.render()
        self.assertIn('version "0.10.0"', candidate)
        for target in TARGETS:
            digest = hashlib.sha256(target.encode()).hexdigest()
            self.assertIn(f'{target}-#{{version}}.zip"\n      sha256 "{digest}"', candidate)
        self.assertIn(hashlib.sha256(b"source").hexdigest(), candidate)
        self.assertEqual(self.render(candidate), candidate)
        self.files["v0.10.0.tar.gz"] = b"replaced"
        with self.assertRaisesRegex(ValueError, "checksums changed"):
            self.render(candidate)

    def test_rejects_invalid_stale_and_unpublished_versions(self):
        for tag in ["0.10.0", "v0.10.0-beta", "v0.10.0\n", "v0.10.00", "v0.9.0"]:
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                self.render(tag=tag)
        with self.assertRaisesRegex(ValueError, "downgrade"):
            self.render(self.original.replace('"0.9.0"', '"1.0.0"'))
        for flag in ["draft", "prerelease"]:
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                update(self.original, "v0.10.0", {**self.release, flag: True})

    def test_rejects_bad_assets_or_unexpected_formula_layout(self):
        with self.assertRaisesRegex(ValueError, "formula checksum"):
            self.render(self.original.replace("sha256", "sha512"))
        self.files["VERSION"] = b"0.9.0"
        with self.assertRaisesRegex(ValueError, "VERSION"):
            self.render()
        self.files["VERSION"] = b"0.10.0"
        name = f"{TARGETS[0]}.sha256"
        self.files[name] = self.files[name].replace(b".zip", b".other.zip")
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.render()
        self.files[name] = self.files[name].replace(b".other.zip", b".zip")
        self.release["assets"].pop()
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.render()
