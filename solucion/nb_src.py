# %% [markdown]
# # Tarea 2 · Analítica de Datos
# ## Predicción de demanda y efecto de promociones en retail (NorthRetail Inc., EE.UU.)
#
# **Autor:** Cristóbal Herrera · **Entrega:** domingo 14 de diciembre, 23:59 (Canvas)
#
# Este notebook desarrolla la tarea completa, en el orden del enunciado:
#
# 1. **Parte 1:** limpieza y EDA (dataset maestro, distribución y atípicos, nulos de promociones, estacionalidad).
# 2. **Parte 2:** modelado con validación temporal, dos familias de modelos con búsqueda de hiperparámetros y tabla WMAE.
# 3. **Parte 3:** impacto de variables exógenas, estrategia de promociones y recomendación de inventario para el Super Bowl en tiendas tipo B.
# 4. **Parte 4 (bonus):** `submission.csv` para `test.csv`.
#
# Todas las cifras del texto salen de celdas ejecutadas en este mismo notebook.
#
# **Cómo ejecutarlo:** dejar los cuatro CSV originales en `data/raw/` y correr todo de arriba a abajo
# (Kernel → Restart & Run All). Librerías: ver `requirements.txt` (pandas, numpy, scikit-learn, lightgbm, prophet, matplotlib, seaborn).

# %%
import os, time, logging, warnings
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import lightgbm as lgb
from sklearn.model_selection import ParameterSampler
from IPython.display import display, Markdown

warnings.filterwarnings('ignore')
logging.getLogger('cmdstanpy').setLevel(logging.ERROR)
logging.getLogger('prophet').setLevel(logging.ERROR)
from prophet import Prophet
for _lg in ('prophet', 'cmdstanpy'):
    logging.getLogger(_lg).setLevel(logging.ERROR)
logging.getLogger('cmdstanpy').disabled = True

SEED = 42
np.random.seed(SEED)
RAW, PROC = 'data/raw/', 'data/processed/'
FIG, TAB = 'outputs/figuras/', 'outputs/tablas/'
for d in (PROC, FIG, TAB):
    os.makedirs(d, exist_ok=True)
pd.set_option('display.max_columns', 40)
pd.set_option('display.width', 160)
pd.set_option('display.float_format', lambda x: f'{x:,.2f}')
sns.set_theme(style='whitegrid')
T0 = time.time()

def guardar(fig, nombre):
    fig.savefig(FIG + nombre, dpi=110, bbox_inches='tight')

def wmae(y, p, feriado):
    """Error Absoluto Medio Ponderado del enunciado: w=5 si Es_Feriado, 1 si no."""
    w = np.where(np.asarray(feriado).astype(bool), 5, 1)
    return float(np.sum(w * np.abs(np.asarray(y) - np.asarray(p))) / np.sum(w))

print('Versiones -> pandas', pd.__version__, '| lightgbm', lgb.__version__, '| numpy', np.__version__)

# %% [markdown]
# ### Carga y auditoría de las cuatro tablas

# %%
train = pd.read_csv(RAW + 'train.csv', parse_dates=['Fecha'])
test = pd.read_csv(RAW + 'test.csv', parse_dates=['Fecha'])
exo = pd.read_csv(RAW + 'variables_exogenas.csv', parse_dates=['Fecha'])
tiendas = pd.read_csv(RAW + 'info_tiendas.csv')

auditoria = pd.DataFrame({
    'filas': [len(train), len(test), len(exo), len(tiendas)],
    'columnas': [train.shape[1], test.shape[1], exo.shape[1], tiendas.shape[1]],
    'fecha_min': [train.Fecha.min(), test.Fecha.min(), exo.Fecha.min(), None],
    'fecha_max': [train.Fecha.max(), test.Fecha.max(), exo.Fecha.max(), None],
    'semanas': [train.Fecha.nunique(), test.Fecha.nunique(), exo.Fecha.nunique(), None],
}, index=['train', 'test', 'variables_exogenas', 'info_tiendas'])
display(auditoria)

claves = ['ID_Tienda', 'ID_Depto', 'Fecha']
print('Duplicados de clave en train:', train.duplicated(claves).sum(), '| en test:', test.duplicated(claves).sum())
print('Duplicados (tienda, fecha) en exógenas:', exo.duplicated(['ID_Tienda', 'Fecha']).sum())
print('Tiendas:', tiendas.ID_Tienda.nunique(), '| tipos:', tiendas.Tipo.value_counts().to_dict())
print('Departamentos en train:', train.ID_Depto.nunique(), '| series tienda-depto en train:', train.groupby(['ID_Tienda', 'ID_Depto']).ngroups)
chk = train.merge(exo[['ID_Tienda', 'Fecha', 'Es_Feriado']], on=['ID_Tienda', 'Fecha'], suffixes=('', '_exo'))
print('Filas de train con exógenas encontradas:', len(chk), 'de', len(train),
      '| discrepancias de Es_Feriado entre tablas:', int((chk.Es_Feriado != chk.Es_Feriado_exo).sum()))
pares_train = set(zip(train.ID_Tienda, train.ID_Depto))
nuevas = test[[p not in pares_train for p in zip(test.ID_Tienda, test.ID_Depto)]]
print('Filas de test cuya serie tienda-depto no existe en train:', len(nuevas), '(', nuevas.groupby(['ID_Tienda', 'ID_Depto']).ngroups, 'series )')

# %% [markdown]
# ## Parte 1 · Limpieza y Análisis Exploratorio
# ### 1.1 Dataset maestro (`consolidated_dataset.csv`)
#
# Se apilan `train` y `test` (columna `Conjunto` para distinguirlos; en test `Ventas_Semanales` queda vacía),
# y se unen por la izquierda con las exógenas (clave `ID_Tienda` + `Fecha`) y con la metadata de tiendas (clave `ID_Tienda`).
# `Es_Feriado` viene en `train` y en las exógenas; se verificó arriba que coinciden, así que se conserva una sola columna.
# En el maestro se aplica la limpieza decidida en 1.3 (promociones nulas = 0, más un indicador de promoción activa).

# %%
EVENTOS = {  # semanas marcadas Es_Feriado (viernes que cierra la semana) y su evento real
    'Super Bowl':   ['2010-02-12', '2011-02-11', '2012-02-10', '2013-02-08'],
    'Labor Day':    ['2010-09-10', '2011-09-09', '2012-09-07', '2013-09-06'],
    'Thanksgiving': ['2010-11-26', '2011-11-25', '2012-11-23', '2013-11-29'],
    'Navidad':      ['2010-12-31', '2011-12-30', '2012-12-28', '2013-12-27'],
}
fecha_evento = {pd.Timestamp(d): k for k, v in EVENTOS.items() for d in v}
PROMOS = [f'Promo_{i}' for i in range(1, 6)]

def construir_maestro(train, test, exo, tiendas):
    base = pd.concat([train.assign(Conjunto='train'), test.assign(Conjunto='test')], ignore_index=True)
    e = exo.drop(columns='Es_Feriado').copy()
    for p in PROMOS:
        e[p + '_activa'] = e[p].notna().astype(int)
        e[p] = e[p].fillna(0.0)
    df = base.merge(e, on=['ID_Tienda', 'Fecha'], how='left').merge(tiendas, on='ID_Tienda', how='left')
    df['Es_Feriado'] = df['Es_Feriado'].astype(bool)
    df['Evento'] = df['Fecha'].map(fecha_evento).fillna('Normal')
    df['Semana'] = df['Fecha'].dt.isocalendar().week.astype(int)
    df['Mes'] = df['Fecha'].dt.month
    df['Anio'] = df['Fecha'].dt.year
    df['Dia_Mes'] = df['Fecha'].dt.day
    navidad = pd.to_datetime(df['Anio'].astype(str) + '-12-25')
    df['Dias_a_Navidad'] = (navidad - df['Fecha']).dt.days
    df['Semana_PreNavidad'] = ((df['Mes'] == 12) & (df['Dias_a_Navidad'].between(1, 7))).astype(int)
    df['Semana_PreThanksgiving'] = df['Fecha'].isin(pd.to_datetime(EVENTOS['Thanksgiving']) - pd.Timedelta(weeks=1)).astype(int)
    return df.sort_values(['ID_Tienda', 'ID_Depto', 'Fecha']).reset_index(drop=True)

maestro = construir_maestro(train, test, exo, tiendas)
assert len(maestro) == len(train) + len(test)
assert maestro[['Temperatura', 'Precio_Combustible', 'IPC', 'Desempleo', 'Tipo']].isna().sum().sum() == 0
maestro.to_csv(PROC + 'consolidated_dataset.csv', index=False)
print('consolidated_dataset.csv ->', maestro.shape, '| train:', (maestro.Conjunto == 'train').sum(), '| test:', (maestro.Conjunto == 'test').sum())
print('Nulos que quedan (solo el target de test):', maestro.isna().sum()[lambda s: s > 0].to_dict())
display(maestro.head())

# %% [markdown]
# ### 1.2 Distribución de las ventas y comportamientos atípicos

# %%
tr = maestro[maestro.Conjunto == 'train'].copy()
v = tr['Ventas_Semanales']
resumen = pd.Series({
    'media': v.mean(), 'mediana': v.median(), 'desv_est': v.std(), 'asimetria': v.skew(),
    'p99': v.quantile(0.99), 'maximo': v.max(), 'minimo': v.min(),
    'n_negativas': int((v < 0).sum()), 'pct_negativas': 100 * (v < 0).mean(), 'n_cero': int((v == 0).sum()),
})
display(resumen.to_frame('Ventas_Semanales'))

fig, ax = plt.subplots(1, 3, figsize=(17, 4))
ax[0].hist(v.clip(upper=v.quantile(0.995)), bins=100, color='steelblue')
ax[0].set_title('Ventas semanales (tienda-depto), recortado en p99.5')
ax[1].hist(np.log1p(v[v > 0]), bins=100, color='darkorange')
ax[1].set_title('log(1 + ventas), solo ventas > 0')
tipo_v = tr.groupby(['Tipo', 'ID_Tienda', 'Fecha']).Ventas_Semanales.sum().reset_index()
sns.boxplot(data=tipo_v, x='Tipo', y='Ventas_Semanales', ax=ax[2], order=['A', 'B', 'C'])
ax[2].set_title('Venta semanal total por tienda, según tipo')
plt.tight_layout(); guardar(fig, '01_distribucion_ventas.png'); plt.show()

