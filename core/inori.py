# core/inori.py
"""
INORI
-----
S-Estate における入口層。

・日本語1行入力を受け取る
・子供でも理解できる言葉だけを使う
・説教しない
・判断は guard に委ねる
・ここでは「願い」を汚さない

INORI は評価しない。
INORI は裁かない。
INORI は、ただ受け取る。
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class InoriRequest:
    """
    ユーザーの「願い」をそのまま保持する構造体
    """
    text: str
    received_at: datetime


@dataclass
class InoriResponse:
    """
    次の層（guard / kanau）へ渡すための共通レスポンス
    """
    ok: bool
    message: str
    payload: Optional[dict] = None


def receive_inori(raw_text: str) -> InoriRequest:
    """
    INORI を受け取る。
    ここでは一切の判断をしない。
    """
    cleaned = _clean_text(raw_text)

    return InoriRequest(
        text=cleaned,
        received_at=datetime.utcnow()
    )


def initial_response() -> InoriResponse:
    """
    最初にユーザーへ返す、静かなメッセージ
    """
    return InoriResponse(
        ok=True,
        message=(
            "書いてくれてありがとう。\n"
            "ここから、安全に作れるかを確認します。"
        )
    )


def empty_input_response() -> InoriResponse:
    """
    何も書かれていない場合
    """
    return InoriResponse(
        ok=False,
        message=(
            "まだ何も書かれていないようです。\n"
            "一行で大丈夫なので、やってみたいことを書いてください。"
        )
    )


def too_long_input_response() -> InoriResponse:
    """
    長すぎる入力をやさしく止める
    """
    return InoriResponse(
        ok=False,
        message=(
            "少し長いようです。\n"
            "まずは、一番大切なことを一行で書いてみてください。"
        )
    )


# -------------------------
# 内部ユーティリティ
# -------------------------

MAX_LENGTH = 300  # 子供でも扱える範囲に固定


def _clean_text(text: str) -> str:
    """
    入力を最低限だけ整える
    ・前後の空白を削除
    ・改行を空白に変換
    """
    if not text:
        return ""

    cleaned = text.strip().replace("\n", " ")
    return cleaned[:MAX_LENGTH]
