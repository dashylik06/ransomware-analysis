import os, warnings, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import pearsonr, spearmanr, mannwhitneyu
warnings.filterwarnings("ignore")
os.makedirs("plots", exist_ok=True)
plt.style.use("seaborn-v0_8-darkgrid")
def save(name):
    plt.tight_layout()
    plt.savefig(f"plots/{name}", dpi=150)
    plt.close()
print("Загрузка данных и построение графиков...")
df = pd.read_excel("ransomware_victims.xlsx")
df["date"] = pd.to_datetime(df.get("Дата атаки"), errors="coerce")
df = df.dropna(subset=["date"]).copy()
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["year_month"] = df["date"].dt.to_period("M").astype(str)
for col in ["Страна", "Отрасль", "Группа"]:
    df[col] = df.get(col, "Unknown").fillna("Unknown").astype(str).str.strip()
df["victim_len"] = df.get("Жертва", "").fillna("").astype(str).str.len()
df["desc_len"] = df.get("Описание", "").fillna("").astype(str).str.len()
#1-3
plt.figure(figsize=(10, 6)); sns.barplot(x=df["Отрасль"].value_counts().head(10).values, y=df["Отрасль"].value_counts().head(10).index, palette="viridis"); plt.title("Топ-10 отраслей"); save("01_top_sectors.png")
vc = df["Страна"].value_counts(); plt.figure(figsize=(10, 8)); plt.pie(list(vc.head(8).values) + [vc.iloc[8:].sum()], labels=list(vc.head(8).index) + ["Другие"], autopct="%1.1f%%", startangle=140); plt.title("Распределение по странам"); save("02_country_pie.png")
plt.figure(figsize=(10, 6)); sns.barplot(x=df["Группа"].value_counts().head(10).values, y=df["Группа"].value_counts().head(10).index, palette="magma"); plt.title("Топ-10 групп по числу жертв"); save("03_top_groups.png")
#4-5
fig, ax = plt.subplots(figsize=(16, 6))
monthly_counts = df.groupby("year_month").size()
ax.plot(monthly_counts.index, monthly_counts.values, marker="o", linewidth=1.5)
step = max(1, len(monthly_counts) // 20)
ax.set_xticks(range(0, len(monthly_counts), step))
ax.set_xticklabels(monthly_counts.index[::step], rotation=45, ha="right")
ax.set_title("Динамика числа атак по месяцам"); ax.set_xlabel("Месяц"); ax.set_ylabel("Динамика числа атак по месяцам"); save("04_monthly_trend.png")
plt.figure(figsize=(10, 5)); sns.barplot(x=df.groupby("year").size().index.astype(str), y=df.groupby("year").size().values, palette="Blues_d"); plt.title("Количество атак по годам"); save("05_yearly_bar.png")
#6-7
sub = df[df["Отрасль"].isin(df["Отрасль"].value_counts().head(10).index) & df["Страна"].isin(df["Страна"].value_counts().head(10).index)]
plt.figure(figsize=(12, 8)); sns.heatmap(sub.groupby(["Отрасль", "Страна"]).size().unstack(fill_value=0), annot=True, fmt="d", cmap="YlOrRd"); plt.title("Сектор × Страна (топ-10)"); save("06_sector_country_heatmap.png")
sub = df[df["Группа"].isin(df["Группа"].value_counts().head(8).index) & df["Отрасль"].isin(df["Отрасль"].value_counts().head(8).index)]
plt.figure(figsize=(12, 7)); sns.heatmap(sub.groupby(["Группа", "Отрасль"]).size().unstack(fill_value=0), annot=True, fmt="d", cmap="coolwarm"); plt.title("Специализация групп по сектрорам (топ-8*8)"); save("07_group_sector_heatmap.png")
#8-9
mc = df.groupby(["year", "month"]).size().reset_index(name="cnt")
plt.figure(figsize=(10, 6)); sns.boxplot(data=mc, x="year", y="cnt"); plt.title("Разброс месячных атак по годам"); save("08_monthly_boxplot.png")
plt.figure(figsize=(10, 7)); sns.barplot(x=df["Страна"].value_counts().head(15).values, y=df["Страна"].value_counts().head(15).index, palette="rocket"); plt.title("Топ-15 стран по числу атак"); save("09_top15_countries.png")
#10-12
plt.figure(figsize=(8, 6)); sns.heatmap(df[["year", "month", "desc_len", "victim_len"]].corr(method="spearman"), annot=True, fmt=".2f", cmap="vlag", center=0); plt.title("Корреляционная матрица Спирмен"); save("10_corr_matrix.png")
plt.figure(figsize=(8, 6)); sns.scatterplot(data=df.sample(min(2000, len(df))), x="desc_len", y="victim_len", alpha=0.4); plt.title("Длина описания vs длина жертвы"); save("11_scatter_desc_victim.png")
top5s = df["Отрасль"].value_counts().head(5).index
plt.figure(figsize=(10, 6)); sns.barplot(x=df[df["Отрасль"].isin(top5s)].groupby("Отрасль")["desc_len"].mean().sort_values().values, y=df[df["Отрасль"].isin(top5s)].groupby("Отрасль")["desc_len"].mean().sort_values().index, palette="crest"); plt.title("Средняя длина описания по топ-5 секторам"); save("12_avg_desc_by_sector.png")
#13-15
plt.figure(figsize=(12, 6)); sns.heatmap(df.groupby(["year", "month"]).size().unstack(fill_value=0), annot=True, fmt="d", cmap="YlGnBu"); plt.title("Год × месяц: число атак"); save("13_year_month_heatmap.png")
plt.figure(figsize=(12, 6)); df[df["Группа"].isin(df["Группа"].value_counts().head(5).index)].groupby(["year", "Группа"]).size().unstack(fill_value=0).plot(marker="o"); plt.title("Активность топ-5 групп по годам"); save("14_top5_groups_yearly.png")
us = (df["Страна"] == "US").mean() * 100; plt.figure(figsize=(6, 5)); plt.bar(["США", "Остальные"], [us, 100-us], color=["#d62728", "#1f77b4"]); plt.title(f"Доля США среди всех атак: {us:.1f}%"); save("15_us_share.png")
#16-19
plt.figure(figsize=(8, 5)); sns.histplot(mc["cnt"], bins=20, kde=True); plt.title("Распределение месячного числа атак"); save("16_monthly_hist.png")
plt.figure(figsize=(12, 6)); df[df["Отрасль"].isin(top5s)].groupby(["year", "Отрасль"]).size().unstack(fill_value=0).plot(kind="bar", stacked=True); plt.title("Структура атак по топ-5 секторам по годам"); save("17_sector_year_stacked.png")
plt.figure(figsize=(10, 6)); sns.scatterplot(data=mc, x="month", y="cnt", hue="year", palette="deep", s=80); plt.title("Число атак по месяцам с разбивкой по годам"); save("18_scatter_month_count.png")
gm_avg = df.groupby(["Группа", "year_month"]).size().reset_index(name="cnt").groupby("Группа")["cnt"].mean().sort_values(ascending=False).head(10)
plt.figure(figsize=(10, 6)); sns.barplot(x=gm_avg.values, y=gm_avg.index, palette="flare"); plt.title("Топ-10 групп по среднему числу атак в месяц"); save("19_group_monthly_avg.png")
#20
sm = df.groupby(["Отрасль", "year_month"]).size().reset_index(name="cnt")
plt.figure(figsize=(12, 6)); sns.boxplot(data=sm[sm["Отрасль"].isin(top5s)], x="Отрасль", y="cnt"); plt.xticks(rotation=30); plt.title("Разброс месячного числа атак по топ-5 секторам"); save("20_sector_month_boxplot.png")
print("1 Общие корреляции (Пирсон / Спирмен)")
pairs = [("desc_len", "victim_len"), ("year", "desc_len"), ("month", "desc_len")]
for a, b in pairs:
    valid_data = df[[a, b]].dropna()
    if len(valid_data) > 10:
        r_p, _ = pearsonr(valid_data[a], valid_data[b])
        r_s, _ = spearmanr(valid_data[a], valid_data[b])
        print(f"{a} и {b}: Пирсон = {r_p:+.3f}, Спирмен = {r_s:+.3f}")
print("2 Корреляции по топ-3 странам (год vs атаки)")
top_3_countries = df["Страна"].value_counts().head(3).index
for country in top_3_countries:
    c_data = df[df["Страна"] == country].groupby("year").size().reset_index(name="count")
    if len(c_data) > 2:
        r_p, _ = pearsonr(c_data["year"], c_data["count"])
        r_s, _ = spearmanr(c_data["year"], c_data["count"])
        print(f"{country}: Пирсон = {r_p:+.3f}, Спирмен = {r_s:+.3f}")
print("3 Медианы длины описания по топ-5 отраслям")
medians = df[df["Отрасль"].isin(top5s)].groupby("Отрасль")["desc_len"].median().sort_values(ascending=False)
print(medians.to_string())
print("4 Рейтинг стран (процент от всех атак)")
country_share = df["Страна"].value_counts(normalize=True).head(5) * 100
for country, share in country_share.items():
    print(f"{country}: {share:.2f}%")
print("5 Матрица корреляций (Спирмен)")
corr_matrix = df[["year", "month", "desc_len", "victim_len"]].corr(method="spearman")
print(corr_matrix.round(3).to_string())
print("6 Критерий Манна-Уитни (сравнение 2023 и 2024)")
cnt_2023 = mc[mc["year"] == 2023]["cnt"]
cnt_2024 = mc[mc["year"] == 2024]["cnt"]
if len(cnt_2023) > 5 and len(cnt_2024) > 5:
    u, p = mannwhitneyu(cnt_2023, cnt_2024, alternative="two-sided")
    print(f"U = {u:.1f}, p-value = {p:.6f}")
    print(f"Медиана 2023: {cnt_2023.median():.1f} атак/мес.")
    print(f"Медиана 2024: {cnt_2024.median():.1f} атак/мес.")
    print(f"Различие {'статистически значимо' if p < 0.05 else 'НЕ значимо'}")
print("\nГрафики сохранены в папку 'plots'.\n")