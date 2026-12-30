import unittest

from research.round7.profiles import detect, distinguish, saved


class RuntimeObservations(unittest.TestCase):
    def test_discovery(self):
        profiles = saved()
        actual = distinguish(profiles)
        self.assertEqual((actual["cases"], actual["differences"]), (3279, 72))
        probe = actual["probe"]
        self.assertEqual(len(probe), 6)
        self.assertEqual(len(set(actual["readings"].values())), 2)
        self.assertIn(detect(verify=True), profiles)
        for w, value in profiles["echo"].items():
            if len(w) < len(probe):
                self.assertEqual(value, profiles["silent"][w])

    def test_other_matched_observations(self):
        values = {"001": "a", "21": "b", "22": "c"}
        self.assertIsNone(distinguish({"a": values, "b": values})["probe"])
        other = {"001": "x", "21": "x", "22": "x"}
        self.assertEqual(distinguish({"a": values, "b": other})["probe"], "21")
        with self.assertRaises(ValueError):
            distinguish({"a": values, "b": {"21": "b"}})


class Reopening(unittest.TestCase):
    def test_recovery_cache_and_budget(self):
        from ambiguity_lab.components import markup
        from research.round7.frontier import resume
        from research.round7.shift import first_trace

        profile = detect()
        study = first_trace(profile)
        used = {tuple(r["sequence"]) for r in study["trace"]}
        fresh = set()

        def read(word):
            self.assertNotIn(word, used | fresh)
            fresh.add(word)
            return markup(word)

        probe = tuple(map(int, distinguish(saved())["probe"]))
        result = resume(read, study, probe, None, 768)
        self.assertEqual(result["new_questions"], len(fresh))
        self.assertEqual(len(used | fresh), result["questions"])
        self.assertEqual(result["actions"], sum(map(len, used | fresh)))
        self.assertEqual(result["unresolved"], 0)
        self.assertEqual(len(result["stages"]), 2 if profile == "silent" else 1)

    def test_reuse_reaches_same_model_earlier(self):
        import json

        from research.round7.profiles import path_for

        a = json.loads(path_for("extended", "silent").read_text())["arms"]
        self.assertEqual(a["diagnostic"][2]["model"], a["ordinary"][3]["model"])
        self.assertLess(a["diagnostic"][2]["errors"], a["ordinary"][2]["errors"])
        b = json.loads(path_for("extended", "echo").read_text())["arms"]
        self.assertEqual(b["diagnostic"][2]["model"], b["ordinary"][2]["model"])
