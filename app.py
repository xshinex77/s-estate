# app.py
"""
S-Estate (Suno-style)
---------------------
INORI → GUARD → GENERATOR → PREVIEW → SELECT → SIGN → ZIP
                               → MARKET → VERIFY → CONTRACT

思想：安全に、早く、形にする。
"""

import os
import json
import uuid
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from core.inori import (
    empty_input_response,
    too_long_input_response,
    MAX_LENGTH,
)
from core.guard import check_before_generate
from core.generator import generate_multiple_plans
from core.logger import log_decision

from core.signer import sign_asset as local_sign_asset
from core.aws_kms_signer import AWSKMSSigningBackend

from core.exporter import export_signed_asset_zip
from core.market import publish_asset, list_assets, get_asset
from core.pricing import make_pricing
from core.royalty import make_royalty_policy
from core.verifier import verify_signed_asset
from core.contract import create_contract, activate_contract

from core.preview_builder import build_preview


# =================================================
# SIGN BACKEND
# =================================================

USE_KMS = os.getenv("USE_KMS") == "1"

_kms = None
if USE_KMS:
    key_id = os.getenv("KMS_KEY_ID", "")
    if not key_id:
        raise RuntimeError("USE_KMS=1 requires KMS_KEY_ID")
    _kms = AWSKMSSigningBackend(
        key_id=key_id,
        region=os.getenv("KMS_REGION", "ap-northeast-1"),
    )


def sign_asset(asset: dict) -> dict:
    if _kms:
        canonical = json.dumps(asset, ensure_ascii=False, sort_keys=True)
        s = _kms.sign(canonical)
        return {
            "asset_hash": s["asset_hash"],
            "signature": s["signature"],
            "public_key": s["public_key"],
            "payload": asset,
        }

    s = local_sign_asset(asset)
    return {
        "asset_hash": s.asset_hash,
        "signature": s.signature,
        "public_key": s.public_key,
        "payload": s.payload,
    }


# =================================================
# APP
# =================================================

app = FastAPI(
    title="S-Estate",
    description="安全に、早く、形にする。",
    version="1.2.2",
)

# ---- PREVIEW STATIC ----
PREVIEW_ROOT = Path("preview")
PREVIEW_RUNS = PREVIEW_ROOT / "runs"
PREVIEW_RUNS.mkdir(parents=True, exist_ok=True)

app.mount(
    "/preview",
    StaticFiles(directory=str(PREVIEW_ROOT), html=True),
    name="preview",
)


# =================================================
# MODELS
# =================================================

class InoriInput(BaseModel):
    text: str


class SelectInput(BaseModel):
    plan_id: str
    structure: dict


class PublishInput(BaseModel):
    title: str
    tags: list[str]
    pricing_type: str
    amount: int = 0
    period: str | None = None
    allow_resale: bool = False
    allow_rentout: bool = False
    royalty_rate: int = 0
    max_generations: int | None = None
    signed_asset: dict


class ContractInput(BaseModel):
    asset_id: str
    contract_type: str
    term: str | None = None


# =================================================
# INORI → GENERATE → PREVIEW（★Suno瞬間）
# =================================================

@app.post("/inori")
def inori(input: InoriInput):
    text = input.text.strip()

    if not text:
        return empty_input_response().__dict__

    if len(text) > MAX_LENGTH:
        return too_long_input_response().__dict__

    guard = check_before_generate(text)
    if not guard.allowed:
        log_decision(
            text=text,
            allowed=False,
            reason=guard.reason,
            alternative=guard.safe_alternative,
        )
        return {
            "ok": False,
            "message": guard.reason,
            "alternative": guard.safe_alternative,
        }

    # ---- GENERATE ----
    plans = generate_multiple_plans(text)

    # ---- PREVIEW BUILD ----
    preview_id = uuid.uuid4().hex[:8]
    preview_dir = PREVIEW_RUNS / preview_id

    build_preview(
        preview_dir=str(preview_dir),
        prompt=text,
        plans=[p.__dict__ for p in plans],
    )

    log_decision(
        text=text,
        allowed=True,
        reason="generated_with_preview",
        alternative=None,
    )

    return {
        "ok": True,
        "plans": [p.__dict__ for p in plans],
        "preview_url": f"/preview/runs/{preview_id}/index.html",
    }


# =================================================
# SELECT / SIGN
# =================================================

@app.post("/select")
def select(input: SelectInput):
    asset = {
        "type": "S-Estate System Skeleton",
        "plan_id": input.plan_id,
        "structure": input.structure,
        "license": "non-transferable-unless-signed",
    }

    signed = sign_asset(asset)

    log_decision(
        text=f"select:{input.plan_id}",
        allowed=True,
        reason="signed",
        alternative=None,
    )

    return {"ok": True, "signed_asset": signed}


# =================================================
# EXPORT
# =================================================

@app.post("/export")
def export(signed_asset: dict):
    return FileResponse(
        export_signed_asset_zip(signed_asset),
        filename="S-Estate-Asset.zip",
        media_type="application/zip",
    )


# =================================================
# MARKET
# =================================================

@app.post("/market/publish")
def market_publish(input: PublishInput):
    pricing = make_pricing(
        input.pricing_type,
        input.amount,
        period=input.period,
    )

    royalty = make_royalty_policy(
        input.allow_resale,
        input.allow_rentout,
        input.royalty_rate,
        input.max_generations,
    )

    rec = publish_asset(
        signed_asset={
            **input.signed_asset,
            "royalty_policy": royalty,
            "generation": 0,
        },
        title=input.title,
        tags=input.tags,
        pricing=pricing,
    )

    return {"ok": True, "asset": rec}


@app.get("/market/list")
def market_list():
    return {"ok": True, "assets": list_assets()}


@app.get("/market/get/{asset_id}")
def market_get(asset_id: str):
    rec = get_asset(asset_id)
    if not rec:
        return {"ok": False}

    s = rec["signed_asset"]
    verified = verify_signed_asset(
        s["payload"],
        s["signature"],
        s["public_key"],
        s["asset_hash"],
    )

    return {"ok": True, "asset": rec, "verified": verified}


# =================================================
# CONTRACT
# =================================================

@app.post("/contract/request")
def contract_request(input: ContractInput):
    return {
        "ok": True,
        "contract": create_contract(
            input.asset_id,
            input.contract_type,
            input.term,
        ),
    }


@app.post("/contract/activate")
def contract_activate(contract: dict):
    return {"ok": True, "contract": activate_contract(contract)}


# =================================================
# ROOT
# =================================================

@app.get("/")
def root():
    return {
        "service": "S-Estate",
        "message": "安全に、早く、形にする。",
    }
