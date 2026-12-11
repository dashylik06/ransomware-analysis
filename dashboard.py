import streamlit as st, pandas as pd, sqlite3
st.set_page_config(page_title="Ransomware Threat Intel", layout="wide", initial_sidebar_state="expanded")
st.markdown("<style>#MainMenu{visibility:hidden;}footer{visibility:hidden;}.stDeployButton{display:none;}</style>", unsafe_allow_html=True)
COUNTRY_MAP = {"US": "США", "GB": "Великобритания", "CA": "Канада", "DE": "Германия", "FR": "Франция", "IT": "Италия", "IN": "Индия", "AU": "Австралия", "BR": "Бразилия", "ES": "Испания", "NL": "Нидерланды", "JP": "Япония", "CN": "Китай", "RU": "Россия", "TR": "Турция", "ZA": "ЮАР", "CH": "Швейцария", "SE": "Швеция", "AT": "Австрия", "BE": "Бельгия", "PL": "Польша", "UA": "Украина", "MX": "Мексика", "AR": "Аргентина", "TW": "Тайвань", "KR": "Южная Корея", "SG": "Сингапур", "NZ": "Новая Зеландия", "IE": "Ирландия", "IL": "Израиль", "AE": "ОАЭ", "SA": "Саудовская Аравия", "Unknown": "Неизвестно", "NOT FOUND": "Не найдено", "N/A": "Нет данных", "": "Не указана"}
GROUP_INFO = {
    "qilin": "Qilin (Agenda) — действует с 2022 года. Работает по модели RaaS (аренда вируса). Связана с русскоязычными хакерами. Атакует больницы, производство и IT-сферу. В 2024 году парализовала работу клиник в Лондоне. Сейчас является безоговорочным лидером по числу жертв.",
    "akira": "Akira — активна с 2023 года. Состоит из бывших участников закрытой группы Conti. Специализируется на малом и среднем бизнесе в США и Европе. Использует уязвимости VPN для проникновения в сеть и тактику двойного вымогательства (шифрование + кража данных).",
    "lockbit3": "LockBit — легендарная группировка, действующая с 2019 года. Долгое время была самой опасной в мире. Имеет огромную партнерскую сеть. В 2024 году полиция провела операцию Cronos и изъяла серверы, но группа быстро восстановилась и продолжила атаки.",
    "clop": "Cl0p — работает с 2019 года. Отличается самой хитрой тактикой: вместо взлома каждой компании по отдельности, они ищут уязвимости нулевого дня (0-day) в популярном корпоративном ПО (например, MOVEit) и через нее воруют данные сразу у тысяч компаний.",
    "ransomhub": "RansomHub — появилась в 2024 году как конкурент LockBit. Переманивает к себе лучших хакеров из разгромленных группировок, предлагая им 90% от суммы выкупа. Агрессивно атакует критическую инфраструктуру и государственные сектора.",
    "play": "Play — активна с 2022 года. Работает как закрытый клуб, не вербует всех подряд через открытые форумы, чтобы сохранить секретность. Атакует государственные структуры, производство и IT-компании в Северной Америке и Европе.",
    "incransom": "INC Ransom — появилась в 2023 году. Прогремела на весь мир, когда заявила о краже 650 ГБ данных у компании Nvidia, включая исходные коды чипов. Специализируется на здравоохранении, образовании и технологическом секторе.",
    "thegentlemen": "TheGentlemen — новички, появившиеся в 2025 году. Быстро набирают обороты. Их главное оружие — база из более чем 14 700 взломанных устройств FortiGate. Активно атакуют производственный сектор и сферу профессиональных услуг.",
    "malas": "malas (MalasLocker) — уникальная группа, активная с 2023 года. Вместо выкупа в криптовалюте они требуют, чтобы жертва сделала крупное пожертвование в благотворительный фонд. Используют это для морального давления и «этического» шантажа.",
    "alphv": "ALPHV (BlackCat) — пионеры в использовании языка Rust для создания вирусов. Долгое время были самыми технологичными и опасными. В 2024 году устроили громкую атаку на Change Healthcare. Вероятно, прекратили существование после операции полиции."
}
def translate_desc(desc):
    if pd.isna(desc) or str(desc).strip() in ["", "N/A"]: return "Нет данных"
    d = str(desc).replace("Stolen data:", "Украдено:").replace("GB", "ГБ").replace("TB", "ТБ").replace("employees", "сотрудников").replace("Hospitals & Healthcare", "Больницы").replace("Manufacturing", "Производство").replace("Technology", "Технологии")
    return d[:150] + "..." if len(d) > 150 else d
@st.cache_data
def load_data():
    conn = sqlite3.connect("ransomware.db")
    df = pd.read_sql("SELECT * FROM victims", conn)
    conn.close()
    df["Дата атаки"] = pd.to_datetime(df["Дата атаки"], errors="coerce")
    df = df.dropna(subset=["Дата атаки"])
    df["Год"] = df["Дата атаки"].dt.year
    df["Дата атаки"] = df["Дата атаки"].dt.strftime('%Y-%m-%d')
    df["Страна"] = df["Страна"].astype(str).str.upper().str.strip().map(COUNTRY_MAP).fillna("Другая")
    df["Описание"] = df["Описание"].apply(translate_desc)
    df["Группа"] = df["Группа"].fillna("Неизвестно")
    return df
df = load_data()
with st.sidebar:
    st.header("Фильтры")
    min_y, max_y = int(df["Год"].min()), int(df["Год"].max())
    y_range = st.slider("Период (годы)", min_y, max_y, (min_y, max_y))
    c_list = df["Страна"].value_counts().index.tolist()
    if "Другая" in c_list: c_list.remove("Другая"); c_list.append("Другая")
    sel_c = st.selectbox("Страна", ["Все"] + c_list)
    s_list = df["Отрасль"].value_counts().index.tolist()
    sel_s = st.selectbox("Отрасль", ["Все"] + s_list)
    g_list = df["Группа"].value_counts().head(15).index.tolist()
    sel_g = st.selectbox("Группировка (Топ-15)", ["Все"] + g_list)
f_df = df[(df["Год"] >= y_range[0]) & (df["Год"] <= y_range[1])].copy()
if sel_c != "Все": f_df = f_df[f_df["Страна"] == sel_c]
if sel_s != "Все": f_df = f_df[f_df["Отрасль"] == sel_s]
if sel_g != "Все": f_df = f_df[f_df["Группа"] == sel_g]
st.title("Ransomware Threat Intelligence Database")
st.markdown("База данных инцидентов на основе Ransomware.live")
tab1, tab2 = st.tabs(["База данных", "Информация о группировках"])
with tab1:
    c1, c2, c3 = st.columns(3)
    c1.metric("Всего записей", f"{len(f_df):,}")
    c2.metric("Уникальных стран", f_df["Страна"].nunique())
    c3.metric("Уникальных группировок", f_df["Группа"].nunique())
    st.divider()
    cols = [c for c in ["Дата атаки", "Жертва", "Группа", "Страна", "Отрасль", "Описание"] if c in f_df.columns]
    st.dataframe(f_df[cols].sort_values("Дата атаки", ascending=False), use_container_width=True, hide_index=True)
with tab2:
    st.header("Кто стоит за атаками?")
    st.write("Выберите группировку из списка, чтобы узнать о её тактике и истории:")
    sel_d = st.selectbox("Группировка:", list(GROUP_INFO.keys()), label_visibility="collapsed")
    if sel_d: st.info(GROUP_INFO[sel_d])