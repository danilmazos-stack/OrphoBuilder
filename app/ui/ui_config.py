"""Статичные переменные для файла gradio_app"""

import gradio as gr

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

# Палитра приложения: светлая ветка и тёмная ветка (суффикс _dark).
# Имена, которых нет в установленной версии Gradio, отбрасываются
# фильтром hasattr — поэтому TypeError здесь невозможен в принципе.
_THEME_KWARGS = {
    # --- геометрия и тени (общие для обеих тем) ---
    "block_radius": "10px",
    "button_large_radius": "8px",
    "button_small_radius": "8px",
    "input_radius": "8px",
    "block_border_width": "1px",
    "block_label_border_width": "1px",
    "shadow_drop": "0 1px 3px 0 rgb(20 16 60 / 0.18)",
    "shadow_spread": "6px",
    # --- светлая ветка: лавандовая бумага + индиго ---
    "body_background_fill": "#f4f2ff",
    "body_text_color": "#241f45",
    "body_text_color_subdued": "#6f6a92",
    "background_fill_primary": "#ffffff",
    "background_fill_secondary": "#ece9fe",
    "panel_background_fill": "#ffffff",
    "panel_border_color": "#c9c2f0",
    "block_background_fill": "#ffffff",
    "block_border_color": "#c9c2f0",
    "block_label_background_fill": "#ece9fe",
    "block_label_text_color": "#4c3fd6",
    "block_label_border_color": "#c9c2f0",
    "block_title_text_color": "#4c3fd6",
    "border_color_primary": "#c9c2f0",
    "border_color_accent": "#6c63ff",
    "color_accent": "#6c63ff",
    "color_accent_soft": "#ece9fe",
    "input_background_fill": "#fbfaff",
    "input_border_color": "#a99df0",
    "input_border_color_focus": "#6c63ff",
    "input_placeholder_color": "#8d86b8",
    "button_secondary_background_fill": "#f1eeff",
    "button_secondary_background_fill_hover": "#e4defc",
    "button_secondary_border_color": "#8f83e8",
    "button_secondary_text_color": "#3b31a8",
    "button_secondary_text_color_hover": "#2c2390",
    "button_primary_background_fill": "#6c63ff",
    "button_primary_background_fill_hover": "#5a50f0",
    "button_primary_border_color": "#4c3fd6",
    "button_primary_text_color": "#ffffff",
    "link_text_color": "#5a50f0",
    "link_text_color_hover": "#4c3fd6",
    "table_border_color": "#d8d2f5",
    "stat_background_fill": "#ece9fe",
    "code_background_fill": "#f1eeff",
    "checkbox_background_color_selected": "#6c63ff",
    "slider_color": "#6c63ff",
    "loader_color": "#6c63ff",
    # --- тёмная ветка: чернильный navy + слейт + тот же индиго ---
    "body_background_fill_dark": "#0b0e1a",
    "body_text_color_dark": "#e8e6f7",
    "body_text_color_subdued_dark": "#9aa3c0",
    "background_fill_primary_dark": "#111527",
    "background_fill_secondary_dark": "#1a2036",
    "panel_background_fill_dark": "#151a2e",
    "panel_border_color_dark": "#39415f",
    "block_background_fill_dark": "#151a2e",
    "block_border_color_dark": "#39415f",
    "block_label_background_fill_dark": "#6c63ff",
    "block_label_text_color_dark": "#ffffff",
    "block_label_border_color_dark": "#6c63ff",
    "block_title_text_color_dark": "#e6e3ff",
    "border_color_primary_dark": "#39415f",
    "border_color_accent_dark": "#8b7cf6",
    "color_accent_dark": "#8b7cf6",
    "color_accent_soft_dark": "#2a2f4d",
    "input_background_fill_dark": "#252c44",
    "input_border_color_dark": "#4a5578",
    "input_border_color_focus_dark": "#8b7cf6",
    "input_placeholder_color_dark": "#8b93b4",
    "button_secondary_background_fill_dark": "#2a3149",
    "button_secondary_background_fill_hover_dark": "#343c58",
    "button_secondary_border_color_dark": "#5b6689",
    "button_secondary_text_color_dark": "#dfe3f5",
    "button_secondary_text_color_hover_dark": "#ffffff",
    "button_primary_background_fill_dark": "#6c63ff",
    "button_primary_background_fill_hover_dark": "#7d75ff",
    "button_primary_border_color_dark": "#8b7cf6",
    "button_primary_text_color_dark": "#ffffff",
    "link_text_color_dark": "#a79dff",
    "link_text_color_hover_dark": "#c4bdff",
    "table_border_color_dark": "#39415f",
    "stat_background_fill_dark": "#232a41",
    "code_background_fill_dark": "#1a2036",
    "checkbox_background_color_selected_dark": "#6c63ff",
    "slider_color_dark": "#8b7cf6",
    "loader_color_dark": "#8b7cf6",
}

