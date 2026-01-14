import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("tracks.csv")

print("Данные загружены!")
print(df.head())

plt.figure(figsize=(10,6))
sns.histplot(df['popularity'], bins=20, kde=True, color='green')
plt.title('Распределение популярности треков Кедрика Ламара')
plt.xlabel('Популярность (0-100)')
plt.ylabel('Количетво треков')
#plt.show()
plt.savefig('popularity_hist.png')
plt.close()


plt.figure(figsize=( 10,6))
sns.scatterplot(x= 'duration_min', y= 'popularity', data=df, hue='explicit')
plt.title('Зависимость популярности от длительности')
plt.xlabel('Длительсноть(мин)')
plt.ylabel('Популярность')
#plt.show()
plt.savefig('scatter_plot.png')
plt.close()


album_popularity = df.groupby('album_name')['popularity'].mean()
album_popularity_df = album_popularity.reset_index()
album_popularity_sorted = album_popularity_df.sort_values(by='popularity',ascending=False)
print(album_popularity_sorted)
plt.figure(figsize=(10,6))
sns.barplot(x = 'popularity', y = 'album_name', data = album_popularity_sorted)
plt.title('Альбомы Кендрика по популярности в среднем')
plt.xlabel('Средняя популярность')
plt.ylabel('Альбом')
#plt.show()
plt.savefig('popularity_mean_bar.png')
plt.close()

print("Графики сохранены в файлы .png")