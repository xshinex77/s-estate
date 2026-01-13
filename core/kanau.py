# core/kanau.py
"""
KANAU
-----
S-Estate における生成層。

役割：
・GUARD を通過した願いだけを受け取る
・具体実装は一切出さない
・抽象構造（骨格）のみを提示する
・「ここまでが安全ライン」を明示する

KANAU は完成させない。
KANAU は輪郭を与える。
KANAU は、人の創造性に余白を残す。
"""

from dataclasses import dataclass
from typing import List, Dict


# -------------------------
# データ構造
# -------------------------

@dataclass
class KanauResult:
    """
    抽象構造としての生成結果
    """
    title: str
    purpose: str
    function_categories: List[str]
    data_flow: List[str]
    architecture_note: str
    safety_line: str


# -------------------------
# 公開インターフェース
# -------------------------

def generate_abstract_structure(text: str) -> KanauResult:
    """
    抽象構造のみを生成する。
    実装・UI・コードは一切含めない。
    """

    purpose = _derive_purpose(text)
    functions = _derive_function_categories(text)
    flow = _derive_data_flow(functions)

    return KanauResult(
        title="安全に生成されたシステムの骨格",
        purpose=purpose,
        function_categories=functions,
        data_flow=flow,
        architecture_note=_architecture_note(),
        safety_line=_safety_line()
    )


# -------------------------
# 内部ロジック（すべて抽象）
# -------------------------

def _derive_purpose(text: str) -> str:
    """
    願いを一文の目的に変換する
    """
    return (
        "このシステムは、ユーザーの目的を安全に支援するための仕組みです。"
    )


def _derive_function_categories(text: str) -> List[str]:
    """
    一般化された機能カテゴリのみを返す
    """
    base_functions = [
        "情報の入力",
        "情報の整理",
        "状態の管理",
        "通知・共有",
        "履歴の確認",
    ]

    # 願いの内容によって増減させない（安全側に固定）
    return base_functions


def _derive_data_flow(functions: List[str]) -> List[str]:
    """
    データの流れを抽象レベルで表現
    """
    return [
        "ユーザーから情報を受け取る",
        "情報を整理して保持する",
        "必要に応じて状態を更新する",
        "結果をユーザーに伝える",
    ]


def _architecture_note() -> str:
    """
    構成に関する補足（一般論のみ）
    """
    return (
        "この構造は、一般的な情報処理システムに見られる"
        "抽象的な構成を示したものであり、"
        "特定の製品やサービスの実装を示すものではありません。"
    )


def _safety_line() -> str:
    """
    ここまでが安全、ここから先は人が判断する
    """
    return (
        "ここまでが、安全に自動生成できる範囲です。\n"
        "具体的な画面設計、処理手順、コード実装は、"
        "人の判断と責任のもとで行ってください。"
    )