APP_THEME = gr.themes.Soft(
    primary_hue="indigo",
    secondary_hue="violet",
    neutral_hue="slate",
)
APP_THEME = APP_THEME.set(
    **{name: value for name, value in _THEME_KWARGS.items() if hasattr(APP_THEME, name)}
)

# CSS: геометрия, скроллбары, служебные правки и новогодний декор.
# Все цвета берутся из переменных темы — работают в обеих темах.
CUSTOM_CSS = """
/* --- поля вывода: фиксированная высота и внутренний скролл --- */
#text_out, #img_out, #file_out {
    height: 350px !important; max-height: 350px !important;
    overflow: hidden !important; box-sizing: border-box;
    position: relative !important; border: none !important;
}
#text_out > div, #img_out > div, #file_out > div {
    position: absolute !important; inset: 45px 12px 10px 12px !important;
    width: auto !important; height: auto !important; max-height: none !important;
    margin: 0 !important; padding: 8px 9px !important;
    overflow-y: auto !important; overflow-x: hidden !important; box-sizing: border-box;
    background: var(--input-background-fill) !important;
    border: 1px solid var(--input-border-color) !important;
    border-radius: var(--input-radius) !important;
}
#text_in textarea {
    height: 295px !important; min-height: 295px !important; max-height: 295px !important;
    overflow-y: auto !important; resize: none !important;
}
#file_in { min-height: 350px; }

/* --- фокус: видимое кольцо в цвете акцента --- */
#text_in textarea:focus,
#text_out > div:focus-within, #img_out > div:focus-within, #file_out > div:focus-within {
    border-color: var(--input-border-color-focus) !important;
    box-shadow: 0 0 0 3px var(--color-accent-soft) !important;
    outline: none !important;
}
button:focus-visible, select:focus-visible, input:focus-visible {
    outline: 2px solid var(--color-accent) !important;
    outline-offset: 2px !important;
}

/* --- скроллбары в палитре темы --- */
#text_in textarea, #text_out *, #img_out *, #file_out * {
    scrollbar-color: var(--input-border-color) var(--background-fill-secondary);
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
    background: var(--input-border-color);
    border: 2px solid var(--background-fill-secondary);
    border-radius: 8px;
}
#text_in textarea::-webkit-scrollbar-thumb:hover,
#text_out *::-webkit-scrollbar-thumb:hover,
#img_out *::-webkit-scrollbar-thumb:hover,
#file_out *::-webkit-scrollbar-thumb:hover { background: var(--color-accent); }

/* --- кнопки: живая обратная связь --- */
button, .gr-button { transition: background-color .18s ease, border-color .18s ease, color .18s ease, transform .12s ease !important; }
button:not([disabled]):active, .gr-button:not([disabled]):active { transform: translateY(1px); }

/* --- табы Текст / Картинка / Файл --- */
.tab-nav button, [data-testid="tab-nav"] button, .tabs button {
    border: 1px solid var(--button-secondary-border-color) !important;
    border-radius: 8px 8px 0 0 !important;
    padding: 6px 18px !important;
    margin-right: 4px !important;
    background: var(--block-background-fill) !important;
    color: var(--body-text-color) !important;
    font-weight: 500 !important;
}
.tab-nav button.selected, [data-testid="tab-nav"] button.selected, .tabs button.selected {
    background: var(--color-accent-soft) !important;
    border-color: var(--color-accent) !important;
    color: var(--color-accent) !important;
    border-bottom: 2px solid var(--color-accent) !important;
    font-weight: 600 !important;
}

/* --- футер: без рамок и фона --- */
footer button, footer a, .gr-footer button, .gr-footer a,
#footer button, #footer a,
[data-testid="footer"] button, [data-testid="footer"] a {
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
    background: transparent !important;
    color: var(--body-text-color-subdued) !important;
}

/* --- кнопки со стрелочкой полностью убраны, место схлопнуто --- */
#hide-toggle-btn-text, #hide-toggle-btn-img, #hide-toggle-btn-file,
#hide-toggle-btn-text button, #hide-toggle-btn-img button, #hide-toggle-btn-file button {
    display: none !important;
    visibility: hidden !important;
    width: 0 !important; height: 0 !important;
    padding: 0 !important; margin: 0 !important;
    min-width: 0 !important; min-height: 0 !important;
    overflow: hidden !important;
}

/* ============================================
   НОВОГОДНИЙ ДЕКОР: углы + снег (тёмная тема)
   ============================================ */
#ny-corner-left, #ny-corner-right {
    position: fixed;
    bottom: 6px;
    z-index: 60;
    pointer-events: none;
    user-select: none;
    line-height: 1;
    filter: drop-shadow(0 2px 6px rgb(0 0 0 / .35));
}
#ny-corner-left  { left: 10px;  font-size: 54px; }
#ny-corner-right { right: 10px; font-size: 40px; letter-spacing: 4px; }

#ny-snow {
    position: fixed;
    inset: 0;
    z-index: 55;
    pointer-events: none;
    overflow: hidden;
    display: none;
}
.ny-flake {
    position: absolute;
    top: -8vh;
    color: #cfd6ff;
    text-shadow: 0 0 6px rgb(140 150 255 / .55);
    animation-name: ny-fall;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
    will-change: transform;
}
@keyframes ny-fall {
    0%   { transform: translate3d(0, -8vh, 0) rotate(0deg); }
    100% { transform: translate3d(var(--ny-sway, 4vw), 108vh, 0) rotate(360deg); }
}

/* ============================================
   САЛЮТЫ: только светлая тема
   ============================================ */
#ny-fireworks {
    position: fixed;
    inset: 0;
    z-index: 55;
    pointer-events: none;
    overflow: hidden;
    display: none;
}
.ny-rocket {
    position: absolute;
    width: 4px; height: 14px;
    border-radius: 2px;
    background: linear-gradient(to top, rgb(255 255 255 / 0), var(--ny-color, #6c63ff));
    box-shadow: 0 0 6px var(--ny-color, #6c63ff);
    animation: ny-rocket .8s cubic-bezier(.2, .6, .4, 1) forwards;
}
@keyframes ny-rocket {
    from { transform: translate3d(0, 0, 0); opacity: 1; }
    to   { transform: translate3d(var(--tx), var(--ty), 0); opacity: .9; }
}
.ny-boom { position: absolute; width: 0; height: 0; }
.ny-spark {
    position: absolute; left: 0; top: 0;
    width: 7px; height: 7px;
    border-radius: 50%;
    background: var(--ny-color, #6c63ff);
    box-shadow: 0 0 8px var(--ny-color, #6c63ff);
    animation: ny-boom 1.15s cubic-bezier(.1, .7, .3, 1) forwards;
}
@keyframes ny-boom {
    0%   { transform: translate3d(0, 0, 0) scale(1); opacity: 1; }
    70%  { opacity: .95; }
    100% { transform: translate3d(var(--dx), var(--dy), 0) scale(.35); opacity: 0; }
}
.ny-flash {
    position: absolute; left: -14px; top: -14px;
    width: 28px; height: 28px;
    border-radius: 50%;
    background: radial-gradient(circle, rgb(255 255 255 / .95), var(--ny-color, #6c63ff) 55%, rgb(255 255 255 / 0) 75%);
    animation: ny-flash .5s ease-out forwards;
}
@keyframes ny-flash {
    from { transform: scale(.2); opacity: .95; }
    to   { transform: scale(2.6); opacity: 0; }
}

/* --- декор адаптив и уважение к reduced-motion --- */
@media (max-width: 900px) {
    #ny-corner-left  { font-size: 38px; }
    #ny-corner-right { font-size: 26px; letter-spacing: 2px; }
}
@media (prefers-reduced-motion: reduce) {
    .ny-flake, .ny-rocket, .ny-spark, .ny-flash { animation: none !important; display: none !important; }
}
.icon-source {
    display: none !important;
}
"""

