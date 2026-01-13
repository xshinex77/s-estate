# core/royalty.py
"""
ROYALTY (Policy Only)
---------------------
再貸出・再販売に関するロイヤリティ／権利ルールを定義する。

思想：
・強制実行しない（判定・表現のみ）
・後から決済／契約に接続可能
・軽量で理解しやすい
"""

from typing import Dict, Optional


def make_royalty_policy(
    allow_resale: bool = False,
    allow_rentout: bool = False,
    royalty_rate: int = 0,   # %（例：10 = 10%）
    max_generations: Optional[int] = None,  # 再流通回数上限
) -> Dict:
    """
    ロイヤリティポリシーを生成
    """
    return {
        "allow_resale": allow_resale,
        "allow_rentout": allow_rentout,
        "royalty_rate_percent": royalty_rate,
        "max_generations": max_generations,
    }


def check_resale_allowed(policy: Dict, generation: int) -> bool:
    """
    再販売が許可されるか判定
    """
    if not policy.get("allow_resale"):
        return False
    limit = policy.get("max_generations")
    if limit is not None and generation >= limit:
        return False
    return True


def check_rentout_allowed(policy: Dict, generation: int) -> bool:
    """
    再貸出が許可されるか判定
    """
    if not policy.get("allow_rentout"):
        return False
    limit = policy.get("max_generations")
    if limit is not None and generation >= limit:
        return False
    return True
