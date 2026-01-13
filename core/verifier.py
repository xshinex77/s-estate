# core/verifier.py
"""
VERIFIER
--------
署名済み S-Estate アセットの検証を行う。

対応：
・Local Ed25519 署名（PEM）
・AWS KMS / ECDSA 署名（公開鍵 DER / base64）
"""

import json
import base64
import hashlib
from typing import Dict

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.exceptions import InvalidSignature


def _canonical_message(payload: Dict) -> bytes:
    """
    payload を正規化して bytes 化
    """
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return canonical.encode("utf-8")


def verify_signed_asset(
    payload: Dict,
    signature: str,
    public_key: str,
    asset_hash: str,
) -> bool:
    """
    署名済みアセットを検証する。

    Returns:
        bool: 検証成功 True / 失敗 False
    """
    try:
        message = _canonical_message(payload)

        # ハッシュ一致確認
        calc_hash = hashlib.sha256(message).hexdigest()
        if calc_hash != asset_hash:
            return False

        sig_bytes = base64.b64decode(signature)

        # --------
        # Local Ed25519（PEM）
        # --------
        if public_key.strip().startswith("-----BEGIN"):
            pub = serialization.load_pem_public_key(
                public_key.encode("utf-8")
            )
            if not isinstance(pub, Ed25519PublicKey):
                return False

            pub.verify(sig_bytes, message)
            return True

        # --------
        # AWS KMS / ECDSA（DER / base64）
        # --------
        pub_der = base64.b64decode(public_key)
        pub = serialization.load_der_public_key(pub_der)

        if not isinstance(pub, ec.EllipticCurvePublicKey):
            return False

        pub.verify(
            sig_bytes,
            hashlib.sha256(message).digest(),
            ec.ECDSA(hashes.SHA256()),
        )
        return True

    except (InvalidSignature, ValueError, Exception):
        return False
