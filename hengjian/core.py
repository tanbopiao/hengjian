"""衡鉴 —— 代码评审算子 v1

道统出处：衡以称平，鉴以照形；衡鉴者，评量鉴别之谓也。
持衡执鉴，妍媸毕分——评有法度，不因人废言。

工程映射：体系代码评审层。发现（finding）分正、反、合三途：
反者扣分指瑕，正者加分称善，合者存而不论。加权合分，
过线则通过，过重则驳回，其间则候审（正反相持，人再裁之）。

铭文：持衡执鉴，妍媸毕分。
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional

KINDS = {"正": 1, "反": -1, "合": 0}
"""发现三途：正（称善）、反（指瑕）、合（存而不论）。"""

SEVERITY_WEIGHT = {1: 1, 2: 2, 3: 4, 4: 7, 5: 12}
"""瑕疵与善举的分量：一二等轻，五等重。"""

VERDICT_PASS = "通过"
VERDICT_REJECT = "驳回"
VERDICT_HOLD = "候审"


class HengjianError(Exception):
    """衡鉴算子业务异常。"""


class HengjianReview:
    """一次评审：发现登记与裁断。

    - add_finding(kind, severity, note)：正途只认一二三等，
      反途一至五等皆可；合途不计分。
    - verdict：加权合分，正 8 分以上且无四等以上反瑕则通过；
      反分 12 以上或存在五等反瑕则驳回；其余候审。
    """

    def __init__(self, subject: str) -> None:
        if not subject.strip():
            raise HengjianError("评审对象不可为空")
        self.subject = subject.strip()
        self.findings: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"kind": kind, "detail": detail})

    def add_finding(self, kind: str, severity: int, note: str) -> Dict[str, Any]:
        """登记一条发现。途别非法或等次出界即拒。"""
        if kind not in KINDS:
            raise HengjianError(f"途别非法：{kind!r}（正/反/合）")
        if severity not in SEVERITY_WEIGHT:
            raise HengjianError(f"等次非法：{severity}（一至五等）")
        if kind == "正" and severity > 3:
            raise HengjianError("正途称善，至多三等")
        if not note.strip():
            raise HengjianError("发现须附说明，空言不入鉴")
        finding = {"kind": kind, "severity": severity, "note": note.strip(),
                   "weight": SEVERITY_WEIGHT[severity] * KINDS[kind]}
        self.findings.append(finding)
        self._log("finding_added", {"kind": kind, "severity": severity})
        return copy.deepcopy(finding)

    def score(self) -> int:
        """加权合分：正加反减，合不计。"""
        return sum(f["weight"] for f in self.findings)

    def verdict(self) -> Dict[str, Any]:
        """裁断：给出 通过/驳回/候审 及依据。"""
        if not self.findings:
            raise HengjianError("无一发现，不可凭空裁断")
        score = self.score()
        worst_con = max((f["severity"] for f in self.findings if f["kind"] == "反"),
                        default=0)
        if score >= 8 and worst_con < 4:
            verdict = VERDICT_PASS
        elif score <= -12 or worst_con == 5:
            verdict = VERDICT_REJECT
        else:
            verdict = VERDICT_HOLD
        self._log("verdict", {"score": score, "verdict": verdict})
        return {"subject": self.subject, "score": score, "verdict": verdict,
                "worst_con": worst_con,
                "counts": {k: sum(1 for f in self.findings if f["kind"] == k)
                           for k in KINDS}}

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
