
import pandas as pd
from sklearn.preprocessing import MinMaxScaler


df = pd.read_csv(
    'filteredResults/rt-thread-resultados - resultados-filtrados.csv',
    sep=',',
    decimal=',',
    encoding='utf-8'
)

df = df[['run_id', 'outlierRatio', 'coherence_cv', 'silhouette_score']]

metrics = [
    'outlierRatio',
    'coherence_cv',
    'silhouette_score'
]

for column in metrics:
    df[column] = pd.to_numeric(df[column], errors='coerce')

df = df.dropna(subset=metrics)

print(df)

scaler = MinMaxScaler()

dfNormalized = pd.DataFrame(
    scaler.fit_transform(df[metrics]),
    columns=metrics,
    index=df.index
)

dfNormalized = dfNormalized.round(2)

# Menor quantidade de outliers = maior pontuação
dfNormalized['outlierRatio'] = (1 - dfNormalized['outlierRatio'])

dfNormalized['run_id'] = df['run_id']

dfNormalized['composite_score'] = (
    0.40 * dfNormalized['coherence_cv'] +
    0.30 * dfNormalized['silhouette_score'] +
    0.30 * dfNormalized['outlierRatio']
)

dfRanking = dfNormalized.sort_values(
    by='composite_score',
    ascending=False
)

print("\nRanking das configurações:\n")
print(dfRanking.to_string(index=False))

dfRanking.to_csv(
    'filteredResults/ranking_configuracoes.csv',
    index=False,
    decimal=',',
    encoding='utf-8-sig'
)