# %%
# --- Tiendas: tamaño de venta y crecimiento interanual (mismas 39 semanas 2010 vs 2011) ---
st_sem = tr.groupby(['ID_Tienda', 'Fecha']).Ventas_Semanales.sum().reset_index()
v10 = st_sem[(st_sem.Fecha >= '2010-02-05') & (st_sem.Fecha <= '2010-10-29')].groupby('ID_Tienda').Ventas_Semanales.sum()
v11 = st_sem[(st_sem.Fecha >= '2011-02-04') & (st_sem.Fecha <= '2011-10-28')].groupby('ID_Tienda').Ventas_Semanales.sum()
tiendas_res = tiendas.set_index('ID_Tienda').assign(
    venta_media_semanal=st_sem.groupby('ID_Tienda').Ventas_Semanales.mean(),
    cv_semanal=st_sem.groupby('ID_Tienda').Ventas_Semanales.std() / st_sem.groupby('ID_Tienda').Ventas_Semanales.mean(),
    crec_2011_vs_2010_pct=100 * (v11 / v10 - 1))
tiendas_res['venta_por_m2'] = tiendas_res.venta_media_semanal / tiendas_res['Tamaño']
z = (tiendas_res.crec_2011_vs_2010_pct - tiendas_res.crec_2011_vs_2010_pct.mean()) / tiendas_res.crec_2011_vs_2010_pct.std()
tiendas_res['z_crecimiento'] = z
# tienda "fuera de su tipo": venta media por debajo/encima del rango intercuartílico de su tipo
q = tiendas_res.groupby('Tipo').venta_media_semanal.quantile([0.25, 0.75]).unstack()
lim = tiendas_res.Tipo.map(lambda t: (q.loc[t, 0.25] - 1.5 * (q.loc[t, 0.75] - q.loc[t, 0.25]), q.loc[t, 0.75] + 1.5 * (q.loc[t, 0.75] - q.loc[t, 0.25])))
tiendas_res['atipica_en_su_tipo'] = [not (a <= x <= b) for x, (a, b) in zip(tiendas_res.venta_media_semanal, lim)]
tiendas_res.to_csv(TAB + 'p1_2_tiendas.csv')
print('Tiendas con crecimiento interanual extremo (|z| > 2):')
display(tiendas_res[tiendas_res.z_crecimiento.abs() > 2].sort_values('crec_2011_vs_2010_pct'))
print('Tiendas atípicas dentro de su tipo (regla 1.5·IQR sobre la venta media semanal):')
display(tiendas_res[tiendas_res.atipica_en_su_tipo])
print('Top 5 y bottom 5 tiendas por venta media semanal:')
display(pd.concat([tiendas_res.nlargest(5, 'venta_media_semanal'), tiendas_res.nsmallest(5, 'venta_media_semanal')])[['Tipo', 'Tamaño', 'venta_media_semanal', 'venta_por_m2', 'crec_2011_vs_2010_pct']])

# %%
# --- Departamentos: volumen, volatilidad, picos y devoluciones ---
dep_sem = tr.groupby(['ID_Depto', 'Fecha']).Ventas_Semanales.sum().reset_index()
g = dep_sem.groupby('ID_Depto').Ventas_Semanales
deptos = pd.DataFrame({
    'venta_media_semanal_cadena': g.mean(),
    'cv': g.std() / g.mean().abs(),
    'pico_sobre_mediana': g.max() / g.median().where(g.median().abs() > 1),
    'semana_pico': dep_sem.loc[g.idxmax(), 'Fecha'].values,
    'n_tiendas': tr.groupby('ID_Depto').ID_Tienda.nunique(),
    'pct_obs_negativas': 100 * tr.groupby('ID_Depto').Ventas_Semanales.apply(lambda s: (s < 0).mean()),
})
deptos['evento_semana_pico'] = pd.to_datetime(deptos.semana_pico).map(fecha_evento).fillna('—')
deptos.to_csv(TAB + 'p1_2_departamentos.csv')
print('Departamentos más estacionales (pico / mediana más alto):')
display(deptos.sort_values('pico_sobre_mediana', ascending=False).head(10))
print('Departamentos con más devoluciones (observaciones negativas) o presencia en pocas tiendas:')
display(deptos[(deptos.pct_obs_negativas > 5) | (deptos.n_tiendas < 10)].sort_values('pct_obs_negativas', ascending=False))
print('Top 10 departamentos por volumen:')
display(deptos.nlargest(10, 'venta_media_semanal_cadena')[['venta_media_semanal_cadena', 'cv', 'semana_pico', 'evento_semana_pico']])

top_obs = tr.nlargest(int(len(tr) * 0.001), 'Ventas_Semanales')
print(f'Del 0,1% de observaciones más altas ({len(top_obs)} filas): '
      f'{100 * top_obs.Fecha.dt.month.isin([11, 12]).mean():.1f}% ocurren en noviembre-diciembre; '
      f'departamentos más repetidos: {top_obs.ID_Depto.value_counts().head(5).to_dict()}')

fig, ax = plt.subplots(1, 2, figsize=(16, 4.5))
for d in deptos.sort_values('pico_sobre_mediana', ascending=False).head(4).index:
    s = dep_sem[dep_sem.ID_Depto == d]
    ax[0].plot(s.Fecha, s.Ventas_Semanales / 1e6, label=f'Depto {d}')
ax[0].set_title('Los 4 departamentos más estacionales (venta de la cadena, MM)'); ax[0].legend()
tiendas_res.sort_values('crec_2011_vs_2010_pct').crec_2011_vs_2010_pct.plot.bar(ax=ax[1], color='gray')
ax[1].axhline(0, color='k'); ax[1].set_title('Crecimiento 2011 vs 2010 por tienda (%)'); ax[1].set_xlabel('ID_Tienda')
plt.tight_layout(); guardar(fig, '02_atipicos.png'); plt.show()

# %% [markdown]
# **Interpretación 1.2.** La distribución de `Ventas_Semanales` es **muy asimétrica a la derecha** (asimetría ≈3,4): la media (≈16.011) duplica
# la mediana (≈7.639) y el máximo (≈693 mil) está muy lejos del p99 (≈107 mil). En escala logarítmica se ve casi simétrica. Esto pasa porque se mezclan departamentos de
# volúmenes muy distintos, así que el error absoluto (WMAE) va a quedar dominado por las series grandes. Sí existen comportamientos atípicos, en tres niveles:
#
# * **Observaciones:** hay 1.017 ventas negativas (0,3%, devoluciones o ajustes) y 62 ceros. No se eliminan porque son reales y forman parte del target que se evalúa.
#   Del 0,1% de semanas más altas, ≈60% cae en noviembre-diciembre y se concentra en los departamentos 92, 72 y 7: son peaks de temporada, no errores.
# * **Departamentos:** el **99** tiene un peak ≈3.000 veces su mediana en Thanksgiving 2011 y el **77** también se dispara en Thanksgiving. El **72**
#   (4º en volumen, CV 0,56) tiene su máximo en el Black Friday. El **7**, el **59** y el **18** son de temporada navideña. El **47** tiene venta media *negativa*
#   (≈39% de sus semanas negativas), y el 78 y el 77 tienen muchas devoluciones. El **65** existe en 1 sola tienda y el 39 y el 43 en menos de 6: son series cortas e inestables.
# * **Tiendas:** el tamaño explica el nivel (A > B > C), pero la **tienda 10** (tipo B) vende como una tipo A (≈1,93 MM/semana, fuera del rango de su tipo).
#   Las **tiendas 33 y 36** están clasificadas como A pese a tener tamaño de tipo C (~39.700). La **tienda 35** cae ≈24% interanual (z ≈ −3,5) y la **36** ≈17%.
#   Estos quiebres de nivel justifican ajustar el pronóstico por el nivel reciente de cada serie (modelo B1, Parte 2).

# %% [markdown]
# ### 1.3 Gestión de nulos en `Promo_1` a `Promo_5`

# %%
nulos = exo[PROMOS + ['IPC', 'Desempleo']].isna().mean().mul(100).rename('% nulos (tabla completa)')
primera = {p: exo.loc[exo[p].notna(), 'Fecha'].min().date() for p in PROMOS}
nulos_t = pd.DataFrame({'% nulos (tabla completa)': nulos,
                        'primera fecha con dato': pd.Series(primera),
                        '% nulos desde 2011-11-11': exo[exo.Fecha >= '2011-11-11'][PROMOS].isna().mean().mul(100),
                        'n valores negativos': exo[PROMOS].lt(0).sum()})
display(nulos_t)
print('IPC/Desempleo nulos entre 2010-02 y 2012-10 (periodo train+test):',
      int(exo[exo.Fecha <= '2012-10-26'][['IPC', 'Desempleo']].isna().sum().sum()),
      '| sus nulos están solo en', sorted(exo.loc[exo.IPC.isna(), 'Fecha'].dt.strftime('%Y-%m').unique()))
cob = exo.assign(alguna=exo[PROMOS].notna().any(axis=1)).groupby('Fecha').alguna.mean()
fig, ax = plt.subplots(figsize=(14, 3))
ax.plot(cob.index, 100 * cob.values); ax.set_title('% de tiendas con al menos una promoción informada, por semana')
ax.axvline(pd.Timestamp('2011-11-11'), color='red', ls='--'); ax.axvline(test.Fecha.min(), color='green', ls=':')
ax.text(pd.Timestamp('2011-11-18'), 50, 'inicio registro\n2011-11-11', color='red'); ax.text(test.Fecha.min(), 15, ' inicio test', color='green')
guardar(fig, '03_cobertura_promos.png'); plt.show()

desde = tr[tr.Fecha >= '2011-11-11']
cmp = pd.DataFrame({p: [desde.loc[desde[p + '_activa'] == 1, 'Ventas_Semanales'].mean(), desde.loc[desde[p + '_activa'] == 0, 'Ventas_Semanales'].mean(),
                        100 * desde[p + '_activa'].mean()] for p in PROMOS},
                   index=['venta media con promo', 'venta media sin promo', '% filas con promo']).T
print('Desde 2011-11-11 (único periodo con registro), venta media por fila según si la promo está activa:')
display(cmp)

