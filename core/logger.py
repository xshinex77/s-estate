# core/logger.py
"""
LOGGER
------
S-Estate の判断事実を静かに残す。

・入力原文は保存しない（ハッシュ化のみ）
・生成可否・理由・代替案を記録
・プロジェクトルート基準で必ず logs に保存
・呼び出し側のミスでシステムを落とさない
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional, Any

# =================================================
# PATH
# =================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "decisions.jsonl"


# =================================================
# INTERNAL
# =================================================

def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# =================================================
# PUBLIC API
# =================================================

def log_decision(
    text: str = "",
    allowed: bool = False,
    reason: str = "",
    alternative: Optional[str] = None,
    **_ignore: Any,   # 将来拡張・誤呼び出し吸収用
) -> None:
    """
    判断ログを1行JSONで保存する。

    ✔ 位置引数 / キーワード引数 両対応
    ✔ 呼び出し側の実装ミスで例外を出さない
    ✔ 失敗してもメイン処理を止めない
    """

    try:
        record = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "text_hash": _hash_text(text) if text else None,
            "allowed": bool(allowed),
            "reason": str(reason),
            "alternative": alternative,
        }

        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    except Exception:
        # 🚫 ログ失敗でシステムを止めない（最重要）
        pass