# Тело JS-нормализатора копирования (без обёртки-функции).
_COPY_NORMALIZER_BODY = r"""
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
"""

# Тело JS-декора: угловые картинки + снег (тёмная тема).
_DECOR_BODY = r"""
    if (!window.__nyDecorInstalled) {
        window.__nyDecorInstalled = true;

        const cornerLeft = document.createElement("div");
        cornerLeft.id = "ny-corner-left";
        cornerLeft.textContent = "🎄";
        document.body.appendChild(cornerLeft);

        const cornerRight = document.createElement("div");
        cornerRight.id = "ny-corner-right";
        cornerRight.textContent = "🎁⛄";
        document.body.appendChild(cornerRight);

        const snow = document.createElement("div");
        snow.id = "ny-snow";
        document.body.appendChild(snow);

        for (let i = 0; i < 45; i++) {
            const flake = document.createElement("span");
            flake.className = "ny-flake";
            flake.textContent = Math.random() < 0.6 ? "❄" : "•";
            flake.style.left = (Math.random() * 100).toFixed(2) + "vw";
            flake.style.fontSize = (8 + Math.random() * 14).toFixed(1) + "px";
            flake.style.opacity = (0.3 + Math.random() * 0.55).toFixed(2);
            flake.style.animationDuration = (7 + Math.random() * 11).toFixed(2) + "s";
            flake.style.animationDelay = (-Math.random() * 18).toFixed(2) + "s";
            flake.style.setProperty("--ny-sway", (Math.random() * 10 - 5).toFixed(2) + "vw");
            snow.appendChild(flake);
        }

        const isDark = () =>
            document.documentElement.classList.contains("dark") ||
            document.body.classList.contains("dark") ||
            !!document.querySelector(".gradio-container.dark, .dark .gradio-container");

        const syncSnow = () => { snow.style.display = isDark() ? "block" : "none"; };
        syncSnow();
        new MutationObserver(syncSnow).observe(document.documentElement, {
            attributes: true,
            attributeFilter: ["class"],
            subtree: true,
        });
    }
"""