# %% [markdown]
# **Estrategia de imputación propuesta.** Un nulo en `Promo_k` no es un dato perdido al azar: el enunciado indica que
# significa que **esa semana no hubo esa campaña**. Imputar con la media o la mediana inventaría descuentos que no
# ocurrieron y distorsionaría el efecto estimado. Por eso:
#
# 1. **`Promo_k` nulo → 0** (monto de descuento cero = sin campaña), consistente con la semántica del negocio.
# 2. **Indicador `Promo_k_activa` (1/0)**, para que el modelo distinga "sin campaña" de "campaña de monto pequeño"
#    y para poder medir el efecto de tener o no campaña.
# 3. **Se conservan los pocos montos negativos** (ajustes/reversas de descuento), porque son registros del negocio y son muy pocos.
#
# **Advertencia que no se puede ignorar.** La tabla muestra que **no hay ningún dato de promociones antes del 2011-11-11** en
# ninguna tienda, y que desde esa fecha la cobertura es casi total. Eso indica que antes no se registraban, no
# que no hubiera campañas (es poco creíble que una cadena de 45 tiendas no haga ninguna promoción en 21 meses, incluidas dos Navidades). Consecuencias:
#
# * El "0" anterior a nov-2011 es en parte "desconocido". El modelo solo puede aprender el efecto de las promociones
#   con ~6 meses de historia (nov-2011 a abr-2012), que contienen una sola Navidad y un solo Super Bowl.
# * Para no confundir "época sin registro" con "sin promoción", el modelo de árboles recibe además el año y la semana; aun así, cualquier
#   conclusión sobre promociones queda acotada a ese periodo (se retoma en 3.2).
# * Desde nov-2011 la cobertura es de 72% a 100% según la promoción (Promo_5 está presente en el 100% de las filas). La tabla "con vs sin promo" está muy confundida:
#   las pocas filas sin promoción corresponden a otras tiendas y semanas, así que esa diferencia **no** es un efecto causal. El efecto se mide con el modelo en 3.2.
# * `IPC` y `Desempleo` solo tienen nulos entre may y jul de 2013, fuera de train y test, así que no requieren imputación para el modelado.

# %% [markdown]
# ### 1.4 Estacionalidad: semanas `Es_Feriado` vs. semanas normales

# %%
cad = tr.groupby('Fecha').agg(Ventas=('Ventas_Semanales', 'sum'), Es_Feriado=('Es_Feriado', 'max')).reset_index()
cad['Evento'] = cad.Fecha.map(fecha_evento).fillna('Normal')
fig, ax = plt.subplots(figsize=(16, 5))
ax.plot(cad.Fecha, cad.Ventas / 1e6, color='steelblue', lw=1.5)
colores = {'Super Bowl': 'purple', 'Labor Day': 'green', 'Thanksgiving': 'orange', 'Navidad': 'red'}
for _, r in cad[cad.Es_Feriado].iterrows():
    ax.scatter(r.Fecha, r.Ventas / 1e6, color=colores[r.Evento], s=70, zorder=3, label=r.Evento)
pre = cad[cad.Fecha.isin(pd.to_datetime(['2010-12-24', '2011-12-23']))]
ax.scatter(pre.Fecha, pre.Ventas / 1e6, marker='^', color='black', s=70, zorder=3, label='Semana previa a Navidad (no marcada)')
h, l = ax.get_legend_handles_labels(); u = dict(zip(l, h)); ax.legend(u.values(), u.keys(), loc='upper left')
ax.set_title('Venta semanal total de la cadena (MM) y semanas Es_Feriado'); ax.set_ylabel('MM')
guardar(fig, '04_estacionalidad.png'); plt.show()

normal_media = cad.loc[~cad.Es_Feriado, 'Ventas'].mean()
# Comparación justa: cada feriado contra las 2 semanas normales anteriores y las 2 posteriores
filas = []
for _, r in cad[cad.Es_Feriado].iterrows():
    vec = cad[(cad.Fecha >= r.Fecha - pd.Timedelta(weeks=2)) & (cad.Fecha <= r.Fecha + pd.Timedelta(weeks=2)) & (~cad.Es_Feriado) & (cad.Fecha != r.Fecha)]
    filas.append({'Fecha': r.Fecha.date(), 'Evento': r.Evento, 'Venta cadena (MM)': r.Ventas / 1e6,
                  'vs media semanas normales (%)': 100 * (r.Ventas / normal_media - 1),
                  'vs ±2 semanas vecinas (%)': 100 * (r.Ventas / vec.Ventas.mean() - 1)})
fer = pd.DataFrame(filas); fer.to_csv(TAB + 'p1_4_feriados.csv', index=False)
display(fer)
display(fer.groupby('Evento')[['vs media semanas normales (%)', 'vs ±2 semanas vecinas (%)']].mean())
semp = cad[cad.Fecha.isin(pd.to_datetime(['2010-12-24', '2011-12-23']))]
print('Semana previa a Navidad (2010-12-24 y 2011-12-23, NO marcadas como feriado): vs media normal =',
      [f'{100 * (x / normal_media - 1):.1f}%' for x in semp.Ventas])
fila_fer = tr.groupby('Es_Feriado').Ventas_Semanales.agg(['mean', 'median', 'count'])
print('A nivel fila tienda-depto:'); display(fila_fer)

fig, ax = plt.subplots(1, 2, figsize=(15, 4))
sns.boxplot(data=cad, x='Es_Feriado', y='Ventas', ax=ax[0]); ax[0].set_title('Venta semanal de la cadena: feriado vs normal')
sns.barplot(data=fer, x='Evento', y='vs ±2 semanas vecinas (%)', ax=ax[1], order=list(EVENTOS), errorbar=None, color='salmon')
ax[1].axhline(0, color='k'); ax[1].set_title('Efecto de cada feriado vs sus semanas vecinas (promedio de años)')
plt.tight_layout(); guardar(fig, '05_feriados_vs_normal.png'); plt.show()

# %% [markdown]
# **Interpretación 1.4.** Las fechas marcadas corresponden a cuatro eventos (el viernes que cierra la semana):
# **Super Bowl** (2010-02-12, 2011-02-11, 2012-02-10), **Labor Day** (2010-09-10, 2011-09-09; en test 2012-09-07),
# **Thanksgiving** (2010-11-26, 2011-11-25) y **Navidad** (2010-12-31, 2011-12-30).
#
# * **Thanksgiving** es el feriado que más mueve la venta: ≈+41% sobre una semana normal y ≈+34% sobre sus semanas vecinas. Contiene el Black Friday.
# * **Navidad está desfasada:** la semana marcada es la **posterior** a Navidad y vende **menos** (≈−8% vs una semana normal y ≈−23% vs sus vecinas).
#   El verdadero peak del año está en la semana **anterior** (2010-12-24: +73%; 2011-12-23: +64% sobre la media normal), que **no** viene marcada como feriado.
#   Un modelo que solo use `Es_Feriado` se equivoca justo ahí. Por eso se crean `Semana_PreNavidad` y `Dias_a_Navidad`.
# * **Super Bowl:** alza moderada y creciente (≈+6% vs semanas vecinas en promedio; +10% en 2012).
# * **Labor Day:** prácticamente neutro (≈−1% vs una semana normal y ≈+4% vs vecinas de fines de agosto).
# * A nivel fila, las semanas feriado venden en promedio ≈7,5% más (17.118 vs 15.918), pero el efecto es muy distinto según el evento.
#   Esto importa para la métrica: el WMAE pesa ×5 las cuatro semanas marcadas, incluida la de Navidad, que es atípica *a la baja*.
# * En test (may–oct 2012) el único feriado es **Labor Day (2012-09-07)**, el evento de menor efecto.

# %% [markdown]
# ## Parte 2 · Modelado
# ### 2.1 Estrategia de validación temporal
#
# `test.csv` cubre **26 semanas** (2012-05-04 a 2012-10-26) inmediatamente después del fin de train (2012-04-27).
# La validación replica esa situación: se fija un **origen**, se entrena solo con datos anteriores o iguales a él y se pronostican las
# **26 semanas siguientes**, sin usar ninguna venta posterior al origen (ni siquiera como rezago). Se usan dos cortes:
#
# | Corte | Entrena hasta | Valida | Por qué |
# |---|---|---|---|
# | **A** | 2011-04-29 | 2011-05-06 → 2011-10-28 | Misma época del año que test (incluye Labor Day). |
# | **B** | 2011-10-28 | 2011-11-04 → 2012-04-27 | Últimas 26 semanas: Thanksgiving, Navidad y Super Bowl (peso ×5). |
#
# Ambos cortes juntos cubren los cuatro feriados. Los hiperparámetros se eligen por el **WMAE promedio de los dos cortes** (*time series split* de origen fijo).
# No se usa `train_test_split` aleatorio porque filtraría información del futuro.

# %%
CORTES = {'A': (pd.Timestamp('2011-04-29'), pd.Timestamp('2011-10-28')),
          'B': (pd.Timestamp('2011-10-28'), pd.Timestamp('2012-04-27'))}
display(pd.DataFrame([{'Corte': k, 'origen': o.date(), 'fin_validación': f.date(),
                       'filas_entrenamiento': int((tr.Fecha <= o).sum()),
                       'filas_validación': int(((tr.Fecha > o) & (tr.Fecha <= f)).sum()),
                       'semanas_feriado_en_validación': sorted(tr[(tr.Fecha > o) & (tr.Fecha <= f) & tr.Es_Feriado].Evento.unique())}
                      for k, (o, f) in CORTES.items()]))

def particion(df, origen, fin):
    return df[df.Fecha <= origen].copy(), df[(df.Fecha > origen) & (df.Fecha <= fin)].copy()

RES = []  # filas de la tabla final de WMAE
PRED = {}  # predicciones de validación por (modelo, corte)

def registrar(modelo, corte, val, pred, detalle=''):
    PRED[(modelo, corte)] = np.asarray(pred, dtype=float)
    fer_mask = val.Es_Feriado.values
    RES.append({'Modelo': modelo, 'Corte': corte, 'WMAE': wmae(val.Ventas_Semanales, pred, fer_mask),
                'MAE semanas feriado': float(np.abs(val.Ventas_Semanales.values - pred)[fer_mask].mean()) if fer_mask.any() else np.nan,
                'MAE semanas normales': float(np.abs(val.Ventas_Semanales.values - pred)[~fer_mask].mean()), 'Detalle': detalle})

