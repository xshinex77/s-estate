# core/pricing.py
"""
PRICING (Minimal)
-----------------
S-Estate における価格・利用モデルの最小定義。

思想：
・軽さを壊さない
・課金処理は持たない
・値と条件だけを表現する
・後から Stripe / 銀行 / 請求基盤に接続可能

対応モデル：
- free : 無料
- rent : 賃貸（月額 / 年額）
- buy  : 買い切り
"""

from typing import Dict, Literal, Optional


PriceType = Literal["free", "rent", "buy"]


def make_pricing(
    kind: PriceType,
    amount: int = 0,
    currency: str = "JPY",
    period: Optional[str] = None,  # rent のみ（monthly / yearly）
) -> Dict:
    """
    価格モデルを生成する
    """
    pricing = {
        "type": kind,
        "amount": amount,
        "currency": currency,
    }

    if kind == "rent":
        pricing["period"] = period or "monthly"

    return pricing
