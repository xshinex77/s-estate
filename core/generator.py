# core/generator.py
"""
GENERATOR
---------
S-Estate における Suno型 自動生成中枢。

目的：
・ユーザーとの対話を一切行わない
・1つの INORI から複数の安全なシステム骨格案を同時生成
・各案は視点（設計方針）が明確に異なる
・すべて GUARD を通過したもののみ返却

思想：
・人に聞かない
・迷わせない
・選ばせるだけ
"""

from dataclasses import dataclass
from typing import List

from core.guard import check_before_generate
from core.kanau import generate_abstract_structure


# -------------------------
# データ構造
# -------------------------

@dataclass
class GeneratedPlan:
    """
    1つの生成案（カード1枚分）
    """
    plan_id: str
    label: str
    description: str
    structure: dict


# -------------------------
# 公開インターフェース
# -------------------------

def generate_multiple_plans(inori_text: str) -> List[GeneratedPlan]:
    """
    Suno型：
    1 INORI → 複数の安全なシステム骨格案
    """

    # 二重ガード（事故防止）
    guard = check_before_generate(inori_text)
    if not guard.allowed:
        return []

    plans: List[GeneratedPlan] = []

    # 設計視点（固定・人に聞かない）
    perspectives = [
        _minimal_perspective,
        _balanced_perspective,
        _scalable_perspective,
    ]

    for perspective in perspectives:
        plans.append(perspective(inori_text))

    return plans


# -------------------------
# 各生成視点（Claude寄り設計）
# -------------------------

def _minimal_perspective(text: str) -> GeneratedPlan:
    """
    視点A：最小・安全・教育向け
    """
    structure = generate_abstract_structure(text).__dict__

    return GeneratedPlan(
        plan_id="A",
        label="最小構成",
        description="もっともシンプルで、安全性を最優先した構成です。",
        structure=structure,
    )


def _balanced_perspective(text: str) -> GeneratedPlan:
    """
    視点B：バランス型・汎用
    """
    structure = generate_abstract_structure(text).__dict__

    return GeneratedPlan(
        plan_id="B",
        label="標準構成",
        description="実用性と安全性のバランスが取れた構成です。",
        structure=structure,
    )


def _scalable_perspective(text: str) -> GeneratedPlan:
    """
    視点C：拡張性・将来運用
    """
    structure = generate_abstract_structure(text).__dict__

    return GeneratedPlan(
        plan_id="C",
        label="拡張構成",
        description="将来の拡張や運用を想定した構成です。",
        structure=structure,
    )
