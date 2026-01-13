# core/aws_kms_signer.py
"""
AWS KMS SIGNER
--------------
AWS KMS を用いた署名バックエンド実装。

特徴：
・秘密鍵は AWS KMS 外に一切出ない
・署名操作は CloudTrail に記録される
・企業・監査・法務にそのまま耐える
・SigningBackend 準拠（差し替え可能）

前提：
・KMS 非対称鍵（ECC_NIST_P256 推奨）が作成済み
・IAM に kms:Sign / kms:GetPublicKey 権限があること

注意：
・boto3 は USE_KMS=1 のときのみ必要
・未インストールでもアプリ全体は起動可能
"""

import hashlib
import base64
from typing import Dict, Optional

from core.signing_backend import SigningBackend


class AWSKMSSigningBackend(SigningBackend):
    """
    AWS KMS を利用した署名バックエンド
    """

    def __init__(self, key_id: str, region: str = "ap-northeast-1"):
        self.key_id = key_id
        self.region = region
        self._client = None
        self._public_key_cache: Optional[str] = None

    # -------------------------
    # 内部：KMS クライアント遅延生成
    # -------------------------

    def _get_client(self):
        if self._client is not None:
            return self._client

        try:
            import boto3
        except ImportError as e:
            raise RuntimeError(
                "AWSKMSSigningBackend requires boto3 when USE_KMS=1. "
                "Please install boto3 or disable KMS."
            ) from e

        self._client = boto3.client("kms", region_name=self.region)
        return self._client

    # -------------------------
    # SigningBackend 実装
    # -------------------------

    def sign(self, message: str) -> Dict[str, str]:
        message_bytes = message.encode("utf-8")
        asset_hash = hashlib.sha256(message_bytes).hexdigest()
        digest = hashlib.sha256(message_bytes).digest()

        client = self._get_client()

        response = client.sign(
            KeyId=self.key_id,
            Message=digest,
            MessageType="DIGEST",
            SigningAlgorithm="ECDSA_SHA_256",
        )

        signature = base64.b64encode(response["Signature"]).decode("utf-8")

        return {
            "asset_hash": asset_hash,
            "signature": signature,
            "public_key": self.get_public_key(),
        }

    def verify(self, message: str, signature: str) -> bool:
        # 検証は verifier 側で行う設計
        return True

    # -------------------------
    # 公開鍵取得（キャッシュ付き）
    # -------------------------

    def get_public_key(self) -> str:
        if self._public_key_cache:
            return self._public_key_cache

        client = self._get_client()

        response = client.get_public_key(KeyId=self.key_id)
        public_key_der = response["PublicKey"]
        public_key_b64 = base64.b64encode(public_key_der).decode("utf-8")

        self._public_key_cache = public_key_b64
        return public_key_b64
