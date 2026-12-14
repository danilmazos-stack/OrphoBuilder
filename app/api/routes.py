"""Модуль обьявляет HTTP маршруты FastAPI"""
import secrets
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.security import APIKeyHeader
from sqlalchemy import text as sql
from sqlalchemy.orm import Session
from app.config import API_KEY, MAX_FILE_MB
from app.db.models import History
from app.db.session import SessionLocal
from app.schemas import CorrectionResponse, StylizeRequest, TextRequest
from app.services import llm, use_cases

router = APIRouter(prefix="/api")
history_api_key = APIKeyHeader(name="X-API-Key", auto_error=False) # создание уникального ключа доступа

# получение сесси базы
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# защита доступа к истории по ключу
def require_history_auth(api_key: str | None = Depends(history_api_key)) -> None:
    if not API_KEY:
        raise HTTPException(503, "Доступ к истории отключён: задайте API_KEY")
    if api_key is None or not secrets.compare_digest(api_key, API_KEY):
        raise HTTPException(401, "Неверный или отсутствующий API-ключ")

# преобразование ошибок ввода
def _raise_input_error(error: use_cases.UseCaseError) -> None:
    if isinstance(error, use_cases.UnsupportedFileError):
        raise HTTPException(400, str(error)) from error
    if isinstance(error, use_cases.FileTooLargeError):
        raise HTTPException(413, str(error)) from error
    if isinstance(error, (use_cases.FileReadError, use_cases.NoTextError)):
        raise HTTPException(422, str(error)) from error
    raise HTTPException(400, str(error)) from error

# создает сессию БД для исправления текста
@router.post("/correct", response_model=CorrectionResponse)
def correct(req: TextRequest, db: Session = Depends(get_db)):
    try:
        data = use_cases.process_text(req.text, mode=req.mode, db=db)
    except llm.OllamaError as error:
        raise HTTPException(503, str(error)) from error
    except use_cases.UseCaseError as error:
        _raise_input_error(error)

    if not req.show_changes:
        data["changes"] = []
    return CorrectionResponse(**data)

# создает сессию БД для стилизации текста
@router.post("/stylize", response_model=CorrectionResponse)
def stylize(req: StylizeRequest, db: Session = Depends(get_db)):
    try:
        data = use_cases.process_text(
            req.text, mode="stylize", style=req.style, db=db
        )
    except llm.OllamaError as error:
        raise HTTPException(503, str(error)) from error
    except use_cases.UseCaseError as error:
        _raise_input_error(error)
    return CorrectionResponse(**data)


@router.post("/correct/file", response_model=CorrectionResponse)
def correct_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename = file.filename or ""
    ext = Path(filename).suffix.lower()
    if ext not in use_cases.ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Формат {ext or '?'} не поддерживается")

    max_bytes = max(0, MAX_FILE_MB) * 1024 * 1024
    data = file.file.read(max_bytes + 1)
    try:
        result = use_cases.process_file_bytes(filename, data, db=db)
    except llm.OllamaError as error:
        raise HTTPException(503, str(error)) from error
    except use_cases.UseCaseError as error:
        _raise_input_error(error)
    return CorrectionResponse(**result)

# возвращает список недавних обработах
@router.get("/history")
def history(
    limit: int = Query(20, ge=1, le=100),
    _auth: None = Depends(require_history_auth),
    db: Session = Depends(get_db),
):
    rows = db.query(History).order_by(History.id.desc()).limit(limit).all()
    return [
        {"id": row.id, "created_at": row.created_at, "source": row.source,
         "duration_ms": row.duration_ms}
        for row in rows
    ]


@router.get("/history/{item_id}")
def history_item(
    item_id: int,
    _auth: None = Depends(require_history_auth),
    db: Session = Depends(get_db),
):
    row = db.get(History, item_id)
    if not row:
        raise HTTPException(404, "Не найдено")
    return {
        "id": row.id,
        "original": row.original,
        "result": row.result,
        "model": row.model,
    }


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
