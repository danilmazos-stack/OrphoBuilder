"""Фронтенд приложения"""
import gradio as gr
from app.services.llm import fix_text_iter, fix_image_iter, fix_file_iter, list_models, MODEL
from app.services.llm import analyze, OllamaError
import difflib
import re
import os
from app.services import llm
from app.ui.ui_config import CUSTOM_CSS, EXAMPLES, MODEL_DESCRIPTIONS, APP_THEME, LAUNCH_JS


def get_models():
    models = list_models()
    return models if models else [MODEL]

def get_model_choices(models):
    choices = []
    for model_name in models:
        description = MODEL_DESCRIPTIONS.get(model_name.lower())
        label = f"{model_name} ({description})" if description else model_name
        choices.append((label, model_name))
    return choices

def process_json(text, model):
    if not text or not text.strip():
        return {}
    try:
        return analyze(text, model)
    except OllamaError as e:
        return {"error": str(e)}

def toggle_json(text, model, currently_shown):
    if currently_shown:
        return None, gr.update(value="Показать JSON"), False
    result = process_json(text, model)
    return result, gr.update(value="Скрыть JSON"), True

def process_text(text, model, show_changes):
    if not text or not text.strip():
        yield "Введите текст."
        return
    yield from fix_text_iter(text, model, show_changes)


def process_image(image_path, model, show_changes):
    if not image_path:
        yield "Загрузите картинку."
        return
    yield from fix_image_iter(image_path, model, show_changes)

def process_file(path, model, show_changes):
    if not path:
        yield "Загрузите файл."
        return
    yield from fix_file_iter(path, model, show_changes)

def make_segments(text, highlighted=None, category="Исправлено"):
    highlighted = highlighted or set()
    segments = []
    cursor = 0
    
    for index, match in enumerate(re.finditer(r"\S+", text)):
        if cursor < match.start():
            segments.append((text[cursor:match.start()], None))
            
        segment_category = category if index in highlighted else None
        segments.append((match.group(), segment_category))
        cursor = match.end()
        
    if cursor < len(text):
        segments.append((text[cursor:], None))
    return segments

def correct_text_and_store(text, model):
    if not text or not text.strip():
        return (
            [("Введите текст.", None)],
            None,
            None,
            None,
            None,
            gr.update(interactive=False, value="Показать изменения"),
            False,
            gr.update(interactive=False),
            None,
            gr.update(interactive=False, value="", icon="icon/undo.png"),
            "correct",
        )
    results = list(fix_text_iter(text, model, False))
    corrected = results[-1]
    if corrected.startswith(("Ошибка:", "Яндекс.Спеллер недоступен")):
        return (
            [(corrected, None)],
            None,
            None,
            None,
            None,
            gr.update(interactive=False, value="Показать изменения"),
            False,
            gr.update(interactive=False),
            None,
            gr.update(interactive=False, value="", icon="icon/undo.png"),
            "correct",
        )

    return (
        make_segments(corrected),
        text,
        corrected,
        corrected,
        text,
        gr.update(interactive=True, value="Показать изменения"),
        False,
        gr.update(interactive=True),
        None,
        gr.update(interactive=False, value="", icon="icon/undo.png"),
        "correct",
    )

def correct_image_and_store(image_path, model):
    if not image_path:
        return [("Загрузите картинку.", None)], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"
    try:
        original = llm.read_text(image_path).strip()
    except llm.OcrError as e:
        return [(str(e), None)], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"
    if not original:
        return [("Текст на картинке не найден.", None)], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"
    
    results = list(fix_text_iter(original, model, False))
    corrected = results[-1]
    if corrected.startswith(("Ошибка:", "Яндекс.Спеллер недоступен")):
        return [(corrected, None)], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"
    
    return make_segments(corrected), original, corrected, corrected, original, gr.update(interactive=True, value="Показать изменения"), False, gr.update(interactive=True), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"

def correct_file_and_store(path, model):
    if not path:
        return [("Загрузите файл.", None)], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"
    try:
        original = llm.read_any(path).strip()
    except Exception as e:
        return [(f"Не удалось прочитать файл: {e}", None)], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"
    if not original:
        return [("В файле не найден текст.", None)], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"
    results = list(fix_text_iter(original, model, False))
    corrected = results[-1]
    if corrected.startswith(("Ошибка:", "Яндекс.Спеллер недоступен")):
        return [(corrected, None)], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"
    return make_segments(corrected), original, corrected, corrected, original, gr.update(interactive=True, value="Показать изменения"), False, gr.update(interactive=True), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"

