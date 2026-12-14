import tempfile
import time
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import text as sql
from sqlalchemy.orm import Session

from app.config import MAX_FILE_MB, MODEL
from app.db.models import History
from app.db.session import SessionLocal
from app.services import extract, llm, pipeline
from app.schemas import CorrectionResponse, StylizeRequest, TextRequest 

router = APIRouter(prefix="/api")
ALLOWED = {".docx", ".pdf", ".txt", ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _save(db: Session, source: str, original: str, result: str, started: float, mode: str = "correct") -> int:
    ms = int((time.time() - started) * 1000) # длительность опперации
    try:
        db.add(History(mode=mode, source=source, model=MODEL,
                       original=original, result=result, duration_ms=ms))
        db.commit()
    except Exception:
        db.rollback()
    return ms


@router.post("/correct", response_model=CorrectionResponse)
def correct(req: TextRequest, db: Session = Depends(get_db)):
    if not req.text.strip():
        raise HTTPException(400, "Пустой текст")
    started = time.time()
    try:
        if req.mode == "stylize":
            corrected = llm.stylize_text(req.text, MODEL)
            changes = [
                {"was": was, "now": now, "type": llm._label(was, now)}
                for was, now in llm._diff(req.text, corrected)
            ]
            data = {
                "original": req.text,
                "corrected": corrected,
                "changes": changes,
                "errors_found": len(changes),
            }
        else:
            data = pipeline.run(req.text)
    except llm.OllamaError as e:
        raise HTTPException(503, str(e))
    ms = _save(db, "text", req.text, data["corrected"], started, mode=req.mode)
    if not req.show_changes:
        data["changes"] = []
    return CorrectionResponse(**data, duration_ms=ms)

@router.post("/stylize", response_model=CorrectionResponse)
def stylize(req: StylizeRequest, db: Session = Depends(get_db)):
    if not req.text.strip():
        raise HTTPException(400, "Пустой текст")
    
    started = time.time()
    try:
        styled = llm.stylize_text(req.text, MODEL) # вызов функции стилизации
    except llm.OllamaError as error:
        raise HTTPException(503, str(error)) from error
    
    changes = [
        {"was": was, "now": now, "type": llm._label(was, now),}
        for was, now in llm._diff(req.text, styled) # сравнить исходную и новую версии
    ]
    
    ms = _save(db, "text", req.text, styled, started, mode="stylize",)
    
    return CorrectionResponse(
        original=req.text,              # что пришло в API
        corrected=styled,                 # итогавая версия
        changes=changes,                # список изменений
        errors_found=len(changes),      # количество отличий
        duration_ms=ms,                 # время выполнения
    )

@router.post("/correct/file", response_model=CorrectionResponse)
def correct_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED:
        raise HTTPException(400, f"Формат {ext or '?'} не поддерживается")
    max_bytes = max(0, MAX_FILE_MB) * 1024 * 1024
    data = file.file.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise HTTPException(413, f"Файл больше {MAX_FILE_MB} МБ")

    started = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"upload{ext}"
        path.write_bytes(data)
        try:
            original = extract.read_any(str(path)).strip()
        except Exception as e:
            raise HTTPException(422, f"Не удалось прочитать файл: {e}")
    if not original:
        raise HTTPException(422, "В файле не найден текст")

    try:
        result = pipeline.run(original)
    except llm.OllamaError as e:
        raise HTTPException(503, str(e))
    ms = _save(db, "file", original, result["corrected"], started)
    return CorrectionResponse(**result, duration_ms=ms)


@router.get("/history")
def history(limit: int = 20, db: Session = Depends(get_db)):
    rows = db.query(History).order_by(History.id.desc()).limit(limit).all()
    return [{"id": r.id, "created_at": r.created_at, "source": r.source,
             "duration_ms": r.duration_ms} for r in rows]


@router.get("/history/{item_id}")
def history_item(item_id: int, db: Session = Depends(get_db)):
    r = db.get(History, item_id)
    if not r:
        raise HTTPException(404, "Не найдено")
    return {"id": r.id, "original": r.original, "result": r.result, "model": r.model}


@router.get("/models")
def models():
    return llm.list_models()


@router.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(sql("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    return {"ollama": bool(llm.list_models()), "db": db_ok}