# Тело JS-салютов: ракеты + вспышки + искры (светлая тема).
_FIREWORKS_BODY = r"""
    if (!window.__nyFireworksInstalled) {
        window.__nyFireworksInstalled = true;

        const fw = document.createElement("div");
        fw.id = "ny-fireworks";
        document.body.appendChild(fw);

        const COLORS = ["#6c63ff", "#8b7cf6", "#f59e0b", "#f43f5e", "#10b981", "#38bdf8"];

        const isDarkNow = () =>
            document.documentElement.classList.contains("dark") ||
            document.body.classList.contains("dark") ||
            !!document.querySelector(".gradio-container.dark, .dark .gradio-container");

        const syncFw = () => { fw.style.display = isDarkNow() ? "none" : "block"; };
        syncFw();
        new MutationObserver(syncFw).observe(document.documentElement, {
            attributes: true,
            attributeFilter: ["class"],
            subtree: true,
        });

        const burst = (x, y, color) => {
            const boom = document.createElement("div");
            boom.className = "ny-boom";
            boom.style.left = x + "px";
            boom.style.top = y + "px";
            boom.style.setProperty("--ny-color", color);

            const flash = document.createElement("span");
            flash.className = "ny-flash";
            boom.appendChild(flash);

            const count = 16 + Math.floor(Math.random() * 10);
            for (let i = 0; i < count; i++) {
                const spark = document.createElement("span");
                spark.className = "ny-spark";
                const angle = (Math.PI * 2 * i) / count + Math.random() * 0.25;
                const dist = 45 + Math.random() * 65;
                spark.style.setProperty("--dx", (Math.cos(angle) * dist).toFixed(1) + "px");
                spark.style.setProperty("--dy", (Math.sin(angle) * dist).toFixed(1) + "px");
                boom.appendChild(spark);
            }
            fw.appendChild(boom);
            setTimeout(() => boom.remove(), 1400);
        };

        const launchRocket = () => {
            if (fw.style.display === "none" || document.hidden) return;
            if (fw.childElementCount > 6) return;

            const color = COLORS[Math.floor(Math.random() * COLORS.length)];
            const startX = window.innerWidth * (0.12 + Math.random() * 0.76);
            const startY = window.innerHeight;
            const targetX = window.innerWidth * (0.1 + Math.random() * 0.8);
            const targetY = window.innerHeight * (0.12 + Math.random() * 0.4);

            const rocket = document.createElement("span");
            rocket.className = "ny-rocket";
            rocket.style.left = startX + "px";
            rocket.style.top = startY + "px";
            rocket.style.setProperty("--ny-color", color);
            rocket.style.setProperty("--tx", (targetX - startX).toFixed(1) + "px");
            rocket.style.setProperty("--ty", (targetY - startY).toFixed(1) + "px");
            rocket.addEventListener("animationend", () => {
                rocket.remove();
                burst(targetX, targetY, color);
            }, { once: true });
            fw.appendChild(rocket);
        };

        setInterval(launchRocket, 1100);
        setTimeout(launchRocket, 400);
    }
"""

