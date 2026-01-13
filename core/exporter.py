# core/exporter.py
"""
EXPORTER
--------
署名済み S-Estate アセットを
・JSON
・README
・LICENSE
・検証CLI（任意）
に分解し、ZIPとして出力する。

目的：
・売買・賃貸・保管にそのまま使える成果物を生成
・人が読める／機械が検証できる
・標準モードの気軽さを壊さない
・第三者検証を「任意」で可能にする
"""

import json
import zipfile
import tempfile
import os
from datetime import datetime
from typing import Dict


def export_signed_asset_zip(signed_asset: Dict) -> str:
    """
    署名済みアセットを ZIP にして返す（ファイルパス）
    """

    tmp_dir = tempfile.mkdtemp(prefix="s_estate_")
    zip_path = os.path.join(tmp_dir, "S-Estate-Asset.zip")

    # -------------------------------------------------
    # JSON 本体
    # -------------------------------------------------
    asset_json = json.dumps(
        signed_asset,
        ensure_ascii=False,
        indent=2,
    )

    meta_json = json.dumps(
        {
            "exported_at": datetime.utcnow().isoformat() + "Z",
            "asset_hash": signed_asset.get("asset_hash"),
            "service": "S-Estate",
            "note": "このファイルは自動生成されました。",
        },
        ensure_ascii=False,
        indent=2,
    )

    # -------------------------------------------------
    # README / LICENSE（人向け）
    # -------------------------------------------------
    readme = (
        "# S-Estate Asset\n\n"
        "このZIPは、S-Estateによって生成された\n"
        "安全なシステム構造の成果物です。\n\n"
        "## 含まれるもの\n"
        "- asset.json : 署名付きシステム構造\n"
        "- meta.json  : 生成・検証用メタ情報\n"
        "- LICENSE.txt: 利用条件\n"
        "- cli/verify_asset.py : 署名検証用CLI（任意）\n\n"
        "※ 危険な機能や実装コードは含まれていません。\n"
        "※ CLIは使用しなくても問題ありません。\n"
    )

    license_text = (
        "S-Estate License\n\n"
        "本成果物は、S-Estateにより提供されます。\n"
        "個人利用・学習目的での利用は許可されます。\n"
        "再配布・転売・商用利用は、\n"
        "明示的な許可なしに禁止されます。\n"
    )

    # -------------------------------------------------
    # ZIP 作成
    # -------------------------------------------------
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("asset.json", asset_json)
        z.writestr("meta.json", meta_json)
        z.writestr("README.md", readme)
        z.writestr("LICENSE.txt", license_text)

        # ---- 検証CLI（存在すれば同梱・なければ無視） ----
        base_dir = os.path.dirname(os.path.dirname(__file__))
        cli_path = os.path.join(base_dir, "cli", "verify_asset.py")
        cli_readme = os.path.join(base_dir, "cli", "README_VERIFY.md")

        if os.path.exists(cli_path):
            z.write(cli_path, arcname="cli/verify_asset.py")

        if os.path.exists(cli_readme):
            z.write(cli_readme, arcname="cli/README_VERIFY.md")

    return zip_path