# %% [markdown]
# ### 2.2 Entrenamiento de modelos
#
# Se comparan dos referencias y tres modelos:
#
# * **Ref. 0, promedio histórico por tienda-depto:** lo que hace hoy NorthRetail.
# * **Ref. 1, naive estacional:** la venta de la misma semana del año anterior (t−52).
# * **Modelo B1, naive estacional suavizado (SVD) con ajuste de nivel:** modelo clásico de series de tiempo. Para cada departamento se
#   arma la matriz semanas × tiendas y se reconstruye con sus *k* primeras componentes (SVD), lo que elimina ruido idiosincrático. La
#   proyección es la semana t−52 suavizada, multiplicada por un factor de nivel: el crecimiento de las últimas 8 semanas contra las mismas 8
#   semanas del año anterior, amortiguado con un factor α. Hiperparámetros: *k* y α.
# * **Modelo B2, Facebook Prophet jerárquico (top-down):** un Prophet por tienda (tendencia + estacionalidad anual + los 4 feriados
#   y las semanas previas a Navidad y Thanksgiving como *holidays*). El pronóstico de la tienda se reparte entre departamentos según su
#   participación. Hiperparámetros: `changepoint_prior_scale`, `seasonality_mode` y la mezcla de participaciones.
# * **Modelo A, LightGBM (gradient boosting de árboles):** usa calendario, feriados, tienda/depto/tipo/tamaño, exógenas y promociones. El target se
#   normaliza por la escala de cada serie y se usa pérdida L1 con pesos 5×escala en feriados, para optimizar directamente el WMAE.
#   Búsqueda aleatoria de hiperparámetros.
# * **Ensamble A + B1:** promedio ponderado; el peso se elige en validación.

# %%
def prediccion_respaldo(trn, val):
    """Promedio de las últimas 8 semanas de la serie; si la serie no existe, 0."""
    o = trn.Fecha.max()
    rec = trn[trn.Fecha > o - pd.Timedelta(weeks=8)].groupby(['ID_Tienda', 'ID_Depto']).Ventas_Semanales.mean()
    return pd.Series(val.set_index(['ID_Tienda', 'ID_Depto']).index.map(rec), index=val.index).fillna(0.0)

def ref_promedio(trn, val):
    m = trn.groupby(['ID_Tienda', 'ID_Depto']).Ventas_Semanales.mean()
    return pd.Series(val.set_index(['ID_Tienda', 'ID_Depto']).index.map(m), index=val.index).fillna(0.0).values

def suavizar_svd(trn, k):
    if k is None:
        return trn[['ID_Tienda', 'ID_Depto', 'Fecha', 'Ventas_Semanales']].rename(columns={'Ventas_Semanales': 'ys'})
    out = []
    for d, g in trn.groupby('ID_Depto'):
        M = g.pivot_table(index='Fecha', columns='ID_Tienda', values='Ventas_Semanales').fillna(0.0)
        if M.shape[1] > k:
            U, s, Vt = np.linalg.svd(M.values, full_matrices=False)
            M = pd.DataFrame((U[:, :k] * s[:k]) @ Vt[:k], index=M.index, columns=M.columns)
        out.append(M.stack().rename('ys').reset_index().assign(ID_Depto=d))
    return pd.concat(out, ignore_index=True)

def modelo_b1(trn, val, k=8, alpha=0.5, ventana=8):
    o = trn.Fecha.max()
    s = suavizar_svd(trn, k)
    lag = s.assign(Fecha=s.Fecha + pd.Timedelta(weeks=52))
    base = val[['ID_Tienda', 'ID_Depto', 'Fecha']].merge(lag, on=['ID_Tienda', 'ID_Depto', 'Fecha'], how='left').ys.values
    a = s[s.Fecha > o - pd.Timedelta(weeks=ventana)].groupby(['ID_Tienda', 'ID_Depto']).ys.sum()
    b = s[(s.Fecha > o - pd.Timedelta(weeks=52 + ventana)) & (s.Fecha <= o - pd.Timedelta(weeks=52))].groupby(['ID_Tienda', 'ID_Depto']).ys.sum()
    crec = (a / b).replace([np.inf, -np.inf], np.nan).clip(0.7, 1.4)
    g = val.set_index(['ID_Tienda', 'ID_Depto']).index.map(crec).fillna(1.0).values
    base = pd.Series(base, index=val.index).fillna(prediccion_respaldo(trn, val)).values
    return base * (1 + alpha * (g - 1))

for c, (o, f) in CORTES.items():
    trn, val = particion(tr, o, f)
    registrar('Ref. 0 · Promedio histórico', c, val, ref_promedio(trn, val))
    registrar('Ref. 1 · Naive estacional (t-52)', c, val, modelo_b1(trn, val, k=None, alpha=0.0))
pd.DataFrame(RES).pivot(index='Modelo', columns='Corte', values='WMAE')

# %% [markdown]
# #### Modelo B1: búsqueda de hiperparámetros (k de la SVD, α del ajuste de nivel)

# %%
grid_b1 = []
for k in [None, 4, 8, 12, 20]:
    for alpha in [0.0, 0.25, 0.5, 0.75, 1.0]:
        fila = {'k': 'sin SVD' if k is None else k, 'alpha': alpha}
        for c, (o, f) in CORTES.items():
            trn, val = particion(tr, o, f)
            fila['WMAE_' + c] = wmae(val.Ventas_Semanales, modelo_b1(trn, val, k, alpha), val.Es_Feriado)
        fila['WMAE_promedio'] = (fila['WMAE_A'] + fila['WMAE_B']) / 2
        grid_b1.append(fila)
grid_b1 = pd.DataFrame(grid_b1).sort_values('WMAE_promedio'); grid_b1.to_csv(TAB + 'p2_grid_b1.csv', index=False)
display(grid_b1.head(8))
mejor_b1 = grid_b1.iloc[0]
B1_K = None if mejor_b1.k == 'sin SVD' else int(mejor_b1.k); B1_ALPHA = float(mejor_b1.alpha)
print(f'Mejor B1: k={B1_K}, alpha={B1_ALPHA}')
for c, (o, f) in CORTES.items():
    trn, val = particion(tr, o, f)
    registrar('B1 · Naive estacional SVD + nivel', c, val, modelo_b1(trn, val, B1_K, B1_ALPHA), f'k={B1_K}, α={B1_ALPHA}')

# %% [markdown]
# #### Modelo B2: Prophet jerárquico (por tienda, desagregado a departamento)

# %%
def viernes_previo(fecha):
    d = pd.Timestamp(fecha); return d - pd.Timedelta(days=(d.weekday() - 4) % 7)
HOLIDAYS = pd.DataFrame([(k, pd.Timestamp(d)) for k, v in EVENTOS.items() for d in v], columns=['holiday', 'ds'])
HOLIDAYS = pd.concat([HOLIDAYS,
    pd.DataFrame({'holiday': 'Semana previa Navidad', 'ds': [viernes_previo(f'{y}-12-24') for y in range(2010, 2014)]}),
    pd.DataFrame({'holiday': 'Semana previa Thanksgiving', 'ds': pd.to_datetime(EVENTOS['Thanksgiving']) - pd.Timedelta(weeks=1)})], ignore_index=True)

def prophet_tiendas(trn, fechas, cps, modo):
    salida = []
    for t, g in trn.groupby('ID_Tienda'):
        serie = g.groupby('Fecha').Ventas_Semanales.sum().reset_index().rename(columns={'Fecha': 'ds', 'Ventas_Semanales': 'y'})
        m = Prophet(yearly_seasonality=10, weekly_seasonality=False, daily_seasonality=False, holidays=HOLIDAYS,
                    changepoint_prior_scale=cps, seasonality_mode=modo)
        m.fit(serie)
        salida.append(m.predict(pd.DataFrame({'ds': fechas}))[['ds', 'yhat']].assign(ID_Tienda=t))
    return pd.concat(salida).rename(columns={'ds': 'Fecha', 'yhat': 'pron_tienda'})

def participaciones(trn, val, mezcla):
    o = trn.Fecha.max()
    sh = trn.assign(sh=trn.Ventas_Semanales / trn.groupby(['ID_Tienda', 'Fecha']).Ventas_Semanales.transform('sum'))
    sh52 = sh[['ID_Tienda', 'ID_Depto', 'Fecha', 'sh']].assign(Fecha=sh.Fecha + pd.Timedelta(weeks=52))
    rec = sh[sh.Fecha > o - pd.Timedelta(weeks=8)].groupby(['ID_Tienda', 'ID_Depto']).sh.mean().rename('sh_rec').reset_index()
    v = val[['ID_Tienda', 'ID_Depto', 'Fecha']].merge(sh52, on=['ID_Tienda', 'ID_Depto', 'Fecha'], how='left').merge(rec, on=['ID_Tienda', 'ID_Depto'], how='left')
    return (mezcla * v.sh.fillna(v.sh_rec) + (1 - mezcla) * v.sh_rec.fillna(v.sh)).fillna(0.0).values

def modelo_b2(trn, val, cps, modo, mezcla, cache=None):
    fc = cache if cache is not None else prophet_tiendas(trn, sorted(val.Fecha.unique()), cps, modo)
    pt = val[['ID_Tienda', 'Fecha']].merge(fc, on=['ID_Tienda', 'Fecha'], how='left').pron_tienda.values
    return pt * participaciones(trn, val, mezcla), fc

t = time.time(); grid_b2 = []
for cps in [0.01, 0.05]:
    for modo in ['additive', 'multiplicative']:
        caches = {}
        for mezcla in [0.5, 0.75, 1.0]:
            fila = {'changepoint_prior_scale': cps, 'seasonality_mode': modo, 'mezcla_t52': mezcla}
            for c, (o, f) in CORTES.items():
                trn, val = particion(tr, o, f)
                p, caches[c] = modelo_b2(trn, val, cps, modo, mezcla, caches.get(c))
                fila['WMAE_' + c] = wmae(val.Ventas_Semanales, p, val.Es_Feriado)
            fila['WMAE_promedio'] = (fila['WMAE_A'] + fila['WMAE_B']) / 2
            grid_b2.append(fila)
