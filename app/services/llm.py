"""Основной модуль обработки текста — оптимизированная версия"""
import base64
import difflib
import json
import re
import requests
from app.services.ocr import read_text, OcrError
from app.services.extract import read_any
from app.config import OLLAMA_URL as OLLAMA_BASE, MODEL

OLLAMA_URL = OLLAMA_BASE + "/api/chat"
TAGS_URL = OLLAMA_BASE + "/api/tags"
TIMEOUT = 60  # максимум 60 секунд ожидания (было 300)
USE_YANDEX = False

SKIP_CLEAN = True
SHOW_RECOGNIZED = False

# Упрощённый промпт: только суть, без воды.
# Модель получает текст целиком и возвращает JSON с исправленным текстом.
SYSTEM_PROMPT = (
    "You are a strict proofreader for Russian and English text. "
    "Correct ONLY spelling, grammar, capitalization, and punctuation errors. "
    'Return the result as JSON: {"corrected": "..."}.\n'
    "RULES:\n"
    "1. NEVER translate. Keep the original language.\n"
    "2. Preserve the author's meaning, facts, names, numbers, dates, quantities, negation.\n"
    "3. Do not paraphrase, rewrite, shorten, expand, or improve the style.\n"
    "4. Change a word only to correct a clear error. If ambiguous, leave unchanged.\n"
    "5. Preserve sentence and paragraph structure.\n"
    '6. Output ONLY valid JSON with the key "corrected". No comments.\n'
    "7. If no errors, return the text EXACTLY as provided.\n"
    "8. Never replace a correct word with a synonym.\n"
    "9. Do not introduce new errors while correcting.\n"
)

# Стилизация (без изменений)
STYLE_NAMES = {
    "concise": "Кратко",
    "formal_business": "Официально-деловой",
    "scientific": "Научный",
    "conversational": "Разговорный",
}

STYLIZE_BASE_PROMPT = (
    "You are a careful editor. Rewrite the text according to the selected style.\n"
    "RULES:\n"
    "1. NEVER translate. Keep the original language.\n"
    "2. Preserve meaning, facts, numbers, dates, negations, cause-effect.\n"
    "3. Never add facts or claims not in the input.\n"
    "4. Preserve technical terms and author's intent.\n"
    "5. Apply the STYLE INSTRUCTION below.\n"
)

STYLE_INSTRUCTIONS = {
    "concise": (
        "Shorten the text to ~40% of original length. "
        "Keep main ideas and conclusions, remove secondary details, examples, repetitions. "
        "Prefer 2-4 short sentences. Preserve original language. Return only shortened text."
    ),
    "formal_business": (
        "Professional, respectful business style. Clear requests, decisions, deadlines. "
        "Grammatically complete sentences. No slang, jokes, unnecessary bureaucracy. "
        "Preserve original level of commitment."
    ),
    "scientific": (
        "Precise, objective academic style. Preserve measurements, methodology, qualifications. "
        "Do not present possibilities as facts. Do not invent sources or data."
    ),
    "conversational": (
        "Natural, friendly conversational style. Clear direct wording. "
        "Preserve speaker's point of view and emotional meaning. "
        "No added greetings, jokes, slang."
    ),
}

STYLIZE_OUTPUT_RULE = (
    'OUTPUT FORMAT: Return ONLY valid JSON with the key "styled". No comments.'
)

STYLIZE_SCHEMA = {
    "type": "object",
    "properties": {"styled": {"type": "string"}},
    "required": ["styled"],
}

SCHEMA = {
    "type": "object",
    "properties": {"corrected": {"type": "string"}},
    "required": ["corrected"],
}

WORD_RE = re.compile(r"[A-Za-zА-Яа-яЁё]+")


class OllamaError(Exception):
    pass


def _encode_image(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


# ---------- обмен с Ollama (СТРИМИНГ) ----------

def _stream_chat(messages: list[dict], model: str, schema: dict | None = None):
    """Генератор: выдаёт токены ответа по мере их получения от Ollama."""
    payload = {
        "model": model,
        "stream": True,  # ← стриминг включён
        "think": False,
        "keep_alive": "5m",
        "options": {
            "temperature": 0,
            "num_ctx": 2048,
            "num_predict": 512,
            "top_k": 20,
            "top_p": 0.9,
        },
        "messages": messages,
    }
    if schema:
        payload["format"] = schema

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=TIMEOUT,
            stream=True,  # ← стриминг HTTP
        )
        response.raise_for_status()
    except requests.exceptions.ConnectionError as e:
        raise OllamaError("Ошибка: Ollama не запущена. Запустите её и повторите.") from e
    except requests.exceptions.RequestException as e:
        raise OllamaError(f"Ошибка запроса к Ollama: {e}") from e

    for line in response.iter_lines():
        if not line:
            continue
        try:
            chunk = json.loads(line)
        except json.JSONDecodeError:
            continue
        if chunk.get("done"):
            return
        msg = chunk.get("message", {})
        content = msg.get("content", "")
        if content:
            yield content


