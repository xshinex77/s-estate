#!/usr/bin/env python3
"""
S-Estate Verification CLI
-------------------------
署名済みアセットをローカルで検証するためのCLI。

使い方：
  python verify_asset.py signed_asset.json

要件：
・標準ライブラリのみ
・ネットワーク不要
"""

import json
import sys
import hashlib
import base64
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify(payload: dict, signature_b64: str, public_key_b64: str, asset_hash: str) -> bool:
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    calc_hash = sha256_hex(canonical)
    if calc_hash != asset_hash:
        print("❌ ハッシュ不一致")
        return False

    public_key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key_b64))
    try:
        public_key.verify(base64.b64decode(signature_b64), canonical)
        print("✅ 署名検証OK")
        return True
    except InvalidSignature:
        print("❌ 署名検証NG")
        return False


def main():
    if len(sys.argv) != 2:
        print("Usage: python verify_asset.py signed_asset.json")
        sys.exit(1)

    path = sys.argv[1]
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    ok = verify(
        payload=data["payload"],
        signature_b64=data["signature"],
        public_key_b64=data["public_key"],
        asset_hash=data["asset_hash"],
    )
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
