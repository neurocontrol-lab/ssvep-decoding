"""Run with python -m unittest discover -s examples -p test_target_timing.py."""

import copy
import json
import unittest
from pathlib import Path

from rdflib import RDF, RDFS

from target_timing import describe

PROFILE = Path(__file__).resolve().parents[1] / "ssvep_decoding/profiles/stimulus_60hz.json"
BASE = "https://example.org/profile/test/"


class TimingTest(unittest.TestCase):
    def setUp(self):
        self.profile = json.loads(PROFILE.read_text(encoding="utf-8"))

    def test_reference_override_does_not_change_flicker(self):
        self.profile["targets"][0]["reference_hz"] = 8.55
        self.profile["targets"].reverse()
        graph, timing = describe(self.profile, BASE)
        self.assertEqual(timing["forward"], (3, 7, 60 / 7, 8.55))
        term = graph.namespace_manager.expand_curie
        channels = {str(graph.value(c, RDFS.label)): c
                    for c in graph.subjects(RDF.type, term("sstim-ex:StimulusChannel"))}
        self.assertEqual(len(channels), 4)
        forward = channels["forward"]
        duty = graph.value(forward, term("sstim-ex:hasDutyCycle"))
        self.assertAlmostEqual(float(duty), 3 / 7)
        rendering = graph.value(forward, term("sstim:hasSignalRendering"))
        signal = graph.value(rendering, term("sstim:rendersSignal"))
        self.assertAlmostEqual(float(graph.value(signal, term("sstim:hzMin"))), 60 / 7)
        self.assertEqual(timing["left"], (2, 5, 12, 12))

    def test_invalid_timing(self):
        for key, value in (("id", "left"), ("period_frames", 0), ("bright_frames", 7),
                           ("reference_hz", 10), ("reference_hz", float("nan"))):
            with self.subTest(key=key), self.assertRaises(ValueError):
                profile = copy.deepcopy(self.profile)
                profile["targets"][0][key] = value
                describe(profile, BASE)


if __name__ == "__main__":
    unittest.main()
