# core/market.py
"""
MARKET (Minimal In-Memory)
--------------------------
S-Estate 用の最小マーケット実装。

目的：
・署名済みアセットを「出品」できる
・一覧・取得ができる
・検証は別レイヤーに委譲
・DB / 課金 / 権利分配は後付け前提

※ 現在はインメモリ実装（プロトタイプ）
"""

from typing import Dict, List
from datetime import datetime
import uuid


# -------------------------
# インメモリ・レジストリ
# -------------------------

_MARKET: Dict[str, Dict] = {}


# -------------------------
# API 相当関数
# -------------------------

def publish_asset(
    signed_asset: Dict,
    title: str,
    tags: List[str],
) -> Dict:
    """
    署名済みアセットをマーケットに出品する
    """
    asset_id = str(uuid.uuid4())

    record = {
        "asset_id": asset_id,
        "title": title,
        "tags": tags,
        "signed_asset": signed_asset,
        "published_at": datetime.utcnow().isoformat() + "Z",
        "status": "published",
    }

    _MARKET[asset_id] = record
    return record


def list_assets() -> List[Dict]:
    """
    出品済みアセットの一覧（軽量）
    """
    return [
        {
            "asset_id": v["asset_id"],
            "title": v["title"],
            "tags": v["tags"],
            "published_at": v["published_at"],
            "status": v["status"],
        }
        for v in _MARKET.values()
    ]


def get_asset(asset_id: str) -> Dict | None:
    """
    アセットを ID で取得
    """
    return _MARKET.get(asset_id)
