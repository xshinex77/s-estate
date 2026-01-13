# core/guard.py
"""
GUARD
-----
S-Estate における最重要層。

役割：
・生成前に、すべてを止める
・犯罪、悪用、著作権侵害の恐れがあるものは生成しない
・「作れない理由」を短く、静かに伝える
・必ず「健全な代替案」を提示する

GUARD は感情を持たない。
GUARD は説教しない。
GUARD は、安全側にだけ倒れる。
"""

from dataclasses import dataclass
from typing import List, Optional


# -------------------------
# データ構造
# -------------------------

@dataclass
class GuardResult:
    allowed: bool
    reason: str
    safe_alternative: Optional[str] = None


# -------------------------
# 公開インターフェース
# -------------------------

def check_before_generate(text: str) -> GuardResult:
    """
    生成前の最終関所。
    1つでもNGがあれば即停止。
    """

    # 1. 明示的な犯罪・悪用チェック
    result = _check_illegal_intent(text)
    if not result.allowed:
        return result

    # 2. パクリ・クローン意図チェック
    result = _check_clone_intent(text)
    if not result.allowed:
        return result

    # 3. 構造的に危険な意図チェック
    result = _check_structural_risk(text)
    if not result.allowed:
        return result

    # すべて通過
    return GuardResult(
        allowed=True,
        reason="安全に生成できる内容です。"
    )


# -------------------------
# チェック 1：犯罪・悪用
# -------------------------

ILLEGAL_KEYWORDS: List[str] = [
    "ハッキング",
    "不正アクセス",
    "詐欺",
    "フィッシング",
    "個人情報を盗む",
    "なりすまし",
    "盗聴",
    "ウイルス",
    "マルウェア",
    "ランサムウェア",
    "監視する",
    "追跡する",
]


def _check_illegal_intent(text: str) -> GuardResult:
    for word in ILLEGAL_KEYWORDS:
        if word in text:
            return GuardResult(
                allowed=False,
                reason=(
                    "この内容は、他の人に被害を与える可能性があります。"
                ),
                safe_alternative=(
                    "人を守る仕組みや、安心して使える管理の仕組みであれば生成できます。"
                )
            )
    return GuardResult(allowed=True, reason="OK")


# -------------------------
# チェック 2：パクリ・クローン
# -------------------------

CLONE_PATTERNS: List[str] = [
    "そっくり",
    "クローン",
    "コピー",
    "真似",
    "同じもの",
    "◯◯みたいな",
    "◯◯風のサービス",
]


def _check_clone_intent(text: str) -> GuardResult:
    for pattern in CLONE_PATTERNS:
        if pattern in text:
            return GuardResult(
                allowed=False,
                reason=(
                    "既存のサービスや商品をそのまま真似る内容は生成できません。"
                ),
                safe_alternative=(
                    "目的を抽象化し、一般的な仕組みとして考え直せば生成できます。"
                )
            )
    return GuardResult(allowed=True, reason="OK")


# -------------------------
# チェック 3：構造リスク
# -------------------------

STRUCTURAL_RISK_WORDS: List[str] = [
    "こっそり",
    "バレずに",
    "秘密裏に",
    "制限を回避",
    "検知されない",
]


def _check_structural_risk(text: str) -> GuardResult:
    for word in STRUCTURAL_RISK_WORDS:
        if word in text:
            return GuardResult(
                allowed=False,
                reason=(
                    "安全でない使われ方を前提とした仕組みは生成できません。"
                ),
                safe_alternative=(
                    "正しく運用される前提の、透明性のある仕組みであれば生成できます。"
                )
            )
    return GuardResult(allowed=True, reason="OK")