grid_b2 = pd.DataFrame(grid_b2).sort_values('WMAE_promedio'); grid_b2.to_csv(TAB + 'p2_grid_b2.csv', index=False)
display(grid_b2)
print(f'Búsqueda Prophet: {time.time() - t:.0f} s')
mb2 = grid_b2.iloc[0]
B2_CFG = dict(cps=float(mb2.changepoint_prior_scale), modo=mb2.seasonality_mode, mezcla=float(mb2.mezcla_t52))
for c, (o, f) in CORTES.items():
    trn, val = particion(tr, o, f)
    registrar('B2 · Prophet jerárquico', c, val, modelo_b2(trn, val, **B2_CFG)[0], str(B2_CFG))

# %% [markdown]
# #### Modelo A: LightGBM con búsqueda aleatoria de hiperparámetros

# %%
FEAT_CAL = ['Semana', 'Mes', 'Dia_Mes', 'Dias_a_Navidad', 'Semana_PreNavidad', 'Semana_PreThanksgiving', 'Es_Feriado_int']
FEAT_EV = ['ev_Super_Bowl', 'ev_Labor_Day', 'ev_Thanksgiving', 'ev_Navidad']
FEAT_TIENDA = ['ID_Tienda', 'ID_Depto', 'Tipo_cod', 'Tamaño', 'escala_serie']
FEAT_EXO = ['Temperatura', 'Precio_Combustible', 'IPC', 'Desempleo']
FEAT_PROMO = PROMOS + [p + '_activa' for p in PROMOS]
FEATURES = FEAT_TIENDA + FEAT_CAL + FEAT_EV + FEAT_EXO + FEAT_PROMO

def preparar(df):
    df = df.copy()
    df['Tipo_cod'] = df.Tipo.map({'A': 0, 'B': 1, 'C': 2})
    df['Es_Feriado_int'] = df.Es_Feriado.astype(int)
    for k in EVENTOS:
        df['ev_' + k.replace(' ', '_')] = (df.Evento == k).astype(int)
    return df

def escala(trn, otros):
    """Escala de cada serie = promedio de |ventas| en el entrenamiento (sin mirar el futuro)."""
    sc = trn.groupby(['ID_Tienda', 'ID_Depto']).Ventas_Semanales.apply(lambda s: s.abs().mean()).clip(lower=10)
    med = float(sc.median())
    return [pd.Series(d.set_index(['ID_Tienda', 'ID_Depto']).index.map(sc), index=d.index).fillna(med).values for d in [trn] + otros]

def entrenar_lgb(trn, params, features=FEATURES, seed=SEED):
    w = np.where(trn.Es_Feriado.values, 5, 1) * trn.escala_serie.values
    m = lgb.LGBMRegressor(objective='l1', subsample_freq=1, random_state=seed, n_jobs=4, verbose=-1, **params)
    m.fit(trn[features], trn.Ventas_Semanales / trn.escala_serie, sample_weight=w, categorical_feature=['ID_Depto'])
    return m

def predecir_lgb(m, d, features=FEATURES):
    return m.predict(d[features]) * d.escala_serie.values

trp = preparar(tr)
DATOS_CORTE = {}
for c, (o, f) in CORTES.items():
    trn, val = particion(trp, o, f)
    trn['escala_serie'], val['escala_serie'] = escala(trn, [val])
    DATOS_CORTE[c] = (trn, val)

espacio = {'num_leaves': [63, 127, 255], 'learning_rate': [0.03, 0.05, 0.08], 'n_estimators': [600, 1000, 1500],
           'min_child_samples': [20, 50, 100], 'colsample_bytree': [0.6, 0.8, 1.0], 'subsample': [0.7, 0.9], 'reg_lambda': [0.0, 1.0, 5.0]}
candidatos = list(ParameterSampler(espacio, n_iter=6, random_state=SEED))
t = time.time(); grid_a = []
for i, prm in enumerate(candidatos):
    fila = dict(prm)
    for c in CORTES:
        trn, val = DATOS_CORTE[c]
        fila['WMAE_' + c] = wmae(val.Ventas_Semanales, predecir_lgb(entrenar_lgb(trn, prm), val), val.Es_Feriado)
    fila['WMAE_promedio'] = (fila['WMAE_A'] + fila['WMAE_B']) / 2
    grid_a.append(fila); print(f'candidato {i + 1}/{len(candidatos)}: WMAE promedio {fila["WMAE_promedio"]:,.1f}  ({time.time() - t:.0f} s)')
grid_a = pd.DataFrame(grid_a).sort_values('WMAE_promedio'); grid_a.to_csv(TAB + 'p2_grid_lgb.csv', index=False)
display(grid_a)
LGB_PARAMS = {k: (int(v) if k in ('num_leaves', 'n_estimators', 'min_child_samples') else float(v)) for k, v in grid_a.iloc[0][list(espacio)].items()}
print('Mejores hiperparámetros LightGBM:', LGB_PARAMS)

MODELOS_LGB = {}
for c in CORTES:
    trn, val = DATOS_CORTE[c]
    MODELOS_LGB[c] = entrenar_lgb(trn, LGB_PARAMS)
    registrar('A · LightGBM', c, val, predecir_lgb(MODELOS_LGB[c], val), str(LGB_PARAMS))

# %% [markdown]
# #### Ensamble A + B1 (peso elegido en validación)

# %%
pesos = []
for wa in np.round(np.arange(0, 1.01, 0.1), 1):
    fila = {'peso_LightGBM': wa}
    for c, (o, f) in CORTES.items():
        val = DATOS_CORTE[c][1]
        p = wa * PRED[('A · LightGBM', c)] + (1 - wa) * PRED[('B1 · Naive estacional SVD + nivel', c)]
        fila['WMAE_' + c] = wmae(val.Ventas_Semanales, p, val.Es_Feriado)
    fila['WMAE_promedio'] = (fila['WMAE_A'] + fila['WMAE_B']) / 2
    pesos.append(fila)
pesos = pd.DataFrame(pesos); display(pesos.round(1))
W_LGB = float(pesos.sort_values('WMAE_promedio').iloc[0].peso_LightGBM)
print('Peso elegido para LightGBM:', W_LGB)
for c in CORTES:
    val = DATOS_CORTE[c][1]
    registrar('Ensamble A+B1', c, val, W_LGB * PRED[('A · LightGBM', c)] + (1 - W_LGB) * PRED[('B1 · Naive estacional SVD + nivel', c)], f'peso LightGBM={W_LGB}')

# %% [markdown]
# ### 2.3 Métrica de negocio: tabla comparativa de WMAE

# %%
res = pd.DataFrame(RES)
tabla = res.pivot_table(index='Modelo', columns='Corte', values='WMAE')
tabla['WMAE promedio'] = tabla.mean(axis=1)
tabla['Mejora vs promedio histórico (%)'] = 100 * (1 - tabla['WMAE promedio'] / tabla.loc['Ref. 0 · Promedio histórico', 'WMAE promedio'])
tabla['MAE feriados (corte B)'] = res[res.Corte == 'B'].set_index('Modelo')['MAE semanas feriado']
tabla['MAE normales (prom.)'] = res.groupby('Modelo')['MAE semanas normales'].mean()
tabla = tabla.sort_values('WMAE promedio'); tabla.to_csv(TAB + 'p2_tabla_wmae.csv')
display(tabla.round(1))
MEJOR = tabla.index[0]
print('Mejor modelo por WMAE promedio:', MEJOR)

fig, ax = plt.subplots(figsize=(11, 4))
tabla[['A', 'B']].plot.barh(ax=ax); ax.set_xlabel('WMAE (menor es mejor)'); ax.set_title('WMAE por modelo y corte de validación')
guardar(fig, '06_tabla_wmae.png'); plt.show()

# Pronóstico vs real en la cadena, corte B (Navidad y Super Bowl)
valB = DATOS_CORTE['B'][1].assign(pred=PRED[(MEJOR, 'B')], ref=PRED[('Ref. 0 · Promedio histórico', 'B')])
agg = valB.groupby('Fecha')[['Ventas_Semanales', 'pred', 'ref']].sum() / 1e6
fig, ax = plt.subplots(figsize=(14, 4))
agg.plot(ax=ax, style=['-k', '-r', ':b']); ax.legend(['Real', MEJOR, 'Promedio histórico']); ax.set_title('Corte B: venta de la cadena real vs pronóstico (MM)')
guardar(fig, '07_real_vs_pred_corteB.png'); plt.show()

# %% [markdown]
# **Lectura de la tabla.** El **promedio histórico** (lo que hace hoy la empresa) es claramente el peor (WMAE ≈3.216): ignora la estacionalidad,
# así que se queda corto en los peaks y se pasa post-temporada, justo los dos problemas del enunciado. El **naive estacional** baja el error a ≈1.930.
# **B1** (SVD k=8, α=0,5) lo baja a ≈1.696: limpia ruido y corrige el crecimiento o caída de cada serie. **Prophet jerárquico** (≈1.884) modela bien la tienda,
# pero con solo 1,2–1,7 años de historia por corte su estacionalidad anual queda mal identificada, y el reparto por departamento agrega error.
# **LightGBM solo** (≈1.883) aprende el perfil semanal por tienda-depto y los feriados, pero no tiene la referencia directa del año anterior. Sus errores se complementan con los de
# B1, por eso el **ensamble 0,3·LightGBM + 0,7·B1 es el mejor modelo en ambos cortes** (WMAE promedio ≈1.631; A ≈1.465, B ≈1.796), **≈49% menos error
# que el promedio histórico**. El corte B tiene más error porque contiene Thanksgiving, Navidad y Super Bowl con peso ×5.
#
# *Nota:* el peso del ensamble y los hiperparámetros se eligieron con estos mismos cortes, así que el WMAE de validación es levemente optimista.
# El test (may–oct) se parece más al corte A.

# %% [markdown]
# ## Parte 3 · Innovación y toma de decisiones
# Las preguntas de variables se responden con el componente **LightGBM** del mejor modelo, que es el único que usa exógenas y
# promociones (B1 es puramente temporal). Se usan tres evidencias complementarias:
# (i) importancia por *gain*, (ii) importancia por permutación medida en **WMAE de validación**, y (iii) **ablación**: reentrenar sin las variables y comparar.
#
# *Ojo:* en los cortes A y B el entrenamiento termina antes del 2011-11-11, así que esos modelos **nunca ven una promoción registrada**
# (su importancia es 0 por construcción). Por eso las promociones se analizan en 3.2 con un corte adicional (C) que sí las incluye.

