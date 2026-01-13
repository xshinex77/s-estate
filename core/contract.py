# core/contract.py
"""
CONTRACT (State Only)
---------------------
S-Estate における購入・賃貸の契約状態を表現する最小実装。

思想：
・決済を持たない
・請求を持たない
・法的拘束を持たない
・状態と履歴のみを管理

後続で：
・決済
・電子契約
・監査ログ
を安全に接続可能
"""

from typing import Dict, Optional
from datetime import datetime
import uuid


def create_contract(
    asset_id: str,
    contract_type: str,          # "buy" or "rent"
    term: Optional[str] = None,  # rent のみ（monthly / yearly）
) -> Dict:
    """
    契約リクエストを生成
    """
    return {
        "contract_id": str(uuid.uuid4()),
        "asset_id": asset_id,
        "type": contract_type,
        "term": term,
        "status": "requested",  # requested → active → expired
        "created_at": datetime.utcnow().isoformat() + "Z",
    }


def activate_contract(contract: Dict) -> Dict:
    """
    契約を有効化
    """
    contract["status"] = "active"
    contract["activated_at"] = datetime.utcnow().isoformat() + "Z"
    return contract


def expire_contract(contract: Dict) -> Dict:
    """
    契約を終了状態にする
    """
    contract["status"] = "expired"
    contract["expired_at"] = datetime.utcnow().isoformat() + "Z"
    return contract
