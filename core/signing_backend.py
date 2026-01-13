# core/signing_backend.py
"""
SIGNING BACKEND
---------------
署名処理の抽象レイヤー。

目的：
・秘密鍵の所在をアプリ層から切り離す
・KMS / HSM / ローカル実装を差し替え可能にする
・S-Estate の標準UX（速さ・気軽さ）を壊さない

この層は「署名の契約（interface）」のみを定義し、
具体実装は持たない。
"""

from abc import ABC, abstractmethod
from typing import Dict


class SigningBackend(ABC):
    """
    署名バックエンドの共通インターフェース
    """

    @abstractmethod
    def sign(self, message: str) -> Dict[str, str]:
        """
        任意の message を署名する。

        Args:
            message (str):
                署名対象となる文字列（通常は JSON を正規化したもの）

        Returns:
            Dict[str, str]:
                {
                    "asset_hash": str,   # message のハッシュ値
                    "signature": str,    # 署名値（base64 等）
                    "public_key": str,   # 検証に用いる公開情報
                }
        """
        raise NotImplementedError

    @abstractmethod
    def verify(self, message: str, signature: str) -> bool:
        """
        署名を検証する。

        Returns:
            bool: 検証成功 True / 失敗 False
        """
        raise NotImplementedError
