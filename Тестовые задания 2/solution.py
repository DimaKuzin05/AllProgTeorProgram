# -*- coding: utf-8 -*-
"""
Практикум для аналитиков данных «ТехноМаркет» — полное решение (блоки 1–10).

Запуск:
    pip install pandas numpy openpyxl matplotlib
    python solution.py

Скрипт запускается сверху вниз и создаёт рядом с собой:
    otchet.xlsx      — аналитический отчёт (несколько листов, оформление openpyxl);
    charts/          — 4 графика PNG (блок 8);
    vyvody.md        — краткие текстовые выводы к блокам 4–7 и 10.

Пути к исходным данным — относительно папки скрипта: ./data/
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
REPORT_PATH = BASE_DIR / "otchet.xlsx"
CONCLUSIONS_PATH = BASE_DIR / "vyvody.md"

# Чтобы matplotlib не пытался писать кэш в недоступную домашнюю папку.
os.environ.setdefault("MPLCONFIGDIR", str(BASE_DIR / ".mplconfig"))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

CHARTS_DIR.mkdir(exist_ok=True)

pd.set_option("display.max_columns", 80)
pd.set_option("display.width", 240)

# ---------------------------------------------------------------------------
# Вспомогательные функции вывода и форматирования
# ---------------------------------------------------------------------------

def section(title: str) -> None:
    print("\n" + "=" * 100)
    print(title)
    print("=" * 100)


def print_df(df: pd.DataFrame, index: bool = True, nrows: int | None = None) -> None:
    """Печать таблицы с русским разделением разрядов."""
    if nrows is not None:
        df = df.head(nrows)
    print(df.to_string(index=index, float_format=lambda x: f"{x:,.2f}".replace(",", " ")))


def fmt_money_million(value: float) -> str:
    return f"{value / 1e6:.1f}".replace(".", ",") + " млн ₽"


def fmt_pct(value: float) -> str:
    return f"{value * 100:.1f}".replace(".", ",") + "%"


def fmt_pct_num(value: float) -> str:
    """Процент, уже выраженный числом 0–100."""
    return f"{value:.1f}".replace(".", ",") + "%"


def fmt_dec(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def fmt_num(value: float) -> str:
    return f"{value:,.0f}".replace(",", " ")


def plural_ru(n: int, one: str, few: str, many: str) -> str:
    n = abs(n) % 100
    n1 = n % 10
    if 10 < n < 20:
        return many
    if 1 < n1 < 5:
        return few
    if n1 == 1:
        return one
    return many


MONTHS_RU = ["январь", "февраль", "март", "апрель", "май", "июнь",
             "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"]
MONTHS_RU_PREP = ["январе", "феврале", "марте", "апреле", "мае", "июне",
                  "июле", "августе", "сентябре", "октябре", "ноябре", "декабре"]


def month_ru(ts: pd.Timestamp, prepositional: bool = False) -> str:
    names = MONTHS_RU_PREP if prepositional else MONTHS_RU
    return f"{names[ts.month - 1]} {ts.year}"


conclusions: dict[str, str] = {}

# ======================================================================
# БЛОК 1. Загрузка и первичный осмотр
# ======================================================================
section("БЛОК 1. Загрузка и первичный осмотр")

orders_raw = pd.read_csv(DATA_DIR / "orders.csv", sep=";", decimal=",", encoding="utf-8-sig")
customers_raw = pd.read_csv(DATA_DIR / "customers.csv", encoding="utf-8-sig")
returns = pd.read_csv(DATA_DIR / "returns.csv", encoding="utf-8-sig")
products_raw = pd.read_excel(DATA_DIR / "products.xlsx", sheet_name="Товары")
suppliers = pd.read_excel(DATA_DIR / "products.xlsx", sheet_name="Поставщики")

tables = {
    "orders": orders_raw,
    "customers": customers_raw,
    "returns": returns,
    "products": products_raw,
    "suppliers": suppliers,
}

print("1.1. Файлы загружены.")
print("Размеры таблиц:")
for name, df in tables.items():
    print(f"  {name:<10}: {df.shape[0]:>5} строк × {df.shape[1]:>2} столбцов")

print("\n1.2. Первые 5 строк и типы данных по каждой таблице:")
for name, df in tables.items():
    print(f"\n--- {name}: head() ---")
    print(df.head().to_string())
    print(f"--- {name}: dtypes ---")
    print(df.dtypes.to_string())

print("\n1.3. orders.info():")
orders_raw.info()
print("\n1.3. orders.describe() по числовым полям:")
print_df(orders_raw.describe())

# 1.4. Комментарий к размерам и типам данных:
#   orders     — 4230 строк × 9 столбцов;
#   customers  — 610 строк × 7 столбцов;
#   returns    — 320 строк × 4 столбца;
#   products   — 124 строки × 7 столбцов (лист «Товары»);
#   suppliers  — 5 строк × 4 столбца (лист «Поставщики»).
# Неверно определились типы:
#   * «Дата» в orders загрузилась как object/str: в файле смешаны форматы
#     YYYY-MM-DD, DD.MM.YYYY и DD/MM/YYYY — поэтому нужен to_datetime с format="mixed";
#   * customer_id в orders стал float64 из-за пропусков (25 значений NaN);
#   * «Скидка_процент» стал float64 из-за пропусков (60 значений NaN);
#   * даты в customers («Дата_рождения», «Дата_регистрации») — строки, а не datetime;
#   * «Бренд» в products содержит хвостовые пробелы, «Себестоимость» — пропуски (3 значения).
print("\n1.4. Размеры: orders 4230×9, customers 610×7, returns 320×4, "
      "products 124×7, suppliers 5×4.")
print("Типы: даты в orders и customers — строки (object/str); customer_id и "
      "Скидка_процент в orders — float64 из-за NaN; «Бренд» содержит лишние пробелы, "
      "в «Себестоимость» есть 3 пропуска.")

# ======================================================================
# БЛОК 2. Очистка данных
# ======================================================================
section("БЛОК 2. Очистка данных")

orders = orders_raw.copy()
customers = customers_raw.copy()
products = products_raw.copy()

# 2.1. Смешанные форматы даты: format="mixed" + dayfirst=True.
orders["Дата"] = pd.to_datetime(
    orders["Дата"], format="mixed", dayfirst=True, errors="coerce"
)
print(f"2.1. «Дата» преобразована в datetime; NaT: {orders['Дата'].isna().sum()}; "
      f"диапазон: {orders['Дата'].min().date()} — {orders['Дата'].max().date()}")

# 2.2. Полные дубликаты.
orders_before_dedup = len(orders)
orders = orders.drop_duplicates().reset_index(drop=True)
orders_dups_removed = orders_before_dedup - len(orders)

customers_before_dedup = len(customers)
customers = customers.drop_duplicates().reset_index(drop=True)
customers_dups_removed = customers_before_dedup - len(customers)

print(f"2.2. Удалено полных дубликатов: orders — {orders_dups_removed} "
      f"(осталось {len(orders)} строк); customers — {customers_dups_removed} "
      f"(осталось {len(customers)} строк).")

# 2.3. Ошибочные строки с Количество <= 0.
qty_before = len(orders)
orders = orders[orders["Количество"] > 0].reset_index(drop=True)
qty_removed = qty_before - len(orders)
print(f"2.3. Удалено строк с Количество <= 0: {qty_removed}; "
      f"осталось {len(orders)} строк, уникальных order_id: {orders['order_id'].nunique()}.")

# 2.4. Пропуски скидки и пола.
discount_missing = int(orders["Скидка_процент"].isna().sum())
orders["Скидка_процент"] = orders["Скидка_процент"].fillna(0)
gender_missing = int(customers["Пол"].isna().sum())
customers["Пол"] = customers["Пол"].fillna("Не указан")
print(f"2.4. «Скидка_процент»: заполнено {discount_missing} пропусков нулём; "
      f"«Пол»: заполнено {gender_missing} пропусков значением «Не указан».")

# 2.5. Город: пробелы и регистр.
cities_before = customers["Город"].nunique()
customers["Город"] = customers["Город"].str.strip().str.title()
cities_after = customers["Город"].nunique()
print(f"2.5. Город нормализован (strip + title): {cities_before} вариантов → "
      f"{cities_after} городов: {', '.join(sorted(customers['Город'].unique()))}.")

# customer_id после очистки можно хранить как nullable Int64 (пропуски сохраняются).
orders["customer_id"] = orders["customer_id"].astype("Int64")

# 2.6. Бренд и себестоимость.
products["Бренд"] = products["Бренд"].str.strip()
cost_missing = int(products["Себестоимость"].isna().sum())
products["Себестоимость"] = products.groupby("Категория")["Себестоимость"].transform(
    lambda s: s.fillna(s.median())
)
print(f"2.6. «Бренд» очищен от пробелов; «Себестоимость»: заполнено {cost_missing} "
      f"пропусков медианой по категории; осталось пропусков: "
      f"{int(products['Себестоимость'].isna().sum())}.")

# Даты клиентов нужны для RFM и когортного анализа (блок 10).
customers["Дата_рождения"] = pd.to_datetime(customers["Дата_рождения"], errors="coerce")
customers["Дата_регистрации"] = pd.to_datetime(customers["Дата_регистрации"], errors="coerce")

print("\nКонтроль после очистки:")
print(f"  orders:    {orders.shape[0]} строк × {orders.shape[1]} столбцов "
      f"(было {orders_raw.shape[0]});")
print(f"  customers: {customers.shape[0]} строк × {customers.shape[1]} столбцов "
      f"(было {customers_raw.shape[0]});")
print(f"  products:  {products.shape[0]} строк × {products.shape[1]} столбцов; "
      f"returns: {returns.shape[0]} строк × {returns.shape[1]} столбцов.")

# ======================================================================
# БЛОК 3. Новые признаки, фильтрация, сортировка
# ======================================================================
section("БЛОК 3. Новые признаки, фильтрация, сортировка")

# Справочники товаров (для map и для широкой таблицы в блоке 5).
product_name = products.set_index("product_id")["Наименование"]
product_category = products.set_index("product_id")["Категория"]
product_brand = products.set_index("product_id")["Бренд"]
product_cost = products.set_index("product_id")["Себестоимость"]

# 3.1. Выручка.
orders["Выручка"] = (
    orders["Количество"] * orders["Цена"] * (1 - orders["Скидка_процент"] / 100)
)
print(f"3.1. «Выручка» рассчитана; сумма: {fmt_money_million(orders['Выручка'].sum())}.")

# 3.2. Себестоимость позиции и прибыль.
orders["Себестоимость_единицы"] = orders["product_id"].map(product_cost)
orders["Себестоимость_позиции"] = orders["Себестоимость_единицы"] * orders["Количество"]
orders["Прибыль"] = orders["Выручка"] - orders["Себестоимость_позиции"]
print(f"3.2. «Прибыль» рассчитана; сумма: {fmt_money_million(orders['Прибыль'].sum())}; "
      f"пропусков себестоимости: {int(orders['Себестоимость_единицы'].isna().sum())}.")

# 3.3. Год и месяц.
orders["Год"] = orders["Дата"].dt.year
orders["Месяц"] = orders["Дата"].dt.month
print(f"3.3. Добавлены «Год» и «Месяц»; период: {orders['Год'].min()}–{orders['Год'].max()}.")

# 3.4. Топ-10 онлайн-заказов со скидкой по выручке.
online_discount = orders[
    (orders["Канал"] == "Онлайн") & (orders["Скидка_процент"] > 0)
].copy()
top10_online_discount = online_discount.sort_values("Выручка", ascending=False).head(10).copy()
top10_online_discount["Наименование"] = top10_online_discount["product_id"].map(product_name)
top10_online_discount["Категория"] = top10_online_discount["product_id"].map(product_category)
print(f"3.4. Онлайн-заказов со скидкой: {len(online_discount)}. Топ-10 по выручке:")
print_df(
    top10_online_discount[
        ["order_id", "Дата", "Наименование", "Категория", "Количество",
         "Цена", "Скидка_процент", "Выручка"]
    ].reset_index(drop=True),
    index=False,
)

# ======================================================================
# БЛОК 4. Группировки и агрегация
# ======================================================================
section("БЛОК 4. Группировки и агрегация")

orders_cat = orders.merge(products[["product_id", "Категория"]], on="product_id", how="left")

# 4.1. Выручка по категориям.
by_category_revenue = (
    orders_cat.groupby("Категория", as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
    .reset_index(drop=True)
)
print("4.1. Выручка по категориям (по убыванию):")
print_df(by_category_revenue, index=False)

# 4.2. Выручка по каналам.
by_channel = (
    orders.groupby("Канал", as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
    .reset_index(drop=True)
)
by_channel["Доля_выручки"] = by_channel["Выручка"] / by_channel["Выручка"].sum()
print("\n4.2. Выручка по каналам продаж:")
print_df(by_channel, index=False)

# 4.3. Средний чек = средняя суммарная выручка на один order_id.
avg_check = orders.groupby("order_id")["Выручка"].sum().mean()
print(f"\n4.3. Средний чек (на один уникальный order_id): {avg_check:,.2f} ₽".replace(",", " "))

# 4.4. Несколько метрик одним agg по категориям.
by_category_agg = (
    orders_cat.groupby("Категория")
    .agg(
        Выручка=("Выручка", "sum"),
        Заказов=("order_id", "nunique"),
        Средняя_скидка=("Скидка_процент", "mean"),
    )
    .sort_values("Выручка", ascending=False)
)
print("\n4.4. Метрики по категориям (sum выручки, число заказов, средняя скидка):")
print_df(by_category_agg)

total_revenue = orders["Выручка"].sum()
total_profit = orders["Прибыль"].sum()
leader = by_category_revenue.iloc[0]
runner_up = by_category_revenue.iloc[1]
third = by_category_revenue.iloc[2]
online_row = by_channel.set_index("Канал").loc["Онлайн"]
shop_row = by_channel.set_index("Канал").loc["Магазин"]
max_discount_cat = by_category_agg["Средняя_скидка"].idxmax()
max_orders_cat = by_category_agg["Заказов"].idxmax()
conclusions["4"] = (
    f"Лидер по выручке — «{leader['Категория']}»: {fmt_money_million(leader['Выручка'])} "
    f"({fmt_pct(leader['Выручка'] / total_revenue)} всей выручки); далее идут "
    f"«{runner_up['Категория']}» ({fmt_money_million(runner_up['Выручка'])}) и "
    f"«{third['Категория']}» ({fmt_money_million(third['Выручка'])}). "
    f"Онлайн приносит {fmt_money_million(online_row['Выручка'])} "
    f"({fmt_pct(online_row['Доля_выручки'])}) против "
    f"{fmt_money_million(shop_row['Выручка'])} ({fmt_pct(shop_row['Доля_выручки'])}) "
    f"у магазинов. Средний чек — {fmt_num(avg_check)} ₽; самая высокая средняя скидка — "
    f"у категории «{max_discount_cat}» "
    f"({fmt_dec(by_category_agg.loc[max_discount_cat, 'Средняя_скидка'], 2)}%), а больше всего "
    f"заказов — у категории «{max_orders_cat}» "
    f"({fmt_num(by_category_agg.loc[max_orders_cat, 'Заказов'])})."
)

# ======================================================================
# БЛОК 5. Объединение таблиц (merge)
# ======================================================================
section("БЛОК 5. Объединение таблиц (merge)")

# 5.1. Широкая таблица: заказы + товар + клиент (только left join).
wide = orders.merge(
    products[["product_id", "Наименование", "Категория", "Бренд"]],
    on="product_id", how="left",
)
wide = wide.merge(
    customers[["customer_id", "ФИО", "Город", "Сегмент"]],
    on="customer_id", how="left",
)
print(f"5.1. Широкая таблица: {wide.shape[0]} строк × {wide.shape[1]} столбцов.")
print(f"     Выручка до merge: {fmt_money_million(total_revenue)}; "
      f"после merge: {fmt_money_million(wide['Выручка'].sum())}.")
print_df(
    wide[["order_id", "Дата", "Наименование", "Категория", "Бренд",
          "Город", "Сегмент", "Выручка"]].head(),
    index=False,
)

# 5.2. Топ-5 городов по выручке (NaN-город не входит в рейтинг, но выручка сохранена).
top_cities = (
    wide.groupby("Город", as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
    .head(5)
    .reset_index(drop=True)
)
top_cities["Доля_выручки"] = top_cities["Выручка"] / total_revenue
print("\n5.2. Топ-5 городов по выручке:")
print_df(top_cities, index=False)

no_customer_mask = wide["customer_id"].isna()
no_customer_orders = int(no_customer_mask.sum())
no_customer_revenue = float(wide.loc[no_customer_mask, "Выручка"].sum())
print(f"     Заказов без customer_id: {no_customer_orders}; их выручка: "
      f"{fmt_money_million(no_customer_revenue)} (сохранена в общих итогах).")

# 5.3. Сегменты клиентов.
by_segment = (
    wide.groupby("Сегмент")
    .agg(
        Выручка=("Выручка", "sum"),
        Заказов=("order_id", "nunique"),
        Средний_чек=("Выручка", "mean"),
    )
    .reindex(["Новый", "Постоянный", "VIP"])
)
by_segment["Доля_выручки"] = by_segment["Выручка"] / total_revenue
print("\n5.3. Сегменты клиентов:")
print_df(by_segment)

top_city = top_cities.iloc[0]
best_seg_check = by_segment["Средний_чек"].idxmax()
worst_seg_check = by_segment["Средний_чек"].idxmin()
conclusions["5"] = (
    f"В топ-5 городов по выручке вошли {', '.join(top_cities['Город'].tolist())}; "
    f"лидирует {top_city['Город']} — {fmt_money_million(top_city['Выручка'])}. "
    f"Сегменты близки по выручке: VIP — {fmt_money_million(by_segment.loc['VIP', 'Выручка'])}, "
    f"Новый — {fmt_money_million(by_segment.loc['Новый', 'Выручка'])}, Постоянный — "
    f"{fmt_money_million(by_segment.loc['Постоянный', 'Выручка'])}; при этом средний чек выше "
    f"у сегмента «{best_seg_check}» ({fmt_num(by_segment.loc[best_seg_check, 'Средний_чек'])} ₽), "
    f"а ниже — у «{worst_seg_check}» ({fmt_num(by_segment.loc[worst_seg_check, 'Средний_чек'])} ₽). "
    f"{no_customer_orders} заказов ({fmt_pct(no_customer_orders / len(wide))}) не привязаны "
    f"к клиенту; их выручка {fmt_money_million(no_customer_revenue)} учтена в общих итогах, "
    f"но не отнесена к городам и сегментам."
)

# ======================================================================
# БЛОК 6. Сводные таблицы и анализ возвратов
# ======================================================================
section("БЛОК 6. Сводные таблицы и анализ возвратов")

# 6.1. Pivot: Категория × Канал.
pivot_cat_channel = pd.pivot_table(
    wide,
    index="Категория",
    columns="Канал",
    values="Выручка",
    aggfunc="sum",
    fill_value=0,
)
pivot_cat_channel["Итого"] = pivot_cat_channel.sum(axis=1)
pivot_cat_channel = pivot_cat_channel[["Онлайн", "Магазин", "Итого"]].sort_values(
    "Итого", ascending=False
)
print("6.1. Сводная таблица «Категория × Канал» (сумма выручки):")
print_df(pivot_cat_channel)

# 6.2. Возвраты: категория и причина.
returns_cat = returns.merge(
    wide[["order_id", "product_id", "Наименование", "Категория", "Канал"]],
    on="order_id", how="left",
)
print(f"\n6.2. Возвратов без сопоставления с заказом: "
      f"{int(returns_cat['Категория'].isna().sum())}.")

ret_cat_agg = (
    returns_cat.groupby("Категория")
    .agg(Возвратов=("return_id", "count"), Возвращено_единиц=("Количество_возврата", "sum"))
    .sort_values("Возвращено_единиц", ascending=False)
    .reset_index()
)
print("Возвращённые единицы по категориям:")
print_df(ret_cat_agg, index=False)

ret_reason_agg = (
    returns_cat.groupby("Причина")
    .agg(Возвратов=("return_id", "count"), Возвращено_единиц=("Количество_возврата", "sum"))
    .sort_values("Возвращено_единиц", ascending=False)
    .reset_index()
)
print("\nВозвращённые единицы по причинам:")
print_df(ret_reason_agg, index=False)

# 6.3. Доля заказов с возвратом.
unique_orders = int(orders["order_id"].nunique())
returns_total = int(len(returns))
returned_orders = int(returns["order_id"].nunique())
return_share = returns_total / unique_orders
print(f"\n6.3. Возвратов: {returns_total}; уникальных заказов: {unique_orders}; "
      f"уникальных заказов с возвратом: {returned_orders}; "
      f"доля заказов с возвратом = {returns_total} / {unique_orders} = "
      f"{fmt_pct(return_share)}.")

# 6.4. Топ-5 товаров по числу возвратов.
top_returned_products = (
    returns_cat.groupby(["product_id", "Наименование", "Категория"])
    .agg(Возвратов=("return_id", "count"), Возвращено_единиц=("Количество_возврата", "sum"))
    .sort_values(["Возвратов", "Возвращено_единиц"], ascending=False)
    .head(5)
    .reset_index()
)
print("\n6.4. Топ-5 товаров по числу возвратов:")
print_df(top_returned_products, index=False)

online_leader_all = bool((pivot_cat_channel["Онлайн"] > pivot_cat_channel["Магазин"]).all())
top_ret_cat = ret_cat_agg.iloc[0]
top_ret_reason = ret_reason_agg.iloc[0]
top_ret_product = top_returned_products.iloc[0]
conclusions["6"] = (
    f"Онлайн лидирует по выручке во всех категориях. Основной объём возвратов приходится "
    f"на категории «{top_ret_cat['Категория']}» ({fmt_num(top_ret_cat['Возвращено_единиц'])} ед.) "
    f"и «{ret_cat_agg.iloc[1]['Категория']}» ({fmt_num(ret_cat_agg.iloc[1]['Возвращено_единиц'])} ед.); "
    f"главная причина — «{top_ret_reason['Причина']}» ({fmt_num(top_ret_reason['Возвращено_единиц'])} ед.). "
    f"Доля заказов с возвратом — {fmt_pct(return_share)} ({fmt_num(returns_total)} возвратов "
    f"на {fmt_num(unique_orders)} уникальных заказов). Чаще всего возвращают "
    f"«{top_ret_product['Наименование']}» ({fmt_num(top_ret_product['Возвратов'])} возвратов, "
    f"{fmt_num(top_ret_product['Возвращено_единиц'])} ед.)."
)

# ======================================================================
# БЛОК 7. Временные ряды и сезонность
# ======================================================================
section("БЛОК 7. Временные ряды и сезонность")

monthly = (
    orders.set_index("Дата")["Выручка"]
    .resample("ME")
    .sum()
    .rename("Выручка")
    .to_frame()
)
monthly["Скользящее_среднее_3мес"] = monthly["Выручка"].rolling(window=3).mean()
print("7.1. Помесячная выручка и скользящее среднее за 3 месяца:")
print_df(monthly)

best_month = monthly["Выручка"].idxmax()
worst_month = monthly["Выручка"].idxmin()
print(f"\n7.2. Лучший месяц: {month_ru(best_month)} — "
      f"{fmt_money_million(monthly.loc[best_month, 'Выручка'])}; худший: "
      f"{month_ru(worst_month)} — {fmt_money_million(monthly.loc[worst_month, 'Выручка'])}.")
print("7.3. Скользящее среднее за 3 месяца (первые два значения NaN — окно ещё не набрано):")
print_df(monthly[["Скользящее_среднее_3мес"]].dropna())

ma = monthly["Скользящее_среднее_3мес"].dropna()
ma_first_month = ma.index[0]
ma_max_month = ma.idxmax()
ma_last_month = ma.index[-1]
year_revenue = orders.groupby("Год")["Выручка"].sum()
conclusions["7"] = (
    f"Лучший месяц — {month_ru(best_month)} ({fmt_money_million(monthly.loc[best_month, 'Выручка'])}), "
    f"худший — {month_ru(worst_month)} ({fmt_money_million(monthly.loc[worst_month, 'Выручка'])}). "
    f"Скользящее среднее за 3 месяца выросло с {fmt_money_million(ma.loc[ma_first_month])} "
    f"в {month_ru(ma_first_month, True)} до {fmt_money_million(ma.loc[ma_max_month])} "
    f"в {month_ru(ma_max_month, True)}, а в {month_ru(ma_last_month, True)} снизилось до "
    f"{fmt_money_million(ma.loc[ma_last_month])}. "
    f"Сезонность выражена: в 2023 году выручка росла к октябрю–декабрю, в 2024 году максимум "
    f"пришёлся на октябрь; выручка 2024 года ({fmt_money_million(year_revenue.loc[2024])}) "
    f"в {fmt_dec(year_revenue.loc[2024] / year_revenue.loc[2023], 1)} раза больше 2023 года "
    f"({fmt_money_million(year_revenue.loc[2023])}), при этом декабрь 2024 года неполный "
    f"(данные по {orders['Дата'].max():%d.%m.%Y})."
)

# ======================================================================
# БЛОК 8. Визуализация (matplotlib) — сохранение PNG
# ======================================================================
section("БЛОК 8. Визуализация (matplotlib)")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.unicode_minus": False,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
})
BLUE = "#4C78A8"
ORANGE = "#F58518"
RED = "#E45756"
GREEN = "#54A24B"
TEAL = "#72B7B2"

# 8.1. Столбчатая диаграмма выручки по категориям.
fig, ax = plt.subplots(figsize=(10, 6))
cat_vals = by_category_revenue["Выручка"] / 1e6
bars = ax.bar(by_category_revenue["Категория"], cat_vals, color=BLUE)
ax.set_title("Выручка по категориям товаров, 2023–2024")
ax.set_xlabel("Категория товара")
ax.set_ylabel("Выручка, млн ₽")
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)
for bar, value in zip(bars, cat_vals):
    ax.text(bar.get_x() + bar.get_width() / 2, value + 1.2, f"{value:.1f}".replace(".", ","),
            ha="center", va="bottom", fontsize=9)
ax.set_ylim(0, cat_vals.max() * 1.15)
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
chart1 = CHARTS_DIR / "01_vyruchka_po_kategoriyam.png"
plt.savefig(chart1, dpi=160, bbox_inches="tight")
plt.close(fig)
print(f"8.1. Сохранён график: {chart1.name}")

# 8.2. Линейный график помесячной динамики выручки.
fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(monthly.index, monthly["Выручка"] / 1e6, marker="o", linewidth=2,
        color=RED, label="Выручка за месяц")
ax.plot(monthly.index, monthly["Скользящее_среднее_3мес"] / 1e6, linestyle="--",
        linewidth=2, color=GREEN, label="Скользящее среднее за 3 мес.")
ax.set_title("Помесячная динамика выручки, 2023–2024")
ax.set_xlabel("Месяц")
ax.set_ylabel("Выручка, млн ₽")
ax.grid(alpha=0.3)
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m.%Y"))
plt.xticks(rotation=45, ha="right")
ax.legend()
plt.tight_layout()
chart2 = CHARTS_DIR / "02_dinamika_vyruchki_po_mesyacam.png"
plt.savefig(chart2, dpi=160, bbox_inches="tight")
plt.close(fig)
print(f"8.2. Сохранён график: {chart2.name}")

# 8.3. Круговая диаграмма долей каналов продаж.
channel_pie = by_channel.set_index("Канал").reindex(["Онлайн", "Магазин"])
fig, ax = plt.subplots(figsize=(7.5, 7))
wedges, texts, autotexts = ax.pie(
    channel_pie["Выручка"],
    labels=channel_pie.index,
    autopct=lambda p: f"{p:.1f}%".replace(".", ","),
    startangle=90,
    colors=[BLUE, ORANGE],
    wedgeprops={"edgecolor": "white", "linewidth": 2},
    textprops={"fontsize": 12},
)
for autotext in autotexts:
    autotext.set_color("white")
    autotext.set_fontweight("bold")
ax.set_title("Доли каналов продаж по выручке, 2023–2024")
ax.legend(
    wedges,
    [f"{name}: {fmt_money_million(value)}" for name, value in channel_pie["Выручка"].items()],
    loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False,
)
ax.axis("equal")
plt.tight_layout()
chart3 = CHARTS_DIR / "03_doli_kanalov.png"
plt.savefig(chart3, dpi=160, bbox_inches="tight")
plt.close(fig)
print(f"8.3. Сохранён график: {chart3.name}")

# 8.4. Горизонтальная диаграмма топ-10 товаров по выручке.
top10_products = (
    wide.groupby(["product_id", "Наименование", "Категория"], as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
    .head(10)
    .reset_index(drop=True)
)
plot_products = top10_products.sort_values("Выручка", ascending=True)
fig, ax = plt.subplots(figsize=(11, 6.5))
vals = plot_products["Выручка"] / 1e6
bars = ax.barh(plot_products["Наименование"], vals, color=TEAL)
ax.set_title("Топ-10 товаров по выручке, 2023–2024")
ax.set_xlabel("Выручка, млн ₽")
ax.set_ylabel("Товар")
ax.grid(axis="x", alpha=0.3)
ax.set_axisbelow(True)
for bar, value in zip(bars, vals):
    ax.text(value + 0.12, bar.get_y() + bar.get_height() / 2,
            f"{value:.1f}".replace(".", ","), va="center", fontsize=9)
ax.set_xlim(0, vals.max() * 1.15)
plt.tight_layout()
chart4 = CHARTS_DIR / "04_top10_tovarov_po_vyruchke.png"
plt.savefig(chart4, dpi=160, bbox_inches="tight")
plt.close(fig)
print(f"8.4. Сохранён график: {chart4.name}")

# ======================================================================
# БЛОК 9. Выгрузка аналитического отчёта в Excel
# ======================================================================
section("БЛОК 9. Выгрузка аналитического отчёта в Excel")

# --- Таблицы для отчёта -----------------------------------------------------

by_category_full = (
    wide.groupby("Категория")
    .agg(
        Выручка=("Выручка", "sum"),
        Прибыль=("Прибыль", "sum"),
        Заказов=("order_id", "nunique"),
        Средний_чек=("Выручка", "mean"),
        Средняя_скидка=("Скидка_процент", "mean"),
    )
    .sort_values("Выручка", ascending=False)
    .reset_index()
)
by_category_full["Доля_выручки"] = by_category_full["Выручка"] / total_revenue
by_category_full["Рентабельность"] = by_category_full["Прибыль"] / by_category_full["Выручка"]
by_category_full = by_category_full[
    ["Категория", "Выручка", "Прибыль", "Доля_выручки", "Заказов",
     "Средний_чек", "Средняя_скидка", "Рентабельность"]
]

by_month_out = monthly.reset_index()
by_month_out["Дата"] = by_month_out["Дата"].dt.strftime("%Y-%m")
by_month_out = by_month_out.rename(columns={"Дата": "Месяц"})

# Топ-10 товаров: выручка, прибыль, продажи, заказы и возвраты.
product_stats = (
    wide.groupby(["product_id", "Наименование", "Категория"], as_index=False)
    .agg(
        Выручка=("Выручка", "sum"),
        Прибыль=("Прибыль", "sum"),
        Продано_шт=("Количество", "sum"),
        Заказов=("order_id", "nunique"),
    )
    .sort_values("Выручка", ascending=False)
    .head(10)
    .reset_index(drop=True)
)
product_stats.insert(0, "Место", range(1, len(product_stats) + 1))
return_stats = (
    returns_cat.groupby("product_id")
    .agg(Возвратов=("return_id", "count"), Возвращено_единиц=("Количество_возврата", "sum"))
)
product_stats = product_stats.merge(return_stats, on="product_id", how="left")
product_stats["Возвратов"] = product_stats["Возвратов"].fillna(0).astype(int)
product_stats["Возвращено_единиц"] = product_stats["Возвращено_единиц"].fillna(0).astype(int)
product_stats = product_stats[
    ["Место", "product_id", "Наименование", "Категория", "Выручка", "Прибыль",
     "Продано_шт", "Заказов", "Возвратов", "Возвращено_единиц"]
]

by_channel_out = by_channel.copy()
pivot_out = pivot_cat_channel.reset_index()

period_start = orders["Дата"].min().strftime("%d.%m.%Y")
period_end = orders["Дата"].max().strftime("%d.%m.%Y")
online_share = float(by_channel.set_index("Канал").loc["Онлайн", "Доля_выручки"])

summary = pd.DataFrame(
    [
        ("Период данных", f"{period_start} – {period_end}"),
        ("Заказов после очистки", int(len(orders))),
        ("Клиентов после очистки", int(len(customers))),
        ("Товаров в каталоге", int(len(products))),
        ("Поставщиков", int(len(suppliers))),
        ("Выручка, ₽", float(total_revenue)),
        ("Прибыль, ₽", float(total_profit)),
        ("Рентабельность по прибыли", float(total_profit / total_revenue)),
        ("Средний чек, ₽", float(avg_check)),
        ("Доля заказов с возвратом", float(return_share)),
        ("Доля онлайн-выручки", float(online_share)),
        ("Категория-лидер по выручке", str(leader["Категория"])),
        ("Лучший месяц", month_ru(best_month)),
        ("Худший месяц", month_ru(worst_month)),
    ],
    columns=["Показатель", "Значение"],
)

with pd.ExcelWriter(REPORT_PATH, engine="openpyxl") as writer:
    summary.to_excel(writer, sheet_name="Сводка", index=False)
    by_category_full.to_excel(writer, sheet_name="По категориям", index=False)
    by_month_out.to_excel(writer, sheet_name="По месяцам", index=False)
    product_stats.to_excel(writer, sheet_name="Топ товаров", index=False)
    by_channel_out.to_excel(writer, sheet_name="По каналам", index=False)
    pivot_out.to_excel(writer, sheet_name="Категория x Канал", index=False)
    ret_cat_agg.to_excel(writer, sheet_name="Возвраты по категориям", index=False)
    ret_reason_agg.to_excel(writer, sheet_name="Возвраты по причинам", index=False)
    top_returned_products.to_excel(writer, sheet_name="Топ возвратов", index=False)

# --- Оформление через openpyxl ---------------------------------------------
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
LEADER_FILL = PatternFill("solid", fgColor="E2EFDA")
THIN_BORDER = Border(bottom=Side(style="thin", color="D9E1F2"))
CURRENCY_FMT = '#,##0" ₽"'
PERCENT_FMT = "0.00%"


def style_sheet(
    ws,
    header_row: int = 1,
    number_formats: dict[str, str] | None = None,
    autofilter: bool = True,
    freeze: bool = True,
) -> None:
    """Оформить шапку, ширину столбцов и числовые форматы листа."""
    last_col = ws.max_column
    for col_idx in range(1, last_col + 1):
        cell = ws.cell(row=header_row, column=col_idx)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[header_row].height = 30

    if freeze:
        ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    if autofilter and ws.max_row > header_row:
        ws.auto_filter.ref = ws.dimensions

    # Автоширина по максимальной длине содержимого.
    for col_idx in range(1, last_col + 1):
        col_letter = get_column_letter(col_idx)
        max_len = 0
        for row_idx in range(1, ws.max_row + 1):
            value = ws.cell(row=row_idx, column=col_idx).value
            if value is None:
                continue
            for part in str(value).split("\n"):
                max_len = max(max_len, len(part))
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, 10), 55)

    if number_formats:
        headers = {
            ws.cell(row=header_row, column=c).value: c
            for c in range(1, last_col + 1)
        }
        for header, fmt in number_formats.items():
            if header in headers:
                col_idx = headers[header]
                for row_idx in range(header_row + 1, ws.max_row + 1):
                    ws.cell(row=row_idx, column=col_idx).number_format = fmt

    # Лёгкие разделители под шапкой.
    for col_idx in range(1, last_col + 1):
        ws.cell(row=header_row, column=col_idx).border = THIN_BORDER


wb = load_workbook(REPORT_PATH)

style_sheet(wb["Сводка"], autofilter=False)
style_sheet(
    wb["По категориям"],
    number_formats={
        "Выручка": CURRENCY_FMT, "Прибыль": CURRENCY_FMT, "Средний_чек": CURRENCY_FMT,
        "Доля_выручки": PERCENT_FMT, "Средняя_скидка": '0.00"%"',
        "Рентабельность": PERCENT_FMT, "Заказов": "#,##0",
    },
)
style_sheet(
    wb["По месяцам"],
    number_formats={"Выручка": CURRENCY_FMT, "Скользящее_среднее_3мес": CURRENCY_FMT},
)
style_sheet(
    wb["Топ товаров"],
    number_formats={
        "Выручка": CURRENCY_FMT, "Прибыль": CURRENCY_FMT,
        "Продано_шт": "#,##0", "Заказов": "#,##0", "Возвратов": "#,##0",
        "Возвращено_единиц": "#,##0",
    },
)
style_sheet(
    wb["По каналам"],
    number_formats={"Выручка": CURRENCY_FMT, "Доля_выручки": PERCENT_FMT},
)
style_sheet(
    wb["Категория x Канал"],
    number_formats={"Онлайн": CURRENCY_FMT, "Магазин": CURRENCY_FMT, "Итого": CURRENCY_FMT},
)
for sheet_name in ["Возвраты по категориям", "Возвраты по причинам", "Топ возвратов"]:
    style_sheet(
        wb[sheet_name],
        number_formats={"Возвратов": "#,##0", "Возвращено_единиц": "#,##0"},
    )

# «Сводка»: формат значений по смыслу строки.
ws_summary = wb["Сводка"]
for row_idx in range(2, ws_summary.max_row + 1):
    metric = str(ws_summary.cell(row=row_idx, column=1).value)
    value_cell = ws_summary.cell(row=row_idx, column=2)
    if "₽" in metric:
        value_cell.number_format = CURRENCY_FMT
    elif "Рентабельность" in metric or "Доля" in metric:
        value_cell.number_format = PERCENT_FMT
    elif metric in {"Заказов после очистки", "Клиентов после очистки",
                    "Товаров в каталоге", "Поставщиков"}:
        value_cell.number_format = "#,##0"

# «По категориям»: выделяем строку категории-лидера.
ws_cat = wb["По категориям"]
headers_cat = {
    ws_cat.cell(row=1, column=c).value: c for c in range(1, ws_cat.max_column + 1)
}
revenue_col = headers_cat["Выручка"]
leader_row = max(
    range(2, ws_cat.max_row + 1),
    key=lambda r: ws_cat.cell(row=r, column=revenue_col).value or 0,
)
for col_idx in range(1, ws_cat.max_column + 1):
    cell = ws_cat.cell(row=leader_row, column=col_idx)
    cell.fill = LEADER_FILL
    cell.font = Font(bold=True)

# Цвета вкладок: основные листы — синие, дополнительные — серые.
for sheet_name in ["Сводка", "По категориям", "По месяцам", "Топ товаров"]:
    wb[sheet_name].sheet_properties.tabColor = "1F4E78"
wb.save(REPORT_PATH)
print(f"9.1–9.3. Отчёт сохранён: {REPORT_PATH.name}; листы: "
      f"{', '.join(wb.sheetnames)}.")
print(f"         Оформлены шапка, ширины, числовые форматы; строка лидера "
      f"«{ws_cat.cell(row=leader_row, column=1).value}» выделена зелёным.")

# ======================================================================
# БЛОК 10. Повышенная сложность: ABC, RFM, когорты
# ======================================================================
section("БЛОК 10. Повышенная сложность: ABC-анализ, RFM, когорты")

# ----------------------------------------------------------------------
# 10.1. ABC-анализ товаров по выручке.
# ----------------------------------------------------------------------
abc = (
    wide.groupby(["product_id", "Наименование", "Категория"], as_index=False)["Выручка"]
    .sum()
    .sort_values("Выручка", ascending=False)
    .reset_index(drop=True)
)
abc["Доля"] = abc["Выручка"] / abc["Выручка"].sum()
abc["Накопленная_доля"] = abc["Доля"].cumsum()
abc["Группа"] = np.select(
    [abc["Накопленная_доля"] <= 0.80, abc["Накопленная_доля"] <= 0.95],
    ["A", "B"],
    default="C",
)
abc_summary = (
    abc.groupby("Группа")
    .agg(Товаров=("product_id", "count"), Выручка=("Выручка", "sum"), Доля=("Доля", "sum"))
    .reindex(["A", "B", "C"])
)
print("10.1. ABC-анализ товаров (A — накопленная доля до 80%, B — 80–95%, C — остальное):")
print_df(abc_summary)
print("\nПервые 10 товаров ABC-таблицы:")
print_df(abc.head(10), index=False)

# ----------------------------------------------------------------------
# 10.2. RFM-сегментация клиентов.
# ----------------------------------------------------------------------
snapshot = orders["Дата"].max()
rfm = (
    orders.dropna(subset=["customer_id"])
    .assign(customer_id=lambda d: d["customer_id"].astype(int))
    .groupby("customer_id")
    .agg(
        Recency=("Дата", lambda s: (snapshot - s.max()).days),
        Frequency=("order_id", "nunique"),
        Monetary=("Выручка", "sum"),
    )
    .reset_index()
)


def rfm_score(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    """Оценка 1–5 по перцентилям (1 — худшие 20%, 5 — лучшие 20%)."""
    pct = series.rank(method="average", pct=True)
    labels = [1, 2, 3, 4, 5] if higher_is_better else [5, 4, 3, 2, 1]
    return pd.cut(
        pct,
        bins=[0, 0.2, 0.4, 0.6, 0.8, 1.0000001],
        labels=labels,
        include_lowest=True,
    ).astype(int)


rfm["R"] = rfm_score(rfm["Recency"], higher_is_better=False)
rfm["F"] = rfm_score(rfm["Frequency"], higher_is_better=True)
rfm["M"] = rfm_score(rfm["Monetary"], higher_is_better=True)
rfm["RFM"] = rfm["R"].astype(str) + rfm["F"].astype(str) + rfm["M"].astype(str)
rfm["Сумма_баллов"] = rfm[["R", "F", "M"]].sum(axis=1)


def rfm_segment(row: pd.Series) -> str:
    r, f, m = row["R"], row["F"], row["M"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Лучшие"
    if r >= 4 and f >= 3 and m >= 3:
        return "Перспективные"
    if r <= 2 and f >= 3 and m >= 3:
        return "В зоне риска"
    if r <= 2 and f <= 2:
        return "Потерянные"
    return "Обычные"


rfm["Сегмент_RFM"] = rfm.apply(rfm_segment, axis=1)
rfm_out = (
    rfm.merge(
        customers[["customer_id", "ФИО", "Город", "Сегмент"]].rename(
            columns={"Сегмент": "Сегмент_клиента"}
        ),
        on="customer_id", how="left",
    )
    .sort_values(["Сумма_баллов", "Monetary"], ascending=[False, False])
    .reset_index(drop=True)
)
rfm_out = rfm_out[
    ["customer_id", "ФИО", "Город", "Сегмент_клиента", "Recency", "Frequency",
     "Monetary", "R", "F", "M", "RFM", "Сумма_баллов", "Сегмент_RFM"]
]
rfm_segment_counts = rfm["Сегмент_RFM"].value_counts()
print(f"\n10.2. RFM-сегментация: {len(rfm)} клиентов с покупками; дата среза — "
      f"{snapshot:%d.%m.%Y}.")
print("Распределение сегментов RFM:")
print_df(rfm_segment_counts.to_frame("Клиентов"))
best_rfm_mask = rfm["Сегмент_RFM"] == "Лучшие"
best_rfm_count = int(best_rfm_mask.sum())
best_rfm_revenue_share = float(rfm.loc[best_rfm_mask, "Monetary"].sum() / rfm["Monetary"].sum())
print("\nТоп-10 клиентов по сумме RFM-баллов и денежной ценности:")
print_df(
    rfm_out[["customer_id", "ФИО", "Recency", "Frequency", "Monetary",
             "R", "F", "M", "Сумма_баллов", "Сегмент_RFM"]].head(10),
    index=False,
)

# ----------------------------------------------------------------------
# 10.3. Когортный анализ.
# ----------------------------------------------------------------------
customers["Когорта"] = customers["Дата_регистрации"].dt.to_period("M")
orders_with_customers = orders.dropna(subset=["customer_id"]).copy()
orders_with_customers["customer_id"] = orders_with_customers["customer_id"].astype(int)
orders_with_customers["Месяц_покупки"] = orders_with_customers["Дата"].dt.to_period("M")

cohort_orders = orders_with_customers.merge(
    customers[["customer_id", "Когорта"]], on="customer_id", how="left"
)
cohort_orders["offset"] = (
    cohort_orders["Месяц_покупки"] - cohort_orders["Когорта"]
).apply(lambda v: v.n if hasattr(v, "n") else int(v))

before_reg_mask = cohort_orders["offset"] < 0
before_reg_customers = int(cohort_orders.loc[before_reg_mask, "customer_id"].nunique())
before_reg_orders = int(before_reg_mask.sum())
print(f"\n10.3. Когорты по месяцу регистрации. Обнаружена особенность данных: "
      f"у {before_reg_customers} клиентов есть покупки раньше даты регистрации "
      f"({before_reg_orders} заказов). В матрице удержания учитываются только "
      f"покупки начиная с месяца регистрации (offset >= 0).")

cohort_sizes = customers.groupby("Когорта")["customer_id"].nunique()
positive_orders = cohort_orders[cohort_orders["offset"] >= 0]
cohort_retention = (
    positive_orders.groupby(["Когорта", "offset"])["customer_id"]
    .nunique()
    .unstack(fill_value=0)
    .reindex(columns=range(0, 13), fill_value=0)
    .div(cohort_sizes, axis=0)
    .sort_index()
)
cohort_pct = (cohort_retention * 100).round(1)
cohort_pct.insert(0, "Размер_когорты", cohort_sizes.reindex(cohort_pct.index).values)
cohort_pct.columns = ["Размер_когорты"] + [f"M+{c}" for c in cohort_retention.columns]
cohort_pct.index = cohort_pct.index.astype(str)
cohort_pct.index.name = "Когорта"

print("\nУдержание по когортам регистрации, % (M+0 — месяц регистрации):")
print_df(cohort_pct)

# Среднее удержание по месяцам после регистрации (для когорт 2023+, где есть история заказов).
reg_2023 = cohort_retention[
    cohort_retention.index >= pd.Period("2023-01", freq="M")
]
reg_mean0 = float(reg_2023[0].mean() * 100)
reg_mean5 = float(reg_2023[5].mean() * 100)
print(f"\nСреднее удержание по когортам регистрации 2023+: месяц 0 — {reg_mean0:.1f}%, "
      f"месяц 5 — {reg_mean5:.1f}%.")

# Дополнительно: когорты по месяцу первой покупки (устойчивее к аномалии дат регистрации).
first_purchase = (
    orders_with_customers.groupby("customer_id")["Месяц_покупки"]
    .min()
    .rename("Когорта_первой_покупки")
    .reset_index()
)
fp_orders = orders_with_customers.merge(first_purchase, on="customer_id", how="left")
fp_orders["offset"] = (
    fp_orders["Месяц_покупки"] - fp_orders["Когорта_первой_покупки"]
).apply(lambda v: v.n if hasattr(v, "n") else int(v))
fp_sizes = first_purchase.groupby("Когорта_первой_покупки")["customer_id"].nunique()
fp_retention = (
    fp_orders.groupby(["Когорта_первой_покупки", "offset"])["customer_id"]
    .nunique()
    .unstack(fill_value=0)
    .reindex(columns=range(0, 13), fill_value=0)
    .div(fp_sizes, axis=0)
    .sort_index()
)
fp_pct = (fp_retention * 100).round(1)
fp_pct.insert(0, "Размер_когорты", fp_sizes.reindex(fp_pct.index).values)
fp_pct.columns = ["Размер_когорты"] + [f"M+{c}" for c in fp_retention.columns]
fp_pct.index = fp_pct.index.astype(str)
fp_pct.index.name = "Когорта_первой_покупки"

print("\nДополнительно — удержание по когортам первой покупки, %:")
print_df(fp_pct)

fp_mean1 = float(fp_retention[1].mean() * 100)
fp_after_first_mean = float(fp_retention.loc[:, 1:].mean().mean() * 100)

# --- Добавляем листы блока 10 в отчёт --------------------------------------
with pd.ExcelWriter(REPORT_PATH, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
    abc.to_excel(writer, sheet_name="ABC", index=False)
    rfm_out.to_excel(writer, sheet_name="RFM", index=False)
    cohort_pct.to_excel(writer, sheet_name="Когорты", index=True)
    fp_pct.to_excel(writer, sheet_name="Когорты (1-я покупка)", index=True)

wb = load_workbook(REPORT_PATH)
style_sheet(
    wb["ABC"],
    number_formats={
        "Выручка": CURRENCY_FMT, "Доля": PERCENT_FMT, "Накопленная_доля": PERCENT_FMT,
    },
)
style_sheet(
    wb["RFM"],
    number_formats={
        "Monetary": CURRENCY_FMT, "Recency": "#,##0", "Frequency": "#,##0",
        "R": "#,##0", "F": "#,##0", "M": "#,##0", "Сумма_баллов": "#,##0",
    },
)
for sheet_name in ["Когорты", "Когорты (1-я покупка)"]:
    ws_cohort = wb[sheet_name]
    cohort_formats = {}
    for col_idx in range(1, ws_cohort.max_column + 1):
        header = str(ws_cohort.cell(row=1, column=col_idx).value or "")
        if header.startswith("M+"):
            cohort_formats[header] = '0.0"%"'
        elif header == "Размер_когорты":
            cohort_formats[header] = "#,##0"
    style_sheet(ws_cohort, number_formats=cohort_formats, autofilter=False)
for sheet_name in ["ABC", "RFM", "Когорты", "Когорты (1-я покупка)"]:
    wb[sheet_name].sheet_properties.tabColor = "7F7F7F"
wb.save(REPORT_PATH)
print(f"\nДополнительные листы ABC, RFM, Когорты добавлены в {REPORT_PATH.name}.")

# ---------------------------------------------------------------------------
# Выводы блока 10.
# ---------------------------------------------------------------------------
a_count = int(abc_summary.loc["A", "Товаров"])
b_count = int(abc_summary.loc["B", "Товаров"])
c_count = int(abc_summary.loc["C", "Товаров"])
a_share = float(abc_summary.loc["A", "Доля"])
b_share = float(abc_summary.loc["B", "Доля"])
c_share = float(abc_summary.loc["C", "Доля"])
best_avg_monetary = float(rfm.loc[best_rfm_mask, "Monetary"].mean())
best_avg_frequency = float(rfm.loc[best_rfm_mask, "Frequency"].mean())
conclusions["10"] = (
    f"ABC-анализ: группа A — {a_count} {plural_ru(a_count, 'товар', 'товара', 'товаров')} "
    f"(из {len(abc)}) — {fmt_pct(a_share)} выручки, группа B — {b_count} "
    f"{plural_ru(b_count, 'товар', 'товара', 'товаров')} — {fmt_pct(b_share)}, группа C — "
    f"{c_count} {plural_ru(c_count, 'товар', 'товара', 'товаров')} — {fmt_pct(c_share)}. "
    f"RFM: {best_rfm_count} клиентов из {len(rfm)} отнесены к «Лучшим» (R≥4, F≥4, M≥4); они дают "
    f"{fmt_pct(best_rfm_revenue_share)} выручки, в среднем {fmt_dec(best_avg_frequency, 1)} заказа и "
    f"{fmt_num(best_avg_monetary)} ₽ на клиента. "
    f"Когорты: у {before_reg_customers} клиентов первый заказ раньше даты регистрации "
    f"({before_reg_orders} {plural_ru(before_reg_orders, 'заказ', 'заказа', 'заказов')}), "
    f"поэтому в когортах по регистрации учитывались покупки с месяца "
    f"регистрации; в когортах 2023+ удержание растёт с {fmt_pct_num(reg_mean0)} в месяц 0 до "
    f"{fmt_pct_num(reg_mean5)} "
    f"к 5-му месяцу (в среднем по когортам). По когортам первой покупки удержание после первого "
    f"месяца составляет {fmt_pct_num(fp_mean1)}, далее в среднем "
    f"{fmt_pct_num(fp_after_first_mean)} в месяц."
)

# ======================================================================
# Краткие текстовые выводы к блокам 4–7 и 10
# ======================================================================
vyvody_lines = [
    "# Краткие выводы по практикуму «ТехноМаркет»",
    "",
    "## Очистка данных",
    "",
    f"- В `orders` было {len(orders_raw)} строк; удалено полных дубликатов — "
    f"{orders_dups_removed}, строк с «Количество ≤ 0» — {qty_removed}; осталось {len(orders)} строк.",
    f"- В `customers` было {len(customers_raw)} строк; удалено дубликатов — "
    f"{customers_dups_removed}; осталось {len(customers)} уникальных клиентов.",
    f"- Заполнены пропуски: «Скидка_процент» — {discount_missing} "
    f"{plural_ru(discount_missing, 'значение', 'значения', 'значений')} нулём, "
    f"«Пол» — {gender_missing} {plural_ru(gender_missing, 'значение', 'значения', 'значений')} "
    f"«Не указан», «Себестоимость» — {cost_missing} "
    f"{plural_ru(cost_missing, 'значение', 'значения', 'значений')} "
    f"медианой по категории. Города приведены к единому виду ({cities_after} городов).",
    "",
    "## Блок 4. Группировки и агрегация",
    "",
    conclusions["4"],
    "",
    "## Блок 5. Объединение таблиц (merge)",
    "",
    conclusions["5"],
    "",
    "## Блок 6. Сводные таблицы и анализ возвратов",
    "",
    conclusions["6"],
    "",
    "## Блок 7. Временные ряды и сезонность",
    "",
    conclusions["7"],
    "",
    "## Блок 10. Повышенная сложность: ABC, RFM, когорты",
    "",
    conclusions["10"],
    "",
]
CONCLUSIONS_PATH.write_text("\n".join(vyvody_lines), encoding="utf-8")

section("ГОТОВО")
print(f"Отчёт:       {REPORT_PATH}")
print(f"Графики:     {CHARTS_DIR}")
print(f"Выводы:      {CONCLUSIONS_PATH}")
print("Ключевые метрики:")
print_df(summary, index=False)
print("\nВсе блоки 1–10 выполнены.")
