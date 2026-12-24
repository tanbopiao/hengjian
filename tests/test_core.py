"""衡鉴算子行为测试。"""

import unittest
from hengjian.core import HengjianReview, HengjianError, VERDICT_PASS, VERDICT_REJECT, VERDICT_HOLD


class TestHengjian(unittest.TestCase):
    def test_pass_on_good_work(self):
        r = HengjianReview("洞烛原型")
        r.add_finding("正", 3, "三层检测结构清晰")
        r.add_finding("正", 3, "测试覆盖到位")
        self.assertEqual(r.verdict()["verdict"], VERDICT_PASS)

    def test_reject_on_severe_flaw(self):
        r = HengjianReview("带毒的补丁")
        r.add_finding("正", 3, "功能完备")
        r.add_finding("反", 5, "藏有凭据外传")
        self.assertEqual(r.verdict()["verdict"], VERDICT_REJECT)

    def test_reject_on_accumulated_cons(self):
        r = HengjianReview("积瑕之作")
        for i in range(4):
            r.add_finding("反", 3, f"瑕疵{i}")
        self.assertEqual(r.verdict()["verdict"], VERDICT_REJECT)

    def test_hold_in_between(self):
        r = HengjianReview("功过相抵")
        r.add_finding("正", 3, "有可取处")
        r.add_finding("反", 4, "有硬伤待修")
        self.assertEqual(r.verdict()["verdict"], VERDICT_HOLD)

    def test_neutral_findings_do_not_count(self):
        r = HengjianReview("存而不论")
        r.add_finding("合", 3, "背景说明")
        self.assertEqual(r.score(), 0)
        self.assertEqual(r.verdict()["verdict"], VERDICT_HOLD)

    def test_invalid_inputs(self):
        r = HengjianReview("对象")
        with self.assertRaises(HengjianError):
            r.add_finding("褒", 3, "途别非法")
        with self.assertRaises(HengjianError):
            r.add_finding("正", 5, "正途无五等")
        with self.assertRaises(HengjianError):
            r.add_finding("反", 9, "等次出界")
        with self.assertRaises(HengjianError):
            r.add_finding("反", 2, "  ")

    def test_verdict_without_findings(self):
        r = HengjianReview("空鉴")
        with self.assertRaises(HengjianError):
            r.verdict()

    def test_empty_subject_rejected(self):
        with self.assertRaises(HengjianError):
            HengjianReview("  ")


if __name__ == "__main__":
    unittest.main()
