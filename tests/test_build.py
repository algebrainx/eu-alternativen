import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import build

class T(unittest.TestCase):
    def test_data_valid(self):
        self.assertEqual(build.validate(build.load()), [])

    def test_generated_in_sync(self):
        for rel, text in build.render(build.load()).items():
            path = os.path.join(build.ROOT, rel)
            self.assertTrue(os.path.exists(path), rel)
            self.assertEqual(open(path, encoding="utf-8").read(), text, rel)

    def test_validate_catches_errors(self):
        d = build.load()
        d["products"].append(dict(d["products"][0]))
        d["products"][-1]["url"] = "http://x"
        self.assertTrue(any("duplicate" in e for e in build.validate(d)))
        self.assertTrue(any("https" in e for e in build.validate(d)))

if __name__ == "__main__":
    unittest.main()