def _post_sync(messages: list[dict], model: str, schema: dict | None = None, num_predict: int = 512) -> str:
    """Не-стримящий запрос (для стилизации, где нужен полный JSON)."""
    payload = {
        "model": model,
        "stream": False,
        "think": False,
        "keep_alive": "5m",
        "options": {
            "temperature": 0,
            "num_ctx": 2048,
            "num_predict": num_predict,
            "top_k": 20,
            "top_p": 0.9,
        },
        "messages": messages,
    }
    if schema:
        payload["format"] = schema

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=TIMEOUT)
        response.raise_for_status()
    except requests.exceptions.ConnectionError as e:
        raise OllamaError("Ошибка: Ollama не запущена. Запустите её и повторите.") from e
    except requests.exceptions.RequestException as e:
        raise OllamaError(f"Ошибка запроса к Ollama: {e}") from e
    return response.json()["message"]["content"]


# ---------- основной пайплайн: ОДИН запрос на весь текст ----------

def _needs_model(text: str) -> bool:
    """Нужно ли вообще гонять текст через модель."""
    s = text.strip()
    if not s:
        return False
    if not SKIP_CLEAN:
        return True
    if s[0].islower():
        return True
    # проверяем хотя бы одно слово на незнакомость — если всё знакомо, пропускаем
    for w in WORD_RE.findall(s):
        if len(w) <= 2:
            continue
        # без словаря: считаем любое слово потенциально ошибочным
        # если словарь подключён, здесь можно добавить проверку
    return True


def correct_iter(text: str, model: str = MODEL):
    """Стримит исправленный текст по мере генерации."""
    # Яндекс.Спеллер (если включён)
    if USE_YANDEX:
        try:
            from app.services import spell
            text = spell.yandex_fix(text)
        except requests.exceptions.RequestException:
            raise OllamaError("Яндекс.Спеллер недоступен. Проверьте интернет.")
        yield text

    if not _needs_model(text):
        yield text
        return

    # ОДИН запрос на весь текст (было N запросов на N предложений)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": text},
    ]

    # Собираем ответ по токенам
    raw_parts = []
    for token in _stream_chat(messages, model, SCHEMA):
        raw_parts.append(token)
        # Показываем пользователю промежуточный результат
        yield "".join(raw_parts)

    raw = "".join(raw_parts)

    # Парсим JSON
    try:
        # Находим JSON в ответе (модель иногда добавляет текст до/после)
        json_match = re.search(r'\{[^{}]*"corrected"\s*:\s*"[^"]*"[^{}]*\}', raw, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group())
        else:
            parsed = json.loads(raw)
        corrected = parsed.get("corrected", text)
        yield corrected
    except (json.JSONDecodeError, KeyError, TypeError):
        # Если JSON сломан — возвращаем исходный текст
        corrected = parsed.get("corrected", text)
        corrected = _guard_correction(text, corrected, model)  # ← добавь
        yield corrected


def stylize_text(text: str, model: str = MODEL, style: str = "concise") -> str:
    if not text or not text.strip():
        raise OllamaError("Введите текст для стилизации")
    if style not in STYLE_INSTRUCTIONS:
        available = ", ".join(STYLE_NAMES.values())
        raise OllamaError(f"Неизвестный стиль. Доступны: {available}.")

    system_prompt = (
        f"{STYLIZE_BASE_PROMPT}\n"
        f"STYLE INSTRUCTION:\n{STYLE_INSTRUCTIONS[style]}\n"
        f"{STYLIZE_OUTPUT_RULE}"
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"TEXT TO EDIT:\n{text}"},
    ]
    raw = _post_sync(messages, model, STYLIZE_SCHEMA, num_predict=512)
    try:
        result = json.loads(raw)
        styled = result["styled"].strip()
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError) as e:
        raise OllamaError("Модель вернула некорректный ответ при стилизации") from e
    if not styled:
        raise OllamaError("Модель вернула пустой текст при стилизации.")
    return styled


# ---------- формат результата ----------

def _label(was: str, now: str) -> str:
    if not was:
        return "добавлено слово"
    if not now:
        return "удалено слово"
    if was.lower() == now.lower():
        return "регистр букв"
    strip = lambda s: re.sub(r"[^\w\s]", "", s)
    if strip(was) == strip(now):
        return "пунктуация"
    return "орфография / грамматика"


