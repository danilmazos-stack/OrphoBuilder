"""Статичные переменные для файла gradio_app"""

# примеры работы приложения
EXAMPLES = [
    ["Я вчира пошол в магазин и купил хлеп."],
    ["Their going to the store tomorow, and I seen him yesterday."],
]

# выбор модели
MODEL_DESCRIPTIONS = {
    "qwen3.5:4b": "лёгкая: самая быстрая ",
    "qwen3.5:9b": "высокая: точнее, но медленнее",
}

# CSS, нужен для добавления скроллбара и нормального вывода текста
CUSTOM_CSS = """
#text_out, #img_out, #file_out { height: 350px !important; max-height: 350px !important; overflow: hidden !important; box-sizing: border-box; position: relative !important; }
#text_out > div, #img_out > div, #file_out > div { position: absolute !important; inset: 45px 12px 10px 12px !important; width: auto !important; height: auto !important; max-height: none !important; margin: 0 !important; padding: 8px 9px !important; overflow-y: auto !important; overflow-x: hidden !important; box-sizing: border-box; background: var(--input-background-fill) !important; border: 1px solid var(--input-border-color) !important; border-radius: var(--input-radius) !important; }
#text_in textarea { height: 295px !important; min-height: 295px !important; max-height: 295px !important; overflow-y: auto !important; resize: none !important; }
#file_in { min-height: 350px; }
#text_in textarea, #text_out *, #img_out *, #file_out * {
    scrollbar-color: var(--body-text-color) var(--background-fill-secondary);
    scrollbar-width: thin;
}
#text_in textarea::-webkit-scrollbar,
#text_out *::-webkit-scrollbar,
#img_out *::-webkit-scrollbar,
#file_out *::-webkit-scrollbar { width: 8px; }
#text_in textarea::-webkit-scrollbar-track,
#text_out *::-webkit-scrollbar-track,
#img_out *::-webkit-scrollbar-track,
#file_out *::-webkit-scrollbar-track { background: var(--background-fill-secondary); }
#text_in textarea::-webkit-scrollbar-thumb,
#text_out *::-webkit-scrollbar-thumb,
#img_out *::-webkit-scrollbar-thumb,
#file_out *::-webkit-scrollbar-thumb {
    background: var(--body-text-color);
    border: 2px solid var(--background-fill-secondary);
    border-radius: 8px;
}
"""

# JS, Нормализует переносы между сегментами HighlightedText при копировании.
COPY_NORMALIZER_JS = r"""
() => {
    if (window.__orphoCopyNormalizerInstalled) return;
    window.__orphoCopyNormalizerInstalled = true;

    document.addEventListener("copy", (event) => {
        const selection = window.getSelection();
        if (!selection || selection.isCollapsed) return;

        let node = selection.anchorNode;
        if (node && node.nodeType === Node.TEXT_NODE) {
            node = node.parentElement;
        }
        if (!node || !node.closest("#text_out, #img_out, #file_out")) return;

        const selectedContent = selection.getRangeAt(0).cloneContents();
        const temporaryContainer = document.createElement("div");
        temporaryContainer.appendChild(selectedContent);
        const rawText = temporaryContainer.innerText || temporaryContainer.textContent || selection.toString();
        const lines = rawText.replace(/\r/g, "").split("\n");
        let copiedText = "";
        let paragraphBreak = false;

        for (const line of lines) {
            const trimmedLine = line.trim();
            if (!trimmedLine) {
                if (line.length === 0) {
                    paragraphBreak = true;
                } else if (copiedText && !/[ \t\n]$/.test(copiedText)) {
                    copiedText += " ";
                }
                continue;
            }

            if (paragraphBreak) {
                copiedText = copiedText.replace(/[ \t]+$/, "") + "\n\n";
                paragraphBreak = false;
            } else if (copiedText && !/[ \t\n]$/.test(copiedText)) {
                copiedText += " ";
            }
            copiedText += trimmedLine;
        }

        copiedText = copiedText
            .replace(/[ \t]+/g, " ")
            .replace(/[ \t]*\n[ \t]*/g, "\n")
            .trim();
        if (event.clipboardData) {
            event.clipboardData.setData("text/plain", copiedText);
            event.preventDefault();
        }
    }, true);
}
"""
