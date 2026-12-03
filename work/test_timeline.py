import json
import unittest
from pathlib import Path


class TimelineContractTests(unittest.TestCase):
    def test_segments_are_ordered_and_captioned(self):
        data = json.loads(Path(__file__).with_name("timeline.json").read_text())
        segments = data["segments"]
        self.assertGreater(len(segments), 5)
        previous_end = 0
        for segment in segments:
            self.assertLess(segment["start"], segment["end"])
            self.assertGreaterEqual(segment["start"], previous_end)
            self.assertTrue(segment["caption"].strip())
            previous_end = segment["end"]

    def test_timeline_reaches_end_of_source(self):
        data = json.loads(Path(__file__).with_name("timeline.json").read_text())
        self.assertGreaterEqual(data["segments"][-1]["end"], 75.5)


if __name__ == "__main__":
    unittest.main()