# %%
# (i) Importancia por gain (promedio de los dos cortes)
imp = pd.DataFrame({c: pd.Series(MODELOS_LGB[c].booster_.feature_importance('gain'), index=FEATURES) for c in CORTES})
imp['gain_%'] = 100 * imp.mean(axis=1) / imp.mean(axis=1).sum()
imp = imp.sort_values('gain_%', ascending=False)

# (ii) Importancia por permutación: cuánto sube el WMAE si se desordena la variable (o grupo) en validación
def perm_wmae(m, val, cols, reps=3, seed=SEED):
    rng = np.random.default_rng(seed); base = wmae(val.Ventas_Semanales, predecir_lgb(m, val), val.Es_Feriado); subidas = []
    for _ in range(reps):
        x = val.copy(); idx = rng.permutation(len(x))
        for col in cols:
            x[col] = x[col].values[idx]
        subidas.append(wmae(x.Ventas_Semanales, predecir_lgb(m, x), x.Es_Feriado) - base)
    return float(np.mean(subidas))

GRUPOS = {'Desempleo': ['Desempleo'], 'Precio_Combustible': ['Precio_Combustible'], 'Temperatura': ['Temperatura'], 'IPC': ['IPC'],
          'Calendario/feriados': FEAT_CAL + FEAT_EV, 'Identidad tienda-depto': FEAT_TIENDA}
perm = pd.DataFrame({c: {gname: perm_wmae(MODELOS_LGB[c], DATOS_CORTE[c][1], cols) for gname, cols in GRUPOS.items()} for c in CORTES})
perm['promedio'] = perm.mean(axis=1); perm = perm.sort_values('promedio', ascending=False)
perm.to_csv(TAB + 'p3_permutacion.csv'); imp.to_csv(TAB + 'p3_importancia_gain.csv')

fig, ax = plt.subplots(1, 2, figsize=(16, 6))
imp['gain_%'].head(20)[::-1].plot.barh(ax=ax[0], color=['tomato' if f in FEAT_EXO else 'gold' if f in FEAT_PROMO else 'steelblue' for f in imp.head(20).index[::-1]])
ax[0].set_title('LightGBM: importancia por gain (%)  [rojo=exógenas, amarillo=promos]')
perm['promedio'][::-1].plot.barh(ax=ax[1], color='gray'); ax[1].set_title('Aumento del WMAE al permutar (validación, promedio cortes)')
plt.tight_layout(); guardar(fig, '08_importancia_variables.png'); plt.show()
display(imp.head(20)[['gain_%']].round(2)); display(perm.round(1))

# %% [markdown]
# ### 3.1 Impacto de variables exógenas: ¿Desempleo y Precio_Combustible mueven las ventas?
# Ablación: se reentrena el mismo LightGBM (mismos hiperparámetros) quitando variables. Para separar el efecto real del
# ruido de entrenamiento, también se reentrena el modelo completo con **otra semilla**: cualquier diferencia menor a esa variación no es significativa.

# %%
ABLACIONES = {
    'Completo (semilla 42)': (FEATURES, SEED),
    'Completo (semilla 7) → ruido': (FEATURES, 7),
    'Sin Desempleo ni Precio_Combustible': ([f for f in FEATURES if f not in ('Desempleo', 'Precio_Combustible')], SEED),
    'Sin ninguna exógena (ni Temp. ni IPC)': ([f for f in FEATURES if f not in FEAT_EXO], SEED),
}
abl = []; t = time.time()
for nombre, (feats, seed) in ABLACIONES.items():
    fila = {'Variante': nombre, 'n_vars': len(feats)}
    for c in CORTES:
        trn, val = DATOS_CORTE[c]
        if nombre.startswith('Completo (semilla 42)'):
            p = predecir_lgb(MODELOS_LGB[c], val)
        else:
            p = predecir_lgb(entrenar_lgb(trn, LGB_PARAMS, feats, seed), val, feats)
        fila['WMAE_' + c] = wmae(val.Ventas_Semanales, p, val.Es_Feriado)
        fila['WMAE_' + c + '_ensamble'] = wmae(val.Ventas_Semanales, W_LGB * p + (1 - W_LGB) * PRED[('B1 · Naive estacional SVD + nivel', c)], val.Es_Feriado)
    abl.append(fila)
abl = pd.DataFrame(abl).set_index('Variante')
abl['WMAE_prom'] = abl[['WMAE_A', 'WMAE_B']].mean(axis=1)
abl['Δ vs completo'] = abl['WMAE_prom'] - abl.loc['Completo (semilla 42)', 'WMAE_prom']
abl['WMAE_prom_ensamble'] = abl[['WMAE_A_ensamble', 'WMAE_B_ensamble']].mean(axis=1)
abl['Δ ensamble vs completo'] = abl['WMAE_prom_ensamble'] - abl.loc['Completo (semilla 42)', 'WMAE_prom_ensamble']
abl.to_csv(TAB + 'p3_ablacion.csv'); print(f'Ablaciones: {time.time() - t:.0f} s')
display(abl.round(1))
ruido = abs(abl.loc['Completo (semilla 7) → ruido', 'Δ vs completo'])
d_ex = abl.loc['Sin Desempleo ni Precio_Combustible', 'Δ vs completo']
display(Markdown(f'**Resultado medido:** quitar Desempleo y Precio_Combustible cambia el WMAE promedio del LightGBM en **{d_ex:+,.1f}**; '
                 f'cambiar solo la semilla lo mueve en **{ruido:,.1f}**. Quitar todas las exógenas: **{abl.loc["Sin ninguna exógena (ni Temp. ni IPC)", "Δ vs completo"]:+,.1f}**. '
                 f'En el ensamble final el efecto de quitar Desempleo y Combustible es **{abl.loc["Sin Desempleo ni Precio_Combustible", "Δ ensamble vs completo"]:+,.1f}** de WMAE.'))

# %%
# Evidencia descriptiva complementaria: correlación semanal (por tienda) entre la variación interanual de ventas y la de cada exógena
tienda_sem = tr.groupby(['ID_Tienda', 'Fecha']).agg(V=('Ventas_Semanales', 'sum'), D=('Desempleo', 'first'), C=('Precio_Combustible', 'first'), T=('Temperatura', 'first')).reset_index()
tienda_sem = tienda_sem.sort_values(['ID_Tienda', 'Fecha'])
for col in ['V', 'D', 'C', 'T']:
    tienda_sem['yoy_' + col] = tienda_sem.groupby('ID_Tienda')[col].diff(52)
cor = tienda_sem.dropna().groupby('ID_Tienda')[['yoy_V', 'yoy_D', 'yoy_C', 'yoy_T']].corr().xs('yoy_V', level=1)[['yoy_D', 'yoy_C', 'yoy_T']]
display(cor.describe().loc[['mean', '50%', 'std', 'min', 'max']].rename(columns={'yoy_D': 'corr con Δ Desempleo', 'yoy_C': 'corr con Δ Combustible', 'yoy_T': 'corr con Δ Temperatura'}).round(3))

# %% [markdown]
# **Respuesta 3.1.** **No: el modelo se guía por la estacionalidad y por la identidad tienda-departamento, y quitar Desempleo y
# Precio_Combustible no empeora el resultado.** Lo muestran tres evidencias:
#
# * **Gain:** `Desempleo` y `Precio_Combustible` aparecen con un *gain* relevante (≈8% cada una). Ese número engaña: son variables casi constantes
#   dentro de cada tienda y cambian lento en el tiempo, así que el árbol las usa como un "código" extra de tienda y época para memorizar el entrenamiento.
# * **Permutación (WMAE de validación):** desordenar Desempleo sube el WMAE en solo ≈45 y Combustible en ≈3. Desordenar el calendario lo sube en ≈1.500, y la
#   identidad tienda-depto en ≈18.000.
# * **Ablación (la prueba decisiva):** al reentrenar **sin** Desempleo ni Combustible el WMAE del LightGBM **mejora** (≈−86), y en el ensamble final
#   la diferencia (≈−15) es del mismo tamaño que cambiar solo la semilla (≈12–15). En cambio, quitar *todas* las exógenas (incluidas Temperatura e IPC)
#   lo empeora un poco (≈+39): Temperatura e IPC funcionan como marcadores de región y época, no como causas de la demanda.
# * La correlación interanual por tienda entre el cambio de ventas y el cambio de desempleo (media ≈−0,12) o de combustible (≈−0,17) es débil y cambia de signo
#   entre tiendas (de ≈−0,7 a ≈+0,8): no hay una relación estable que el modelo pueda explotar.
#
# **Conclusión para la gerencia:** con datos semanales 2010–2012 y un horizonte de 26 semanas, el desempleo y el combustible no aportan
# capacidad predictiva por sobre la estacionalidad. Su posible efecto es lento y queda absorbido en el nivel de cada tienda, que el modelo B1 corrige con el ajuste
# de nivel. El pronóstico no se degrada si se omiten, y así no hace falta proyectar variables macro para planificar.

# %% [markdown]
# ### 3.2 Estrategia de promociones: ¿mueven la demanda o son irrelevantes frente a la Navidad?

# %% [markdown]
# **Corte C (para promociones):** se entrena hasta 2012-02-03 (incluye nov-2011 a ene-2012, con Thanksgiving y Navidad con promociones registradas)
# y se valida del 2012-02-10 al 2012-04-27 (12 semanas, incluye Super Bowl 2012). Se compara el modelo con y sin las 10 variables de promoción,
# más una segunda semilla como referencia de ruido.

# %%
oC, fC = pd.Timestamp('2012-02-03'), pd.Timestamp('2012-04-27')
trnC, valC = particion(trp, oC, fC)
trnC['escala_serie'], valC['escala_serie'] = escala(trnC, [valC])
b1C = modelo_b1(trnC, valC, B1_K, B1_ALPHA)
FEAT_SIN_PROMO = [f for f in FEATURES if f not in FEAT_PROMO]
t = time.time(); modC = {}
for nombre, feats, seed in [('Con promociones (semilla 42)', FEATURES, SEED), ('Con promociones (semilla 7) → ruido', FEATURES, 7), ('Sin promociones', FEAT_SIN_PROMO, SEED)]:
    modC[nombre] = (entrenar_lgb(trnC, LGB_PARAMS, feats, seed), feats)
