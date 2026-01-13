# core/signer.py
"""
LOCAL SIGNER
------------
ローカル環境用の署名バックエンド実装。

役割：
・開発 / 検証 / 個人利用向け
・秘密鍵はローカルに保持（本番では非推奨）
・SigningBackend に準拠した正式実装

※ 本番環境では KMS / HSM 実装に差し替える
"""

import json
import hashlib
import base64
from typing import Dict

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives import serialization

from core.signing_backend import SigningBackend


# -------------------------
# ローカル鍵（起動時生成）
# -------------------------

_PRIVATE_KEY = Ed25519PrivateKey.generate()
_PUBLIC_KEY = _PRIVATE_KEY.public_key()


def _public_key_pem() -> str:
    return _PUBLIC_KEY.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")


# -------------------------
# SigningBackend 実装
# -------------------------

class LocalSigningBackend(SigningBackend):
    """
    ローカル署名バックエンド
    """

    def sign(self, message: str) -> Dict[str, str]:
        """
        message を署名する
        """
        message_bytes = message.encode("utf-8")

        asset_hash = hashlib.sha256(message_bytes).hexdigest()
        signature = _PRIVATE_KEY.sign(message_bytes)
        signature_b64 = base64.b64encode(signature).decode("utf-8")

        return {
            "asset_hash": asset_hash,
            "signature": signature_b64,
            "public_key": _public_key_pem(),
        }

    def verify(self, message: str, signature: str) -> bool:
        """
        署名検証
        """
        try:
            sig = base64.b64decode(signature)
            _PUBLIC_KEY.verify(sig, message.encode("utf-8"))
            return True
        except Exception:
            return False


# -------------------------
# 互換API（既存コード用）
# -------------------------

_backend = LocalSigningBackend()


def sign_asset(asset: Dict) -> "SignedAsset":
    """
    既存互換用ラッパー。
    asset(dict) を署名し、SignedAsset 形式で返す。
    """
    canonical = json.dumps(asset, ensure_ascii=False, sort_keys=True)
    signed = _backend.sign(canonical)

    return SignedAsset(
        asset_hash=signed["asset_hash"],
        signature=signed["signature"],
        public_key=signed["public_key"],
        payload=asset,
    )


class SignedAsset:
    """
    署名済みアセットのデータ構造
    """

    def __init__(
        self,
        asset_hash: str,
        signature: str,
        public_key: str,
        payload: Dict,
    ):
        self.asset_hash = asset_hash
        self.signature = signature
        self.public_key = public_key
        self.payload = payload
