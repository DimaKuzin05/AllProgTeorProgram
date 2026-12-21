# -*- coding: utf-8 -*-
"""Сборка краткой аналитической записки otchet.docx по готовым результатам.

Запуск: python build_report_docx.py
Требуется только python-docx (уже есть в окружении DSH).
"""
from pathlib import Path
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BASE = Path(__file__).resolve().parent
OUT = BASE / "otchet.docx"
VYVODY = BASE / "vyvody.md"
CHARTS = [
    ("01_vyruchka_po_kategoriyam.png", "Рис. 1. Выручка по категориям товаров"),
    ("02_dinamika_vyruchki_po_mesyacam.png", "Рис. 2. Помесячная динамика выручки"),
    ("03_doli_kanalov.png", "Рис. 3. Доли каналов продаж по выручке"),
    ("04_top10_tovarov_po_vyruchke.png", "Рис. 4. Топ-10 товаров по выручке"),
]

# --- читаем готовые выводы -------------------------------------------------
text = VYVODY.read_text(encoding="utf-8")
sections = {}
current = None
for line in text.splitlines():
    if line.startswith("## "):
        current = line[3:].strip()
        sections[current] = []
    elif current is not None and line.strip():
        sections[current].append(line.strip())

def shade(cell, hex_color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)

def set_cell_text(cell, value: str, bold: bool = False, color: RGBColor | None = None):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(value)
    run.bold = bold
    run.font.size = Pt(10)
    if color is not None:
        run.font.color.rgb = color

doc = Document()

# Базовые стили.
styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(5)
for style_name in ["Heading 1", "Heading 2"]:
    styles[style_name].font.name = "Calibri"
    styles[style_name].font.color.rgb = RGBColor(0x1F, 0x4E, 0x78)

# Заголовок.
title = doc.add_heading("Аналитический отчёт: продажи интернет-магазина «ТехноМаркет»", level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub = doc.add_paragraph("Практикум по анализу данных на Python · период 2023–2024")
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.runs[0].font.size = Pt(11)
sub.runs[0].italic = True

# --- 1. Ключевые показатели ------------------------------------------------
doc.add_heading("1. Ключевые показатели", level=1)

summary_rows = [
    ("Период данных", "04.01.2023 – 25.12.2024"),
    ("Заказов после очистки", "4 177"),
    ("Клиентов после очистки", "600"),
    ("Товаров в каталоге", "124"),
    ("Выручка", "327 014 538,50 ₽"),
    ("Прибыль", "118 993 058,50 ₽"),
    ("Рентабельность по прибыли", "36,39%"),
    ("Средний чек", "78 289,33 ₽"),
    ("Доля заказов с возвратом", "7,66%"),
    ("Доля онлайн-выручки", "73,92%"),
    ("Категория-лидер по выручке", "Смартфоны"),
    ("Лучший месяц", "октябрь 2024"),
    ("Худший месяц", "февраль 2023"),
]
table = doc.add_table(rows=1, cols=2)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = table.rows[0].cells
set_cell_text(hdr[0], "Показатель", bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
set_cell_text(hdr[1], "Значение", bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
shade(hdr[0], "1F4E78")
shade(hdr[1], "1F4E78")
for name, value in summary_rows:
    cells = table.add_row().cells
    set_cell_text(cells[0], name)
    set_cell_text(cells[1], value)
    cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
table.columns[0].width = Inches(3.0)
table.columns[1].width = Inches(3.2)

doc.add_paragraph(
    "После очистки в orders осталось 4 177 строк (удалено 30 полных дубликатов и "
    "23 строки с неположительным количеством), в customers — 600 уникальных клиентов "
    "(удалено 10 дубликатов). Все контрольные значения задания совпали."
)

# --- 2. Выводы -------------------------------------------------------------
doc.add_heading("2. Основные выводы", level=1)
order = ["Блок 4. Группировки и агрегация", "Блок 5. Объединение таблиц (merge)",
         "Блок 6. Сводные таблицы и анализ возвратов", "Блок 7. Временные ряды и сезонность",
         "Блок 10. Повышенная сложность: ABC, RFM, когорты"]
for heading in order:
    doc.add_heading(heading, level=2)
    for paragraph in sections.get(heading, []):
        doc.add_paragraph(paragraph)

# --- 3. Графики ------------------------------------------------------------
doc.add_heading("3. Визуализация", level=1)
for filename, caption in CHARTS:
    path = BASE / "charts" / filename
    if path.exists():
        doc.add_picture(str(path), width=Inches(6.2))
        last_paragraph = doc.paragraphs[-1]
        last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap = doc.add_paragraph(caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.runs[0].italic = True
        cap.runs[0].font.size = Pt(9)

# --- 4. Состав Excel --------------------------------------------------------
doc.add_heading("4. Состав Excel-отчёта otchet.xlsx", level=1)
sheets = [
    "Сводка — ключевые метрики",
    "По категориям — выручка, прибыль, доля, заказы, средний чек, скидка, рентабельность (шапка и лидер выделены)",
    "По месяцам — помесячная выручка и скользящее среднее за 3 месяца",
    "Топ товаров — топ-10 по выручке с прибылью, продажами, заказами и возвратами",
    "По каналам — выручка и доля онлайн/магазина",
    "Категория x Канал — сводная таблица выручки",
    "Возвраты по категориям, Возвраты по причинам, Топ возвратов",
    "ABC — ABC-анализ 124 товаров",
    "RFM — RFM-сегментация 600 клиентов",
    "Когорты — удержание по месяцам регистрации",
    "Когорты (1-я покупка) — альтернативный когортный анализ",
]
for item in sheets:
    doc.add_paragraph(item, style="List Bullet")

doc.add_paragraph()
note = doc.add_paragraph(
    "Код решения: solution.py (блоки 1–10). Графики: charts/. Текстовые выводы: vyvody.md. "
    "Проверено на Python 3.12, pandas 3.0.1, openpyxl 3.1.5, matplotlib 3.9.2."
)
note.runs[0].font.size = Pt(9)
note.runs[0].italic = True

doc.save(OUT)
print("Сохранено:", OUT)