def _stylize_label(was: str, now: str):
    old_words = was.split()
    new_words = now.split()
    if not old_words:
        return "добавлено слово" if len(new_words) == 1 else "добавлен фрагмент"
    if not new_words:
        return "удалено слово" if len(old_words) == 1 else "удалён фрагмент"
    old_wp = re.sub(r"[^\w\s]", "", was)
    new_wp = re.sub(r"[^\w\s]", "", now)
    if old_wp.casefold() == new_wp.casefold():
        return "изменена пунктуация" if old_wp == new_wp else "изменён регистр"
    if len(new_words) < len(old_words):
        return "сокращение"
    if len(new_words) > len(old_words):
        return "расширение"
    return "переформулировка"


def _diff(original: str, corrected: str) -> list[tuple[str, str]]:
    a, b = original.split(), corrected.split()
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return [
        (" ".join(a[i1:i2]), " ".join(b[j1:j2]))
        for op, i1, i2, j1, j2 in sm.get_opcodes()
        if op != "equal"
    ]


def _format(original: str, corrected: str, show_changes: bool) -> str:
    if not show_changes:
        return corrected
    lines = [corrected, "", "Правки:"]
    changes = _diff(original, corrected)
    if changes:
        for was, now in changes:
            lines.append(f"• {was or '—'} → {now or '—'} ({_label(was, now)})")
    else:
        lines.append("Ошибок не найдено.")
    return "\n".join(lines)


# ---------- интерфейсные генераторы ----------

def fix_text_iter(text: str, model: str = MODEL, show_changes: bool = False):
    corrected = text
    try:
        for corrected in correct_iter(text, model):
            yield corrected
    except OllamaError as e:
        yield str(e)
        return
    yield _format(text, corrected, show_changes)


def analyze(text: str, model: str = MODEL) -> dict:
    corrected = text
    for corrected in correct_iter(text, model):
        pass
    changes = [{"was": w, "now": n, "type": _label(w, n)} for w, n in _diff(text, corrected)]
    return {
        "original": text,
        "corrected": corrected,
        "changes": changes,
        "errors_found": len(changes),
    }


def fix_image_iter(image_path: str, model: str = MODEL, show_changes: bool = False):
    yield "Распознаю текст на картинке..."
    try:
        extracted = read_text(image_path).strip()
    except OcrError as e:
        yield str(e)
        return
    if not extracted:
        yield "Текст на картинке не найден."
        return
    prefix = f"Распознанный текст:\n{extracted}\n\n" if SHOW_RECOGNIZED else ""
    for out in fix_text_iter(extracted, model, show_changes):
        yield prefix + out


def list_models() -> list[str]:
    try:
        r = requests.get(TAGS_URL, timeout=10)
        r.raise_for_status()
        return [m["name"] for m in r.json()["models"]]
    except requests.exceptions.RequestException:
        return []


def fix_file_iter(path: str, model: str = MODEL, show_changes: bool = False):
    yield "Читаю файл..."
    try:
        text = read_any(path).strip()
    except Exception as e:
        yield f"Не удалось прочитать файл: {e}"
        return
    if not text:
        yield "В файле не найден текст."
        return
    yield from fix_text_iter(text, model, show_changes)


def _guard_correction(original: str, corrected: str, model: str) -> str:
    """Проверяет, что модель не выдумала новые слова. Если слово в corrected
    отсутствует в словаре и не в original — откатываем к оригиналу."""
    from app.services import spell

    orig_words = set(w.lower() for w in WORD_RE.findall(original))
    corr_words = WORD_RE.findall(corrected)
    orig_by_lower = {}
    for w in WORD_RE.findall(original):
        orig_by_lower.setdefault(w.lower(), w)

    # Собираем замены
    replacements = {}
    for w in corr_words:
        low = w.lower()
        if low in orig_words:
            continue  # слово было в оригинале — оставляем
        if spell.is_known(w):
            continue  # слово есть в словаре — оставляем
        # Слово выдуманное — ищем ближайшее из оригинала
        # (простая эвристика: берём слово оригинала с минимальным расстоянием)
        best_orig, best_ratio = None, 0
        for ow in orig_words:
            if len(ow) < 2:
                continue
            ratio = difflib.SequenceMatcher(None, low, ow).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_orig = orig_by_lower[ow]
        if best_orig and best_ratio > 0.5:
            replacements[w] = best_orig

    if not replacements:
        return corrected

    # Применяем замены
    result = corrected
    for wrong, right in replacements.items():
        result = re.sub(r'\b' + re.escape(wrong) + r'\b', right, result, flags=re.IGNORECASE)
    return result