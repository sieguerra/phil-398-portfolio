from __future__ import annotations

import threading
import traceback
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.experiments.week1 import bert_extract, word2vec_model
from app.experiments.week1.bert_extract import PRIMARY_LAYER
from app.experiments.week1.dataset import sentences_as_dicts
from app.experiments.week1 import runner

router = APIRouter(prefix="/week1", tags=["week1"])

_prep_lock = threading.Lock()
_prep_state: dict[str, Any] = {
    "status": "idle",
    "message": "",
    "target": None,
    "error": None,
}


class PrepareBody(BaseModel):
    model: str = Field(description="bert | word2vec | both")


class StartBody(BaseModel):
    bert_layer: int = PRIMARY_LAYER


@router.get("/dataset")
def get_dataset() -> dict[str, Any]:
    rows = sentences_as_dicts()
    return {"version": "week1-main-v1", "count": len(rows), "sentences": rows}


@router.get("/models/status")
def models_status() -> dict[str, Any]:
    with _prep_lock:
        prep = dict(_prep_state)
    return {
        "bert": bert_extract.bert_status(),
        "word2vec": word2vec_model.word2vec_status(),
        "preparation": prep,
        "week1_uses": "local Hugging Face BERT + Gensim Word2Vec only",
        "remote_llm": "Not used for Week 1. Configure later under Settings for future weeks.",
    }


def _run_prepare(which: str) -> None:
    messages: list[str] = []

    def cb(msg: str) -> None:
        messages.append(msg)
        with _prep_lock:
            _prep_state["message"] = msg

    try:
        with _prep_lock:
            _prep_state.update(
                {"status": "running", "target": which, "error": None, "message": "Starting…"}
            )
        if which in {"word2vec", "both"}:
            word2vec_model.prepare_word2vec(cb)
        if which in {"bert", "both"}:
            bert_extract.prepare_bert(cb)
        with _prep_lock:
            _prep_state.update(
                {
                    "status": "ready",
                    "message": "Preparation finished.",
                    "error": None,
                }
            )
    except Exception as exc:  # noqa: BLE001
        with _prep_lock:
            _prep_state.update(
                {
                    "status": "failed",
                    "message": "Preparation failed",
                    "error": f"{exc}",
                    "traceback": traceback.format_exc(),
                }
            )


@router.post("/models/prepare")
def prepare_models(body: PrepareBody) -> dict[str, Any]:
    which = body.model.lower().strip()
    if which not in {"bert", "word2vec", "both"}:
        raise HTTPException(400, "model must be bert, word2vec, or both")
    with _prep_lock:
        if _prep_state["status"] == "running":
            raise HTTPException(409, "Preparation already running")
    thread = threading.Thread(
        target=_run_prepare, args=(which,), daemon=True, name=f"prepare-{which}"
    )
    thread.start()
    return {"status": "started", "model": which}


@router.post("/runs")
def start_run(body: StartBody | None = None) -> dict[str, Any]:
    layer = body.bert_layer if body else PRIMARY_LAYER
    return runner.start_experiment(bert_layer=layer)


@router.get("/runs")
def runs() -> dict[str, Any]:
    return {"runs": runner.list_runs()}


@router.get("/runs/{run_id}")
def run_detail(run_id: str) -> dict[str, Any]:
    data = runner.get_run(run_id)
    if not data:
        raise HTTPException(404, "Run not found")
    return data


@router.get("/runs/{run_id}/progress")
def run_progress(run_id: str) -> dict[str, Any]:
    data = runner.get_job_progress(run_id)
    if not data:
        raise HTTPException(404, "Run not found")
    return data
