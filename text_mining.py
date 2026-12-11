import sqlite3, pandas as pd, re, os
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from wordcloud import WordCloud
os.makedirs("plots", exist_ok=True)
conn = sqlite3.connect("ransomware.db")
df = pd.read_sql("SELECT Описание FROM victims", conn)
conn.close()
words = re.findall(r'\b[a-z]{3,}\b', " ".join(df["Описание"].dropna().astype(str)).lower())
stopwords = {"the", "and", "for", "with", "this", "that", "from", "are", "was", "has", "have", "will", "not", "all", "our", "you", "your", "their", "data", "company"}
filtered_words = [w for w in words if w not in stopwords]
word_counts = Counter(filtered_words).most_common(20)
words_list, counts_list = zip(*word_counts)
plt.figure(figsize=(12, 6))
plt.barh(words_list, counts_list, color="teal")
plt.gca().invert_yaxis()
plt.title("Топ-20 самых частых слов в описаниях атак")
plt.tight_layout()
plt.savefig("plots/21_text_mining_bar.png", dpi=150)
plt.close()
wordcloud = WordCloud(width=1000, height=600, background_color="black", colormap="viridis").generate(" ".join(filtered_words))
plt.figure(figsize=(12, 7))
plt.imshow(wordcloud, interpolation="bilinear")
plt.axis("off")
plt.tight_layout()
plt.savefig("plots/22_wordcloud.png", dpi=150)
plt.close()
print("\nТоп-5 слов:", ", ".join([f"{w} ({c})" for w, c in word_counts[:5]]))