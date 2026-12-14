"""Общий слой сценариев приложения"""
import logging
import tempfile
import time
from pathlib import Path
from sqlalchemy.orm import Session
from app.config import MAX_FILE_MB, MODEL
from app.db.models import History
from app.db.session import Base, SessionLocal, engine
from app.services import extract, llm, pipeline

log = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {
    ".docx", ".pdf", ".txt", ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"
}


class UseCaseError(ValueError):
    """Ожидаемая ошибка ввода"""


class EmptyTextError(UseCaseError):
    pass


class UnsupportedFileError(UseCaseError):
    pass


class FileTooLargeError(UseCaseError):
    pass


class NoTextError(UseCaseError):
    pass


class FileReadError(UseCaseError):
    pass

# проверяет что текст не пустой
def analyze_text(text: str, model: str = MODEL) -> dict:
    if not text or not text.strip():
        raise EmptyTextError("Пустой текст")
    return pipeline.run(text, model)

# вспомогательная функция сохраняет обработку в таблицу History
def _record_history(*, db: Session | None, mode: str, source: str, model: str, original: str, result: str, duration_ms: int) -> None:
    own_session = db is None
    session = db
    try:
        if own_session:
            Base.metadata.create_all(engine)
            session = SessionLocal()
        assert session is not None
        session.add(
            History(
                mode=mode,
                source=source,
                model=model,
                original=original,
                result=result,
                duration_ms=duration_ms,
            )
        )
        session.commit()
    except Exception as error:
        if session is not None:
            session.rollback()
        log.warning("Не удалось сохранить историю (%s).", type(error).__name__)
    finally:
        if own_session and session is not None:
            session.close()

# основной обработчик сценарий, считает длительность в секундах и записывает результат в историю
def process_text(text: str, *, model: str = MODEL, mode: str = "correct", style: str = "concise", source: str = "text", db: Session | None = None, ) -> dict:
    if not text or not text.strip():
        raise EmptyTextError("Пустой текст")
    if mode not in {"correct", "stylize"}:
        raise UseCaseError("Неизвестный режим обработки")

    started = time.perf_counter()
    if mode == "correct":
        result = analyze_text(text, model)
    else:
        corrected = llm.stylize_text(text, model, style)
        changes = [
            {"was": was, "now": now, "type": llm._label(was, now)}
            for was, now in llm._diff(text, corrected)
        ]
        result = {
            "original": text,
            "corrected": corrected,
            "changes": changes,
            "errors_found": len(changes),
        }

    duration_ms = int((time.perf_counter() - started) * 1000)
    _record_history(
        db=db,
        mode=mode,
        source=source,
        model=model,
        original=text,
        result=result["corrected"],
        duration_ms=duration_ms,
    )
    return {**result, "duration_ms": duration_ms}

# принимает имя файла и его содержание в виде байтов
def process_file_bytes(filename: str, data: bytes, *, model: str = MODEL, db: Session | None = None,) -> dict:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileError(f"Формат {ext or '?'} не поддерживается")

    max_bytes = max(0, MAX_FILE_MB) * 1024 * 1024
    if len(data) > max_bytes:
        raise FileTooLargeError(f"Файл больше {MAX_FILE_MB} МБ")

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"upload{ext}"
        path.write_bytes(data)
        try:
            original = extract.read_any(str(path)).strip()
        except Exception as error:
            raise FileReadError(f"Не удалось прочитать файл: {error}") from error

    if not original:
        raise NoTextError("В файле не найден текст")
    return process_text(original, model=model, source="file", db=db)

# принимает путь к файлу, проверяет расширение и читает не больше лимита
def process_file_path(path: str, *, model: str = MODEL) -> dict:
    file_path = Path(path)
    ext = file_path.suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileError(f"Формат {ext or '?'} не поддерживается")

    max_bytes = max(0, MAX_FILE_MB) * 1024 * 1024
    try:
        with file_path.open("rb") as file:
            data = file.read(max_bytes + 1)
    except OSError as error:
        raise FileReadError(f"Не удалось прочитать файл: {error}") from error
    if len(data) > max_bytes:
        raise FileTooLargeError(f"Файл больше {MAX_FILE_MB} МБ")

    return process_file_bytes(file_path.name, data, model=model)