filasC = []
for nombre, (m, feats) in modC.items():
    p = predecir_lgb(m, valC, feats)
    filasC.append({'Variante': nombre, 'WMAE LightGBM': wmae(valC.Ventas_Semanales, p, valC.Es_Feriado),
                   'WMAE ensamble': wmae(valC.Ventas_Semanales, W_LGB * p + (1 - W_LGB) * b1C, valC.Es_Feriado)})
ablC = pd.DataFrame(filasC).set_index('Variante')
ablC['Δ LightGBM vs con promos'] = ablC['WMAE LightGBM'] - ablC.loc['Con promociones (semilla 42)', 'WMAE LightGBM']
ablC['Δ ensamble vs con promos'] = ablC['WMAE ensamble'] - ablC.loc['Con promociones (semilla 42)', 'WMAE ensamble']
ablC.to_csv(TAB + 'p3_2_ablacion_promos_corteC.csv'); print(f'Corte C: {time.time() - t:.0f} s'); display(ablC.round(1))

mC = modC['Con promociones (semilla 42)'][0]
impC = pd.Series(mC.booster_.feature_importance('gain'), index=FEATURES); impC = 100 * impC / impC.sum()
grupos_imp = {'Promociones (Promo_1..5 + activas)': FEAT_PROMO, 'Navidad (PreNavidad, Dias_a_Navidad, ev_Navidad)': ['Semana_PreNavidad', 'Dias_a_Navidad', 'ev_Navidad'],
              'Resto calendario/feriados': [f for f in FEAT_CAL + FEAT_EV if f not in ('Semana_PreNavidad', 'Dias_a_Navidad', 'ev_Navidad')],
              'Exógenas macro': FEAT_EXO, 'Identidad tienda-depto': FEAT_TIENDA}
tab_grupos = pd.Series({g: impC[c].sum() for g, c in grupos_imp.items()}, name='gain_% (modelo corte C)').sort_values(ascending=False)
display(tab_grupos.round(2).to_frame())
por_promo = pd.DataFrame({'gain_% monto': impC[PROMOS].values, 'gain_% indicador activa': impC[[p + '_activa' for p in PROMOS]].values}, index=PROMOS)
por_promo['gain_% total'] = por_promo.sum(axis=1)
display(por_promo.round(3)); por_promo.to_csv(TAB + 'p3_2_importancia_promos.csv')

# %%
# Contrafactual: ¿cuánto cambia el pronóstico si en nov-2011..ene-2012 NO hubiera habido promociones? (mismo modelo, promos = 0)
ventana = trnC[trnC.Fecha >= '2011-11-11'].copy()
p_real = predecir_lgb(mC, ventana)
sin = ventana.copy(); sin[PROMOS] = 0.0; sin[[p + '_activa' for p in PROMOS]] = 0
ventana['efecto_promos'] = p_real - predecir_lgb(mC, sin)
sem = ventana.groupby('Fecha').agg(venta_real=('Ventas_Semanales', 'sum'), efecto_promos=('efecto_promos', 'sum'))
base_normal = sem.loc[~sem.index.isin(pd.to_datetime(['2011-11-25', '2011-12-16', '2011-12-23', '2011-12-30'])), 'venta_real'].median()
sem['alza_vs_semana_tipica'] = sem.venta_real - base_normal
sem['efecto_promos_%'] = 100 * sem.efecto_promos / sem.venta_real
sem.to_csv(TAB + 'p3_2_promos_vs_navidad.csv'); display((sem / [1e6, 1e6, 1e6, 1]).round(2).rename(columns=lambda c: c + (' (MM)' if c != 'efecto_promos_%' else '')))
pn = sem.loc['2011-12-23']
display(Markdown(f'**Semana previa a Navidad (2011-12-23):** la venta supera a una semana típica del periodo en **{pn.alza_vs_semana_tipica / 1e6:,.2f} MM**, '
                 f'mientras que el aporte estimado de todas las promociones esa semana es **{pn.efecto_promos / 1e6:+,.3f} MM** ({pn["efecto_promos_%"]:+.2f}% de la venta). '
                 f'En todo el periodo nov-2011 a ene-2012 el efecto promedio de las promociones es {sem["efecto_promos_%"].mean():+.2f}% de la venta semanal.'))
fig, ax = plt.subplots(figsize=(14, 4))
(sem[['alza_vs_semana_tipica', 'efecto_promos']] / 1e6).plot.bar(ax=ax, color=['red', 'gold'])
ax.set_xticklabels([d.strftime('%Y-%m-%d') for d in sem.index], rotation=90); ax.set_ylabel('MM $ (cadena)')
ax.legend(['Alza de la semana vs semana típica (calendario)', 'Aporte estimado de las promociones (modelo)'])
ax.set_title('Promociones vs fuerza del calendario (nov-2011 a ene-2012)')
guardar(fig, '09_promos_vs_navidad.png'); plt.show()

# %%
# Evidencia descriptiva: con promo vs sin promo DENTRO de la misma semana (controla la estacionalidad)
d = tr[tr.Fecha >= '2011-11-11'].copy()
d['algun_monto'] = d[PROMOS].sum(axis=1)
st_w = d.groupby(['ID_Tienda', 'Fecha']).agg(V=('Ventas_Semanales', 'sum'), M=('algun_monto', 'first'), Tam=('Tamaño', 'first')).reset_index()
st_w['V_m2'] = st_w.V / st_w.Tam
st_w['M_dem'] = st_w.M - st_w.groupby('Fecha').M.transform('mean')
st_w['V_dem'] = st_w.V_m2 - st_w.groupby('Fecha').V_m2.transform('mean')
print('Correlación (dentro de cada semana) entre monto total de promociones de la tienda y venta por m²:', round(st_w[['M_dem', 'V_dem']].corr().iloc[0, 1], 3))

# %% [markdown]
# **Respuesta 3.2.** **Las promociones mueven la demanda, pero poco: frente a la fuerza de la Navidad son casi irrelevantes.**
#
# * **Sí aportan algo real.** En el corte C, quitar las 10 variables de promoción empeora el WMAE del LightGBM en ≈+52 (la semilla solo lo mueve ≈8)
#   y el del ensamble en ≈+16 (la semilla ≈0). Es un efecto pequeño pero distinguible del ruido. Entre las cinco, la de mayor importancia es **Promo_3**, seguida de
#   **Promo_2**, y las cinco suman ≈8,5% del *gain*. El indicador "activa" casi no aporta, porque desde nov-2011 hay promoción casi todas las semanas: lo que pesa es el **monto**.
# * **Pero su tamaño es marginal.** En el contrafactual "mismas semanas sin promociones", el modelo estima que las promociones aportan en promedio
#   ≈0,6% de la venta semanal de la cadena (entre −2,4% y +2,1% según la semana).
# * **Frente a la Navidad no compiten.** En la semana previa a Navidad (2011-12-23) la venta supera a una semana típica en ≈30,9 MM, mientras que
#   el aporte de todas las promociones esa semana es ≈0,63 MM (≈0,8%), unas **50 veces menos**. En Thanksgiving pasa lo mismo: alza ≈20,5 MM contra ≈0,67 MM de promociones.
#   Comparando tiendas dentro de la misma semana, el monto de promociones no se correlaciona con la venta por m² (r ≈ −0,07).
#
# **Implicancias para la gerencia:**
# 1. **No usar las promociones para "crear" la Navidad:** la demanda de fin de año llega igual. Descontar fuerte en diciembre regala margen sobre ventas que igual iban a ocurrir.
# 2. **Reasignar presupuesto de promociones a semanas valle** (enero–abril, post Super Bowl), donde el efecto relativo estimado es mayor (≈+1,5% a +2% en enero de 2012).
# 3. **Medir con experimentos:** con solo ~6 meses de registro y campañas simultáneas en casi todas las tiendas, el efecto causal no se identifica bien con datos
#    observacionales. Se recomienda un diseño con tiendas control (promo en un subconjunto de tiendas similares, por tipo) para estimar el retorno real de cada `Promo_k`.

# %% [markdown]
# ### 3.3 Recomendación de inventario: Super Bowl en tiendas tipo B

# %%
B = tr[tr.Tipo == 'B'].copy()
sb_fechas = pd.to_datetime(EVENTOS['Super Bowl'][:3])
filas = []
for f in sb_fechas:
    sem = B[B.Fecha == f].groupby('ID_Depto').Ventas_Semanales.sum()
    vec = B[B.Fecha.isin([f - pd.Timedelta(weeks=2), f - pd.Timedelta(weeks=1), f + pd.Timedelta(weeks=1), f + pd.Timedelta(weeks=2)])]
    vec = vec.groupby('ID_Depto').Ventas_Semanales.sum() / 4
    filas.append(pd.DataFrame({'Anio': f.year, 'venta_SB': sem, 'venta_vecinas': vec}))
sb = pd.concat(filas).reset_index()
sb['alza_%'] = 100 * (sb.venta_SB / sb.venta_vecinas - 1)
res_sb = sb.groupby('ID_Depto').agg(venta_SB_media=('venta_SB', 'mean'), venta_SB_min=('venta_SB', 'min'), venta_SB_max=('venta_SB', 'max'),
                                     venta_vecinas_media=('venta_vecinas', 'mean'), alza_media_pct=('alza_%', 'mean'),
                                     alza_min_pct=('alza_%', 'min'), anios=('Anio', 'nunique'))
res_sb['alza_abs_media'] = res_sb.venta_SB_media - res_sb.venta_vecinas_media
res_sb['participacion_SB_%'] = 100 * res_sb.venta_SB_media / res_sb.venta_SB_media.sum()
top_vol = res_sb.sort_values('venta_SB_media', ascending=False).head(10)
top_alza = res_sb[(res_sb.venta_vecinas_media > 20000) & (res_sb.anios == 3)].sort_values('alza_abs_media', ascending=False).head(10)
print('Tiendas tipo B:', sorted(B.ID_Tienda.unique().tolist()))
print('Top 10 departamentos por venta en semana Super Bowl (suma 17 tiendas B, promedio 2010-2012):'); display(top_vol.round(1))
print('Top 10 departamentos por alza incremental ($) en Super Bowl vs ±2 semanas (vecinas > $20k, presentes los 3 años):'); display(top_alza.round(1))
res_sb.to_csv(TAB + 'p3_3_superbowl_tipoB.csv')