def stylize_text_and_store(text, model, style):
    if not text or not text.strip():
        return (
            [("Сначала получите исправленный текст.", None)], 
            None, 
            None, 
            gr.update(interactive=False), 
            False,
            "style",
            None,
            gr.update(interactive=False, value="", icon="icon/undo.png"),
            )
    try:
        styled = llm.stylize_text(text, model, style)
    except llm.OllamaError as error:
        return (
            [(str(error), None)],
            None,
            None,
            gr.update(interactive=False),
            False,
            "style",
            None,
            gr.update(interactive=False, value="", icon="icon/undo.png"),
        )
    return (
        make_segments(styled),
        text,
        styled,
        gr.update(interactive=True, value="Показать изменения"),
        False,
        "style",
        styled,
        gr.update(interactive=True, value="", icon="icon/undo.png"),
    )

def stylize_image_and_store(text, model, style):
    return stylize_text_and_store(text, model, style)

def stylize_file_and_store(text, model, style):
    return stylize_text_and_store(text, model, style)

def toggle_stylized_result(style_source, styled_text, raw_original, mode):
    """Переключает стилизованный и исходный текст"""
    
    if not style_source or not styled_text:
        return (
            [("Сначала стилизуйте текст.", None)],
            None,
            None,
             gr.update(interactive=False, value="Показать изменения"),
            False,
            "correct",
            gr.update(interactive=False, value="", icon="icon/undo.png")
        )

    if mode == "style":
        # до стилизации
        text = style_source
        original = raw_original
        corrected = style_source
        next_mode = "correct"
        icon_path = "icon/redo.png"
    else:
        # после стилизации
        text = styled_text
        original = style_source
        corrected = styled_text
        next_mode = "style"
        icon_path = "icon/undo.png"

    return (
        make_segments(text),
        original,
        corrected,
        gr.update(interactive=True, value="Показать изменения"),
        False,
        next_mode,
        gr.update(interactive=True, value="", icon=icon_path)
    )

def show_changes(original, corrected, mode="correct"):
    if original is None or corrected is None:
        return []

    old_words = original.split()
    new_words = corrected.split()
    changed = set()

    matcher = difflib.SequenceMatcher(None, old_words, new_words, autojunk=False)
    for tag, _i1, _i2, j1, j2 in matcher.get_opcodes():
        if tag in ("replace", "insert"):
            changed.update(range(j1, j2))

    is_style = mode == "style"
    category = "Изменено" if is_style else "Исправлено"
    segments = make_segments(corrected, changed, category=category)
    heading = "\n\nСравнение стиля:\n" if is_style else "\n\nПравки:\n"
    segments.append((heading, None))

    changes = llm._diff(original, corrected)
    if changes:
        for was, now in changes:
            if is_style:
                segments.append((f"• {was or '—'} → {now or '—'} ({llm._stylize_label(was, now)})\n", None))
            else:
                segments.append((f"• {was or '—'} → {now or '—'} ({llm._label(was, now)})\n", None))
    else:
        segments.append(("Ошибок не найдено.", None))

    return segments

def toggle_changes(original, corrected, currently_shown, mode="correct"):
    """Показывает изменения или возвращает обычный исправленный текст."""
    if original is None or corrected is None:
        return [], gr.update(value="Показать изменения"), False
    if currently_shown:
        category = "Изменено" if mode == "style" else "Исправлено"
        return make_segments(corrected, category=category), gr.update(value="Показать изменения"), False
    return show_changes(original, corrected, mode), gr.update(value="Скрыть изменения"), True

## main