# Обратная совместимость: нормализатор копирования как отдельная функция.
COPY_NORMALIZER_JS = "() => {" + _COPY_NORMALIZER_BODY + "}"

_ICONS_THEME_BODY = r"""
    const updateIcons = () => {
        const isDark = document.body.classList.contains("dark");

        const buttons = [
            "text-undo-btn",
            "img-undo-btn",
            "file-undo-btn"
        ];

        buttons.forEach(buttonId => {
            const target = document.querySelector(
                `#${buttonId} img`
            );

            if (!target) return;

            const currentSrc = decodeURIComponent(target.src);

            const isRedo = currentSrc.includes("redo.png");

            let sourceId;

            if (isDark) {
                sourceId = isRedo
                    ? "icon-source-redo"
                    : "icon-source-undo";
            } else {
                sourceId = isRedo
                    ? "icon-source-lredo"
                    : "icon-source-lundo";
            }

            const source = document.querySelector(
                `#${sourceId} img`
            );

            if (!source) return;

            if (target.src !== source.src) {
                target.src = source.src;
            }
        });
    };

    updateIcons();

    if (!window.__orphoIconObserver) {
        window.__orphoIconObserver = new MutationObserver(() => {
            updateIcons();
        });

        window.__orphoIconObserver.observe(document.body, {
            attributes: true,
            attributeFilter: ["class", "src"],
            childList: true,
            subtree: true
        });
    }
"""

# Единая точка входа JS для gr.Blocks.launch(js=...): нормализатор + декор + салюты.
LAUNCH_JS = "() => {" + _COPY_NORMALIZER_BODY + _DECOR_BODY + _FIREWORKS_BODY + _ICONS_THEME_BODY + "}"