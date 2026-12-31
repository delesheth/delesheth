"""python scripts/test_live.py: the data graphics must survive any year, including an empty one."""
import datetime as dt
import tempfile
import unittest
import xml.dom.minidom
from pathlib import Path

import common
import live


def user(count):
    start = dt.date(2026, 1, 4)
    days = [{"date": str(start + dt.timedelta(i)), "contributionCount": count(i)} for i in range(53 * 7 - 3)]
    return {"contributionsCollection": {"totalCommitContributions": 0, "totalPullRequestContributions": 0, "contributionCalendar": {
        "totalContributions": sum(d["contributionCount"] for d in days), "weeks": [{"contributionDays": days[i:i + 7]} for i in range(0, len(days), 7)]}}}


class Live(unittest.TestCase):
    def draw(self, count):
        with tempfile.TemporaryDirectory() as tmp:
            old, common.OUT = common.OUT, Path(tmp)
            try:
                live.stats(user(count))
                live.city(user(count))
            finally:
                common.OUT = old
            out = [(Path(tmp) / f).read_text() for f in ("stats.svg", "city.svg")]
        for s in out:
            xml.dom.minidom.parseString(s)
        return out

    def test_empty_year(self):
        self.assertIn("Busiest day: 0", self.draw(lambda i: 0)[1])

    def test_one_contribution(self):
        self.assertIn("Busiest day: 1", self.draw(lambda i: int(i == 300))[1])

    def test_busy_year(self):
        self.assertIn("Busiest day: 40", self.draw(lambda i: i % 41)[1])


if __name__ == "__main__":
    unittest.main()