with gr.Blocks(title="Исправление ошибок") as demo:
        # Скрытые кнопки, из которых JavaScript получает правильные URL иконок
    gr.Button(value="", icon="icon/undo.png",
              elem_id="icon-source-undo", elem_classes=["icon-source"])

    gr.Button(value="", icon="icon/redo.png",
              elem_id="icon-source-redo", elem_classes=["icon-source"])

    gr.Button(value="", icon="icon/lundo.png",
              elem_id="icon-source-lundo", elem_classes=["icon-source"])

    gr.Button(value="", icon="icon/lredo.png",
              elem_id="icon-source-lredo", elem_classes=["icon-source"])
    
    with gr.Row(equal_height=False):
        gr.Markdown(
            "# OrphoBuilder\n"
            "Проверка орфографии и грамматики в тексте и на картинках (русский и английский)."
        )
        with gr.Column(scale=1):
            models = get_models()
            model = gr.Dropdown(
                choices=get_model_choices(models),
                value=MODEL if MODEL in models else models[0],
                label="Модель",
            )
    
    original_state = gr.State()
    corrected_state = gr.State()
    text_style_source_state = gr.State()
    text_raw_original_state = gr.State()
    text_styled_state = gr.State()
    img_original_state = gr.State()
    img_corrected_state = gr.State()
    img_style_source_state = gr.State()
    img_raw_original_state = gr.State()
    img_styled_state = gr.State()
    img_change_mode = gr.State("correct")
    file_original_state = gr.State()
    file_corrected_state = gr.State()
    file_style_source_state = gr.State()
    file_raw_original_state = gr.State()
    file_styled_state = gr.State()
    file_change_mode = gr.State("correct")
    text_changes_shown = gr.State(False)
    text_change_mode = gr.State("correct")
    json_shown = gr.State(False)
    img_changes_shown = gr.State(False)
    file_changes_shown = gr.State(False)

    with gr.Tab("Текст"):
        with gr.Row():
            with gr.Column():
                text_in = gr.Textbox(
                    label="Текст", 
                    lines=11, 
                    elem_id="text_in",
                    placeholder="Вставьте текст здесь..."
                    )
                with gr.Row():
                    text_clear = gr.Button("Очистить")
                    text_changes_btn = gr.Button("Показать изменения", interactive=False)
                    text_btn = gr.Button("Исправить", variant="primary")
            with gr.Column():   
                text_out = gr.HighlightedText(
                    label="Результат", 
                    color_map={"Исправлено": "#b3abff", "Изменено": "#b3abff"},
                    show_inline_category=False,
                    elem_id="text_out"
                    )
                with gr.Row():
                    text_style = gr.Dropdown(
                        choices=[(label, style_id) for style_id, label in llm.STYLE_NAMES.items()],
                        value="concise",
                        show_label=False,
                        scale=20,
                    )
                    text_stylize_btn = gr.Button("Стилизовать", interactive=False, scale=10,)
                    text_undo_btn = gr.Button(value="", icon="icon/undo.png", interactive=False, scale=1, min_width=10, elem_id="text-undo-btn")
        gr.Examples(EXAMPLES, inputs=text_in, label="Примеры")
        
        text_btn.click(
            correct_text_and_store, 
            [text_in, model], 
            [text_out, original_state, corrected_state, text_style_source_state, text_raw_original_state, text_changes_btn, text_changes_shown, text_stylize_btn, text_styled_state, text_undo_btn, text_change_mode]
            )
        text_in.submit(
            correct_text_and_store, 
            [text_in, model], 
            [text_out, original_state, corrected_state, text_style_source_state, text_raw_original_state, text_changes_btn, text_changes_shown, text_stylize_btn, text_styled_state, text_undo_btn, text_change_mode]
            )
        text_changes_btn.click(
            toggle_changes,
            [original_state, corrected_state, text_changes_shown, text_change_mode],
            [text_out, text_changes_btn, text_changes_shown]
        )
        text_stylize_btn.click(
            stylize_text_and_store,
            [text_style_source_state, model, text_style],
            [text_out, original_state, corrected_state, text_changes_btn, text_changes_shown, text_change_mode, text_styled_state, text_undo_btn],
        )
        text_undo_btn.click(
            toggle_stylized_result,
            [
                text_style_source_state,
                text_styled_state,
                text_raw_original_state,
                text_change_mode
            ],
            [
                text_out,
                original_state,
                corrected_state,
                text_changes_btn,
                text_changes_shown,
                text_change_mode,
                text_undo_btn
            ]
        )                                   
        text_clear.click(
            lambda: ("", [], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"),
            None, 
            [text_in, text_out, original_state, corrected_state, text_style_source_state, text_raw_original_state, text_changes_btn, text_changes_shown, text_stylize_btn, text_styled_state, text_undo_btn, text_change_mode]
        )
        json_btn = gr.Button("Показать JSON")
        json_out = gr.JSON(label="JSON")
        json_btn.click(
            toggle_json,
            [text_in, model, json_shown],
            [json_out, json_btn, json_shown]
        )

    with gr.Tab("Картинка"):
        with gr.Row():
            with gr.Column():
                img_in = gr.Image(type="filepath", label="Картинка", height=350)
                with gr.Row():
                    img_clear = gr.Button("Очистить")
                    img_changes_btn = gr.Button("Показать изменения", interactive=False)
                    img_btn = gr.Button("Исправить", variant="primary")
            with gr.Column():
                img_out = gr.HighlightedText(
                    label="Результат", 
                    color_map={"Исправлено": "#b3abff", "Изменено": "#b3abff"}, 
                    show_inline_category=False,
                    elem_id="img_out"
                    )
                with gr.Row():
                    img_style = gr.Dropdown(
                        choices=[(label, style_id) for style_id, label in llm.STYLE_NAMES.items()],
                        value="concise",
                        show_label=False,
                        scale=20,
                    )
                    img_stylize_btn = gr.Button("Стилизовать", interactive=False, scale=10)
                    img_undo_btn = gr.Button(value="", icon="icon/undo.png", interactive=False, scale=1, min_width=10, elem_id="img-undo-btn")
        img_btn.click(
            correct_image_and_store,
            [img_in, model],
            [img_out, img_original_state, img_corrected_state, img_style_source_state, img_raw_original_state, img_changes_btn, img_changes_shown, img_stylize_btn, img_styled_state, img_undo_btn, img_change_mode]
        )
        
        img_changes_btn.click(
            toggle_changes,
            [img_original_state, img_corrected_state, img_changes_shown, img_change_mode],
            [img_out, img_changes_btn, img_changes_shown]
        )

        img_stylize_btn.click(
            stylize_image_and_store,
            [img_style_source_state, model, img_style],
            [img_out, img_original_state, img_corrected_state, img_changes_btn, img_changes_shown, img_change_mode, img_styled_state, img_undo_btn],
        )
        img_undo_btn.click(
            toggle_stylized_result,
            [
                img_style_source_state,
                img_styled_state,
                img_raw_original_state,
                img_change_mode
            ],
            [
                img_out,
                img_original_state,
                img_corrected_state,
                img_changes_btn,
                img_changes_shown,
                img_change_mode,
                img_undo_btn
            ]
        )
        img_clear.click(
            lambda: (None, [], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"),
            None, 
            [img_in, img_out, img_original_state, img_corrected_state, img_style_source_state, img_raw_original_state, img_changes_btn, img_changes_shown, img_stylize_btn, img_styled_state, img_undo_btn, img_change_mode]
        )

    with gr.Tab("Файл"):
        with gr.Row():
            with gr.Column():
                file_in = gr.File(
                    label="Файл (.docx, .pdf, .txt, картинка)", 
                    type="filepath", 
                    height=350,
                    elem_id="file_in"
                    )
                with gr.Row():
                    file_clear = gr.Button("Очистить")
                    file_changes_btn = gr.Button("Показать изменения", interactive=False)
                    file_btn = gr.Button("Исправить", variant="primary")

            with gr.Column():
                file_out = gr.HighlightedText(
                    label="Результат", 
                    color_map={"Исправлено": "#b3abff", "Изменено": "#b3abff"}, 
                    show_inline_category=False,
                    elem_id="file_out"
                    )
                with gr.Row():
                    file_style = gr.Dropdown(
                        choices=[(label, style_id) for style_id, label in llm.STYLE_NAMES.items()],
                        value="concise",
                        show_label=False,
                        scale=20,
                    )
                    file_stylize_btn = gr.Button("Стилизовать", interactive=False, scale=10,)
                    file_undo_btn = gr.Button(value="", icon="icon/undo.png", interactive=False, scale=1, min_width=10, elem_id="file-undo-btn")
        file_btn.click(
            correct_file_and_store,
            [file_in, model],
            [file_out, file_original_state, file_corrected_state, file_style_source_state, file_raw_original_state, file_changes_btn, file_changes_shown, file_stylize_btn, file_styled_state, file_undo_btn, file_change_mode]
            )
        file_changes_btn.click(
            toggle_changes,
            [file_original_state, file_corrected_state, file_changes_shown, file_change_mode],
            [file_out, file_changes_btn, file_changes_shown]
        )
        file_stylize_btn.click(
            stylize_file_and_store,
            [file_style_source_state, model, file_style],
            [file_out, file_original_state, file_corrected_state, file_changes_btn, file_changes_shown, file_change_mode, file_styled_state, file_undo_btn],
        )
        file_undo_btn.click(
            toggle_stylized_result,
            [
                file_style_source_state,
                file_styled_state,
                file_raw_original_state,
                file_change_mode
            ],
            [
                file_out,
                file_original_state,
                file_corrected_state,
                file_changes_btn,
                file_changes_shown,
                file_change_mode,
                file_undo_btn
            ]
        )
        file_clear.click(
            lambda: (None, [], None, None, None, None, gr.update(interactive=False, value="Показать изменения"), False, gr.update(interactive=False), None, gr.update(interactive=False, value="", icon="icon/undo.png"), "correct"),
            None,
            [file_in, file_out, file_original_state, file_corrected_state, file_style_source_state, file_raw_original_state, file_changes_btn, file_changes_shown, file_stylize_btn, file_styled_state, file_undo_btn, file_change_mode]
        )

if __name__ == "__main__":
    demo.launch(
        theme=APP_THEME,
        css=CUSTOM_CSS,
        js=LAUNCH_JS,
        inbrowser=True,
        allowed_paths=[os.path.abspath("icon")]
    )
