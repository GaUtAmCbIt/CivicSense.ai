from fastapi import FastAPI, HTTPException
import os
import json
import re
from pathlib import Path

from backend.app.rag import answer_question

app = FastAPI()

STATE = {}
ROOT_DIR = Path(__file__).resolve().parent.parent
STATE_FILE = Path(os.getenv("PROD_DOCUMENT_STATE", ROOT_DIR / "backend_state.json"))


def _extract_doc_info(records: list[dict[str, str]]) -> dict[str, str | None]:
    joined_preview = "\n".join(record.get("text", "") for record in records[:5])

    source_match = re.search(r"SOURCE_URL:\s*(\S+)", joined_preview)
    source_url = source_match.group(1) if source_match else None

    title = None
    if source_url:
        title = source_url.rstrip("/").split("/")[-1].replace("_", " ")

    summary_lines = []
    for line in joined_preview.splitlines():
        cleaned = line.strip().lstrip("-").strip()
        if cleaned.startswith("ANALYSIS_REPORT:"):
            cleaned = cleaned.replace("ANALYSIS_REPORT:", "", 1).strip()
        if cleaned and cleaned not in {"SUMMARY_DATA:", "[EXTRACTED_KEY_INSIGHTS]"}:
            if not cleaned.startswith(("DOCUMENT_TYPE:", "SOURCE_URL:", "VECTOR_TAGS:")):
                summary_lines.append(cleaned)
        if len(summary_lines) >= 3:
            break

    summary = " ".join(summary_lines) if summary_lines else None
    return {"title": title, "source_url": source_url, "summary": summary}


def _save_state() -> None:
    if "records" not in STATE:
        return

    payload = {
        "filename": STATE.get("filename"),
        "records": STATE["records"],
        "title": STATE.get("title"),
        "source_url": STATE.get("source_url"),
        "summary": STATE.get("summary"),
    }
    with open(STATE_FILE, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False)


def _load_state() -> None:
    if not STATE_FILE.exists():
        return

    with open(STATE_FILE, "r", encoding="utf-8") as handle:
        payload = json.load(handle)

    records = payload.get("records") or []
    if records:
        info = _extract_doc_info(records)
        STATE["records"] = records
        STATE["filename"] = payload.get("filename", "Configured PDF")
        STATE["title"] = payload.get("title") or info["title"]
        STATE["source_url"] = payload.get("source_url") or info["source_url"]
        STATE["summary"] = payload.get("summary") or info["summary"]


_load_state()

@app.get("/health")
async def health_check():
    return {
        "ok": True,
        "has_document": "records" in STATE,
    }


@app.post("/upload")
async def upload_pdf():
    raise HTTPException(
        status_code=403,
        detail="Uploads are disabled in the deployed application. The assistant uses a preloaded document.",
    )

@app.post("/ask")
async def ask_question(question: str, audience: str = "general"):
    if "records" not in STATE:
        raise HTTPException(status_code=500, detail="No preloaded document is available on the server.")

    try:
        answer = answer_question(question, STATE["records"], audience)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate answer: {exc}") from exc

    return {"answer": answer}


@app.get("/status")
async def get_status():
    return {
        "has_document": "records" in STATE,
        "filename": STATE.get("filename"),
        "chunks": len(STATE.get("records", [])),
        "title": STATE.get("title"),
        "source_url": STATE.get("source_url"),
        "summary": STATE.get("summary"),
        "upload_enabled": False,
    }