fig, ax = plt.subplots(1, 2, figsize=(16, 4.5))
top_vol.venta_SB_media.div(1e3).plot.bar(ax=ax[0], color='purple'); ax[0].set_title('Tipo B: venta semana Super Bowl por depto (miles $, prom. 3 años)')
top_alza.alza_media_pct.plot.bar(ax=ax[1], color='darkorange'); ax[1].axhline(0, color='k'); ax[1].set_title('Tipo B: alza % Super Bowl vs semanas vecinas')
plt.tight_layout(); guardar(fig, '10_superbowl_tipoB.png'); plt.show()

# %%
# Proyección Super Bowl 2013 (2013-02-08) para tiendas B con el modelo final (se entrena con todo train más abajo y se reutiliza aquí)
print('La proyección 2013 se calcula después de entrenar el modelo final (Parte 4); ver tabla "Plan de stock Super Bowl 2013".')

# %% [markdown]
# ## Parte 4 · Desafío de predicción (bonus): `submission.csv`
# Se reentrenan B1 y LightGBM con **todo** train (origen 2012-04-27) usando los hiperparámetros elegidos, se combinan con el peso del ensamble y se
# predicen las 26 semanas de test. Las series que no existen en train quedan cubiertas por LightGBM (tienda, departamento, tipo y calendario);
# la escala desconocida se reemplaza por la mediana.

# %%
mp = preparar(maestro)
trF = mp[mp.Conjunto == 'train'].copy(); teF = mp[mp.Conjunto == 'test'].copy()
trF['escala_serie'], teF['escala_serie'] = escala(trF, [teF])
t = time.time(); modelo_final = entrenar_lgb(trF, LGB_PARAMS); print(f'LightGBM final entrenado en {time.time() - t:.0f} s')
p_lgb = predecir_lgb(modelo_final, teF)
p_b1 = modelo_b1(trF, teF, B1_K, B1_ALPHA)
teF['Ventas_Semanales'] = W_LGB * p_lgb + (1 - W_LGB) * p_b1
sub = pd.DataFrame({'Id': teF.ID_Tienda.astype(str) + '_' + teF.ID_Depto.astype(str) + '_' + teF.Fecha.dt.strftime('%Y-%m-%d'),
                    'Ventas_Semanales': teF.Ventas_Semanales.round(2)})
orden = test.ID_Tienda.astype(str) + '_' + test.ID_Depto.astype(str) + '_' + test.Fecha.dt.strftime('%Y-%m-%d')
sub = sub.set_index('Id').loc[orden].reset_index()
assert list(sub.columns) == ['Id', 'Ventas_Semanales'] and len(sub) == len(test) and sub.Id.is_unique and sub.Ventas_Semanales.notna().all()
sub.to_csv('submission.csv', index=False)
print('submission.csv:', sub.shape); display(sub.head()); print(sub.Ventas_Semanales.describe())
cmp_sem = pd.concat([trF.groupby('Fecha').Ventas_Semanales.sum(), teF.groupby('Fecha').Ventas_Semanales.sum()], keys=['real (train)', 'pronóstico (test)']).reset_index(level=0)
fig, ax = plt.subplots(figsize=(15, 4))
for k, g in cmp_sem.groupby('level_0'):
    ax.plot(g.index, g.Ventas_Semanales / 1e6, label=k)
ax.legend(); ax.set_title('Venta de la cadena: histórico y pronóstico de test (MM)'); guardar(fig, '11_pronostico_test.png'); plt.show()

# %% [markdown]
# ### 3.3 (continuación) Plan de stock para el Super Bowl 2013 en tiendas tipo B

# %%
sb13 = pd.Timestamp('2013-02-08')
exo13 = exo[exo.Fecha == sb13]
pares_B = trF[trF.Tipo == 'B'][['ID_Tienda', 'ID_Depto']].drop_duplicates()
f13 = pares_B.assign(Fecha=sb13, Es_Feriado=True, Conjunto='proy').merge(exo13.drop(columns='Es_Feriado'), on=['ID_Tienda', 'Fecha'], how='left')
for p in PROMOS:
    f13[p + '_activa'] = f13[p].notna().astype(int); f13[p] = f13[p].fillna(0.0)
f13 = f13.merge(tiendas, on='ID_Tienda')
f13['Evento'] = 'Super Bowl'; f13['Semana'] = sb13.isocalendar()[1]; f13['Mes'] = 2; f13['Anio'] = 2013; f13['Dia_Mes'] = 8
f13['Dias_a_Navidad'] = (pd.Timestamp('2013-12-25') - sb13).days; f13['Semana_PreNavidad'] = 0; f13['Semana_PreThanksgiving'] = 0
f13 = preparar(f13); f13['escala_serie'] = escala(trF, [f13])[1]
# B1 para 2013-02-08: t-52 = 2012-02-10 (Super Bowl 2012, alineado) con el ajuste de nivel al origen 2012-04-27
f13['pred_lgb'] = predecir_lgb(modelo_final, f13)
f13['pred_b1'] = modelo_b1(trF, f13, B1_K, B1_ALPHA)
f13['pred'] = W_LGB * f13.pred_lgb + (1 - W_LGB) * f13.pred_b1
# Error histórico del modelo en semanas Super Bowl (corte B, 2012-02-10) por depto, para el stock de seguridad
valB_e = DATOS_CORTE['B'][1].assign(pred=PRED[('Ensamble A+B1', 'B')])
errSB = valB_e[(valB_e.Fecha == '2012-02-10') & (valB_e.Tipo == 'B')].groupby('ID_Depto').apply(lambda g: np.sqrt(((g.Ventas_Semanales - g.pred) ** 2).sum()))
deptos_obj = list(dict.fromkeys(list(top_vol.index[:6]) + list(top_alza.index[:4])))
plan = f13.groupby('ID_Depto').pred.sum().loc[deptos_obj].rename('pronostico_SB2013').to_frame()
plan['venta_SB_hist_media'] = res_sb.loc[deptos_obj, 'venta_SB_media']
plan['alza_hist_%'] = res_sb.loc[deptos_obj, 'alza_media_pct']
plan['error_modelo_SB2012'] = errSB.reindex(deptos_obj)
plan['stock_seguridad_95%'] = 1.645 * plan.error_modelo_SB2012
plan['stock_objetivo_semana_SB'] = plan.pronostico_SB2013 + plan['stock_seguridad_95%']
plan['stock_post_evento (sem +1)'] = res_sb.loc[deptos_obj, 'venta_vecinas_media'] * (plan.pronostico_SB2013 / plan.venta_SB_hist_media)
plan['criterio'] = ['volumen' if d in top_vol.index[:6] else 'alza' for d in deptos_obj]
plan.to_csv(TAB + 'p3_3_plan_stock_SB2013.csv')
display(plan.round(0))

# %% [markdown]
# **Respuesta 3.3.** En las 17 tiendas tipo B (3, 5, 7, 9, 10, 12, 15, 16, 17, 18, 21, 22, 23, 25, 29, 35 y 45), la semana del Super Bowl
# (promedio 2010–2012) se concentra en:
#
# * **Departamentos de mayor demanda (volumen):** **72** (≈1,27 MM, 8,9% de la venta B de esa semana), **38** (≈1,03 MM), **40** (≈0,76 MM), **2** (≈0,72 MM),
#   **95** (≈0,66 MM) y **92** (≈0,56 MM). Todos suben ≈10–13% sobre sus semanas vecinas, salvo el 72, que sube ≈30%.
# * **Departamentos con mayor alza propia del evento:** **72** (+≈292 mil $, +30%), **1** (+57%, +≈146 mil $), **67** (+73%) y **18** (+112%, pero muy volátil).
#   Suben los tres años (alza mínima ≥13%), consistente con consumo de "fiesta en casa" (los nombres están anonimizados).
#
# **Estrategia de stock sugerida** (tabla *Plan de stock Super Bowl 2013*, para el 2013-02-08):
#
# 1. **Departamentos de volumen (72, 38, 40, 2, 95, 92):** reponer al **pronóstico del modelo** más un **stock de seguridad = 1,645 × error del modelo
#    en el Super Bowl 2012** (nivel de servicio ≈95%, justificado porque el negocio pesa ×5 esa semana). Por ejemplo, el depto 72 tiene un pronóstico ≈1,28 MM y un stock
#    objetivo ≈1,34 MM para las 17 tiendas. Recibir la mercadería la semana anterior (2013-02-01), no antes, para no inmovilizar capital.
# 2. **Departamentos de alza (1, 67 y también el 72):** son los que quiebran si se repone con promedios, porque su venta salta 30–73% en una sola semana. Hay que subir
#    el stock en ese porcentaje y reforzar la exhibición. En el 72 el colchón importa más: es el de mayor volumen *y* mayor alza.
# 3. **Post-evento:** volver de inmediato al nivel base (columna `stock_post_evento`, p. ej. ≈0,98 MM en el 72). El alza dura una sola semana, y sostener
#    el stock alto genera justamente el exceso de inventario post-temporada que reclama la gerencia.
# 4. **Monitoreo:** comparar la venta real de la semana SB contra el pronóstico por departamento y recalibrar el colchón para el año siguiente.

# %% [markdown]
# ## Conclusiones
# * El maestro `consolidated_dataset.csv` (421.570 filas: 344.667 de train y 76.903 de test) une las 4 tablas sin pérdidas. Las promociones nulas se imputan con 0
#   más un indicador, con la advertencia de que no hubo registro de promociones antes del 2011-11-11.
# * La estacionalidad domina: Thanksgiving y la semana **previa** a Navidad son los peaks. La semana marcada como "Navidad" es posterior y vende menos.
# * Con validación temporal de 26 semanas, el **ensamble LightGBM + naive estacional SVD con ajuste de nivel** es el mejor modelo (WMAE ≈1.631),
#   ≈49% menos error que el promedio histórico que hoy usa la empresa.
# * Desempleo y combustible no mejoran el pronóstico. Las promociones aportan poco (≈0,6% de la venta) y nada frente a la Navidad. Para el Super Bowl en
#   tiendas B conviene un stock dirigido a pocos departamentos (72, 38, 40, 2, 95, 92, más 1 y 67 por alza), con colchón estadístico y retiro inmediato post-evento.

# %%
print(f'Tiempo total de ejecución: {(time.time() - T0) / 60:.1f} min')
