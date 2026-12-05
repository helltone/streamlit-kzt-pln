import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Сравнение депозитов PLN vs KZT (Kaspi)", layout="wide")

st.title("📊 Сравнение прибыльности депозитов: Польша (PLN) vs Kaspi Bank (KZT)")
st.markdown("""
Сравнение доходности суммы в польском банке  
и эквивалента в тенге, купленного по курсу на **01.01.2026** и размещённого на депозите в **Kaspi Bank**.

> Данные актуальны на декабрь 2026. Курсы и ставки можно менять вручную.
""")

# Sidebar inputs
with st.sidebar:
    st.header("Параметры")
    amount_pln = st.number_input(
        "Сумма в PLN (введите вручную)",
        value=50000.0,
        min_value=1.0,
        step=1.0,
        format="%.0f",
        help="Можно ввести любую сумму с клавиатуры"
    )
    
    st.subheader("Курс на 01.01.2026")
    rate_0101 = st.number_input("1 PLN = ? KZT (01.01.2026)", value=141.38, format="%.2f")
    
    st.subheader("Текущий курс (для сравнения)")
    current_rate = st.number_input("Текущий курс 1 PLN = ? KZT", value=111.30, format="%.2f")
    
    st.subheader("Депозит в Польше")
    polish_rate = st.slider("Ставка Польша (% годовых)", 0.0, 10.0, 5.0, 0.1)
    polish_months = st.slider("Срок (месяцев)", 1, 36, 12)
    polish_tax = st.slider("Налог на проценты (Belka tax, %)", 0.0, 30.0, 19.0, 0.5)
    
    st.subheader("Депозит Kaspi Bank")
    kaspi_rate = st.slider("Ставка Kaspi (% годовых)", 0.0, 25.0, 14.1, 0.1)
    kaspi_months = st.slider("Срок Kaspi (месяцев)", 1, 36, 12)
    kaspi_tax = st.slider("Налог на проценты KZT (%)", 0.0, 20.0, 0.0, 0.5)
    
    st.subheader("Капитализация")
    compounding = st.selectbox("Частота капитализации", ["Ежемесячно", "Ежеквартально", "Ежегодно", "Без капитализации (простые %)"])

# Calculations
def calculate_interest(principal, annual_rate, months, tax_rate, compounding):
    rate = annual_rate / 100
    years = months / 12
    
    if compounding == "Без капитализации (простые %)":
        gross_interest = principal * rate * years
    else:
        if compounding == "Ежемесячно":
            n = 12
        elif compounding == "Ежеквартально":
            n = 4
        else:  # Ежегодно
            n = 1
        final = principal * (1 + rate / n) ** (n * years)
        gross_interest = final - principal
    
    tax = gross_interest * (tax_rate / 100)
    net_interest = gross_interest - tax
    final_amount = principal + net_interest
    return gross_interest, tax, net_interest, final_amount

# Polish calculation
pl_gross, pl_tax, pl_net, pl_final = calculate_interest(
    amount_pln, polish_rate, polish_months, polish_tax, compounding
)
pl_profit_pct = (pl_net / amount_pln) * 100 if amount_pln else 0

# Kaspi calculation
initial_kzt = amount_pln * rate_0101
kz_gross, kz_tax, kz_net, kz_final = calculate_interest(
    initial_kzt, kaspi_rate, kaspi_months, kaspi_tax, compounding
)
kz_profit_pct = (kz_net / initial_kzt) * 100 if initial_kzt else 0

# Convert final KZT back to PLN at current rate
kz_final_pln_equiv = kz_final / current_rate if current_rate else 0
kz_profit_pln_equiv = kz_final_pln_equiv - amount_pln
kz_profit_pct_pln = (kz_profit_pln_equiv / amount_pln) * 100 if amount_pln else 0

# Display results
col1, col2 = st.columns(2)

with col1:
    st.subheader("🇵🇱 Депозит в Польше")
    st.metric("Начальная сумма", f"{amount_pln:,.0f} PLN")
    st.metric("Проценты (валовые)", f"{pl_gross:,.0f} PLN")
    st.metric("Налог", f"{pl_tax:,.0f} PLN")
    st.metric("Проценты (чистые)", f"{pl_net:,.0f} PLN", delta=f"{pl_profit_pct:.2f}%")
    st.metric("Итоговая сумма", f"{pl_final:,.0f} PLN")

with col2:
    st.subheader("🇰🇿 Депозит в Kaspi Bank")
    st.metric("Начальная сумма", f"{initial_kzt:,.0f} KZT")
    st.metric("Проценты (валовые)", f"{kz_gross:,.0f} KZT")
    st.metric("Налог", f"{kz_tax:,.0f} KZT")
    st.metric("Проценты (чистые)", f"{kz_net:,.0f} KZT", delta=f"{kz_profit_pct:.2f}%")
    st.metric("Итоговая сумма", f"{kz_final:,.0f} KZT")

st.divider()

st.subheader("🔄 Сравнение в эквиваленте PLN (по текущему курсу)")
comp_col1, comp_col2, comp_col3 = st.columns(3)

with comp_col1:
    st.metric("Польша (итого)", f"{pl_final:,.0f} PLN")

with comp_col2:
    st.metric("Kaspi → PLN (по текущему курсу)", f"{kz_final_pln_equiv:,.0f} PLN", 
              delta=f"{kz_profit_pln_equiv:+,.0f} PLN")

with comp_col3:
    difference = kz_final_pln_equiv - pl_final
    better = "Kaspi выгоднее" if difference > 0 else "Польша выгоднее"
    st.metric("Разница", f"{difference:+,.0f} PLN", delta=better)

# Profitability table
st.subheader("📈 Сводная таблица прибыльности")
data = {
    "Показатель": [
        "Начальная сумма",
        "Валовые проценты",
        "Налог",
        "Чистые проценты",
        "Итоговая сумма",
        "Доходность %",
        "Эквивалент в PLN (текущий курс)"
    ],
    "Польша (PLN)": [
        f"{amount_pln:,.0f}",
        f"{pl_gross:,.0f}",
        f"{pl_tax:,.0f}",
        f"{pl_net:,.0f}",
        f"{pl_final:,.0f}",
        f"{pl_profit_pct:.2f}%",
        f"{pl_final:,.0f}"
    ],
    "Kaspi (KZT)": [
        f"{initial_kzt:,.0f}",
        f"{kz_gross:,.0f}",
        f"{kz_tax:,.0f}",
        f"{kz_net:,.0f}",
        f"{kz_final:,.0f}",
        f"{kz_profit_pct:.2f}%",
        f"{kz_final_pln_equiv:,.0f}"
    ]
}
df = pd.DataFrame(data)
st.dataframe(df, use_container_width=True, hide_index=True)

# Notes
st.info("""
**Важные замечания (декабрь 2026):**
- Курс на 01.01.2026: ≈ **141.38 KZT / PLN**
- Текущий курс: ≈ **111.3 KZT / PLN**
- Kaspi Депозит: около **14.1%** (ГЭСВ 15%), Накопительный до **16.7%**
- Польские депозиты: лучшие промо до **6.2%**, типичные 4–5%
- Налог в Польше: **19%** (podatek Belki)
- Налог в Казахстане на проценты по депозитам физлиц: **0%**
- Сравнение учитывает валютный риск при конвертации обратно в PLN
""")

st.caption("Приложение для оценки. Перед инвестированием проверяйте актуальные ставки в банках. Курсы и ставки меняются.")
