"""Figuras por pregunta para la página NorthRetail (se ejecutan sobre los datos y tablas reales de la corrida)."""
import json, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

RAW, PROC, FIG, TAB = 'data/raw/', 'data/processed/', 'outputs/figuras/', 'outputs/tablas/'
sns.set_theme(style='whitegrid')
VERDE, AZUL, NARANJA, ROJO, GRIS = '#157356', '#285c96', '#d9822b', '#c0392b', '#7f8c8d'
CIFRAS = {}   # todos los números citados en la página salen de aquí


def guardar(fig, nombre):
    fig.savefig(FIG + nombre, dpi=110, bbox_inches='tight'); plt.close(fig)


def fig_1_1_uniones(train, test, exo, tiendas, maestro):
    """1.1: filas antes y después de cada unión y venta total antes/después (prueba de que no se multiplica)."""
    base = pd.concat([train.assign(Conjunto='train'), test.assign(Conjunto='test')], ignore_index=True)
    e = exo.drop(columns='Es_Feriado')
    paso2 = base.merge(e, on=['ID_Tienda', 'Fecha'], how='left')
    paso3 = paso2.merge(tiendas, on='ID_Tienda', how='left')
    filas = {'train': len(train), 'test': len(test), 'apilado\ntrain+test': len(base), 'unir\nexógenas': len(paso2),
             'unir\ntiendas': len(paso3), 'maestro\nfinal': len(maestro)}
    ventas = {'train original': train.Ventas_Semanales.sum(), 'tras unir\nexógenas': paso2.Ventas_Semanales.sum(),
              'tras unir\ntiendas': paso3.Ventas_Semanales.sum(), 'maestro\n(train)': maestro.Ventas_Semanales.sum()}
    # contraejemplo: unir solo por Fecha (error típico) multiplica las filas
    mal = train.merge(exo[['Fecha', 'Temperatura']], on='Fecha', how='left')
    CIFRAS['union_solo_fecha_filas'] = len(mal); CIFRAS['union_solo_fecha_ventas'] = float(mal.Ventas_Semanales.sum())
    CIFRAS['union_filas'] = filas; CIFRAS['union_ventas'] = {k.replace('\n', ' '): float(v) for k, v in ventas.items()}
    CIFRAS['claves_dup_exo'] = int(exo.duplicated(['ID_Tienda', 'Fecha']).sum())
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.2))
    ax[0].bar(list(filas), [v / 1e3 for v in filas.values()], color=[AZUL, AZUL, VERDE, VERDE, VERDE, VERDE])
    for i, v in enumerate(filas.values()):
        ax[0].text(i, v / 1e3 + 6, f'{v:,}'.replace(',', '.'), ha='center', fontsize=8)
    ax[0].set_title('Filas en cada paso (miles): no se pierde ni se agrega ninguna'); ax[0].set_ylabel('miles de filas')
    ax[1].bar(list(ventas), [v / 1e9 for v in ventas.values()], color=VERDE)
    ax[1].set_ylim(0, max(ventas.values()) / 1e9 * 1.2)
    for i, v in enumerate(ventas.values()):
        ax[1].text(i, v / 1e9 + .1, f'{v / 1e9:,.4f}'.replace('.', ','), ha='center', fontsize=8)
    ax[1].set_title('Venta total de train (miles de MM $): idéntica tras cada unión')
    ax[2].bar(['clave correcta\n(tienda + fecha)', 'solo por Fecha\n(error típico)'], [len(paso2[paso2.Conjunto == 'train']) / 1e3, len(mal) / 1e3], color=[VERDE, ROJO])
    ax[2].set_title('Por qué importa la clave: filas de train tras unir'); ax[2].set_ylabel('miles de filas')
    for i, v in enumerate([len(paso2[paso2.Conjunto == 'train']), len(mal)]):
        ax[2].text(i, v / 1e3 + 100, f'{v:,}'.replace(',', '.'), ha='center', fontsize=9)
    plt.tight_layout(); guardar(fig, 'p_1_1_uniones.png')


def fig_1_2_atipicos(tr, tiendas):
    """1.2: distribución (escala log), devoluciones y tiendas/departamentos atípicos."""
    v = tr.Ventas_Semanales
    st = tr.groupby('ID_Tienda').Ventas_Semanales.mean().rename('media').to_frame().join(tiendas.set_index('ID_Tienda'))
    dep = tr.groupby('ID_Depto').Ventas_Semanales
    neg = tr[tr.Ventas_Semanales < 0].groupby('ID_Depto').size().sort_values(ascending=False).head(8)
    CIFRAS['negativas'] = int((v < 0).sum()); CIFRAS['ceros'] = int((v == 0).sum()); CIFRAS['neg_top'] = {int(k): int(x) for k, x in neg.items()}
    CIFRAS['neg_pct_dep47'] = float(100 * (tr[tr.ID_Depto == 47].Ventas_Semanales < 0).mean())
    fig, ax = plt.subplots(1, 3, figsize=(18, 4.6))
    ax[0].hist(np.log10(v[v > 0]), bins=90, color=AZUL)
    ax[0].set_xticks([0, 1, 2, 3, 4, 5]); ax[0].set_xticklabels(['$1', '$10', '$100', '$1 mil', '$10 mil', '$100 mil'])
    ax[0].axvline(np.log10(v.median()), color=ROJO, ls='--'); ax[0].text(np.log10(v.median()), ax[0].get_ylim()[1] * .9, ' mediana', color=ROJO)
    ax[0].set_title('Ventas > 0 en escala logarítmica (la cola derecha es real)'); ax[0].set_xlabel('venta semanal tienda-depto')
    col = {'A': VERDE, 'B': AZUL, 'C': NARANJA}
    for t, g in st.groupby('Tipo'):
        ax[1].scatter(g['Tamaño'] / 1e3, g.media / 1e3, s=45, color=col[t], label=f'Tipo {t}')
    for i in (10, 33, 36, 35):
        ax[1].annotate(f'tienda {i}', (st.loc[i, 'Tamaño'] / 1e3, st.loc[i, 'media'] / 1e3), xytext=(6, 5), textcoords='offset points', fontsize=9, color=ROJO)
    ax[1].set_xlabel('tamaño (miles)'); ax[1].set_ylabel('venta media por fila (miles $)'); ax[1].legend()
    ax[1].set_title('Tiendas: 10 vende como A siendo B; 33 y 36 son A con tamaño C')
    ax[2].bar([str(k) for k in neg.index], neg.values, color=ROJO)
    ax[2].set_title('Ventas negativas (devoluciones) por departamento'); ax[2].set_xlabel('ID_Depto'); ax[2].set_ylabel('n° de filas negativas')
    plt.tight_layout(); guardar(fig, 'p_1_2_atipicos.png')
    # picos: departamento 72 en tienda 10 y departamento 99
    fig, ax = plt.subplots(1, 2, figsize=(15, 3.8))
    s = tr[(tr.ID_Tienda == 10) & (tr.ID_Depto == 72)]
    ax[0].plot(s.Fecha, s.Ventas_Semanales / 1e3, color=AZUL); ax[0].set_title('Tienda 10, depto 72: los picos se repiten en Thanksgiving (no son errores)')
    top = s.nlargest(2, 'Ventas_Semanales')
    ax[0].scatter(top.Fecha, top.Ventas_Semanales / 1e3, color=ROJO, zorder=3); ax[0].set_ylabel('miles $')
    CIFRAS['t10d72_mediana'] = float(s.Ventas_Semanales.median()); CIFRAS['t10d72_top'] = [(str(f.date()), float(x)) for f, x in zip(top.Fecha, top.Ventas_Semanales)]
    s2 = tr[(tr.ID_Tienda == 12) & (tr.ID_Depto == 47)]
    ax[1].plot(s2.Fecha, s2.Ventas_Semanales, 'o-', color=ROJO); ax[1].axhline(0, color='k', lw=.8)
    ax[1].set_title('Tienda 12, depto 47: pocas semanas, ceros y negativos → revisar la fuente'); ax[1].set_ylabel('$')
    CIFRAS['t12d47_n'] = int(len(s2)); CIFRAS['t12d47_neg'] = int((s2.Ventas_Semanales < 0).sum()); CIFRAS['t12d47_cero'] = int((s2.Ventas_Semanales == 0).sum())
    plt.tight_layout(); guardar(fig, 'p_1_2_picos.png')


def fig_1_3_nulos(exo, tr):
    """1.3: cobertura de promociones y qué proporción de ceros es 'imputado antes del registro'."""
    P = [f'Promo_{i}' for i in range(1, 6)]
    corte = pd.Timestamp('2011-11-11')
    antes = tr.Fecha < corte
    filas = {}
    for p in P:
        activa = tr[p + '_activa'] == 1
        filas[p] = {'valor registrado': 100 * activa.mean(), 'cero imputado antes del 2011-11-11': 100 * (~activa & antes).mean(),
                    'cero imputado desde el 2011-11-11': 100 * (~activa & ~antes).mean()}
    df = pd.DataFrame(filas).T
    CIFRAS['imputacion_pct'] = df.round(2).to_dict('index')
    CIFRAS['filas_train_antes_corte_pct'] = float(100 * antes.mean())
    nul_ex = exo[P].isna().mean() * 100
    CIFRAS['nulos_exo_pct'] = nul_ex.round(2).to_dict()
    fig, ax = plt.subplots(1, 3, figsize=(18, 4.4))
    cob = exo.assign(**{p: exo[p].notna() for p in P}).groupby('Fecha')[P].mean() * 100
    cob.plot(ax=ax[0], lw=1.6); ax[0].axvline(corte, color=ROJO, ls='--'); ax[0].text(corte, 55, ' 2011-11-11\n inicio del registro', color=ROJO, fontsize=9)
    ax[0].set_ylabel('% de tiendas con dato'); ax[0].set_title('Cobertura de cada promoción en el tiempo (tabla exógena)')
    df.plot.barh(stacked=True, ax=ax[1], color=[VERDE, NARANJA, GRIS]); ax[1].set_title('Qué es cada fila de train tras imputar (%)')
    ax[1].legend(fontsize=8, loc='lower right'); ax[1].set_xlabel('% de filas de train')
    d = tr[tr.Fecha >= corte]
    ax[2].hist(d.loc[d.Promo_1_activa == 1, 'Promo_1'].clip(-2000, 40000), bins=60, color=AZUL, alpha=.8, label='Promo_1 registrada')
    ax[2].set_title('Después de imputar, el monto registrado queda intacto\n(Promo_1 ≥ 2011-11-11; el 0 = «no hubo campaña» va aparte)'); ax[2].set_xlabel('monto de promoción')
    plt.tight_layout(); guardar(fig, 'p_1_3_nulos.png')


def fig_1_4_estacionalidad(tr):
    """1.4: ¿subió la venta o había más filas? total semanal vs filas vs venta media por fila, según tipo de semana."""
    sem = tr.groupby('Fecha').agg(total=('Ventas_Semanales', 'sum'), filas=('Ventas_Semanales', 'size'), evento=('Evento', 'first'), pre=('Semana_PreNavidad', 'max')).reset_index()
    sem['tipo'] = np.where(sem.pre == 1, 'Previa a Navidad\n(no marcada)', sem.evento.replace({'Normal': 'Normal', 'Navidad': 'Navidad\n(marcada)'}))
    orden = ['Normal', 'Labor Day', 'Super Bowl', 'Thanksgiving', 'Navidad\n(marcada)', 'Previa a Navidad\n(no marcada)']
    res = sem.groupby('tipo').agg(total=('total', 'mean'), filas=('filas', 'mean'), n_sem=('total', 'size')).reindex(orden)
    res['por_fila'] = res.total / res.filas
    CIFRAS['tipos_semana'] = {k.replace('\n', ' '): {kk: float(vv) for kk, vv in r.items()} for k, r in res.iterrows()}
    fig, ax = plt.subplots(1, 3, figsize=(18, 4.6))
    cols = [GRIS, AZUL, AZUL, VERDE, ROJO, NARANJA]
    for a, c, t, f in zip(ax, ['total', 'filas', 'por_fila'], ['Venta total semanal de la cadena (MM $)', 'Filas (tienda-depto) por semana', 'Venta media por fila ($)'], [1e6, 1, 1]):
        a.bar(range(len(res)), res[c] / f, color=cols); a.set_xticks(range(len(res))); a.set_xticklabels(res.index, fontsize=8)
        a.set_title(t)
        for i, x in enumerate(res[c] / f):
            a.text(i, x * 1.01, f'{x:,.1f}'.replace(',', 'X').replace('.', ',').replace('X', '.') if c != 'filas' else f'{x:,.0f}'.replace(',', '.'), ha='center', fontsize=8)
    plt.tight_layout(); guardar(fig, 'p_1_4_tipos_semana.png')
    # Navidad: mismos pares tienda-depto en ambas semanas
    a, b = tr[tr.Fecha == '2011-12-23'], tr[tr.Fecha == '2011-12-30']
    comunes = set(zip(a.ID_Tienda, a.ID_Depto)) & set(zip(b.ID_Tienda, b.ID_Depto))
    ka = a[[(x, y) in comunes for x, y in zip(a.ID_Tienda, a.ID_Depto)]]; kb = b[[(x, y) in comunes for x, y in zip(b.ID_Tienda, b.ID_Depto)]]
    CIFRAS['navidad_pares'] = {'pares_comunes': len(comunes), 'previa_2011_12_23': float(ka.Ventas_Semanales.sum()), 'marcada_2011_12_30': float(kb.Ventas_Semanales.sum())}
    cad = sem.set_index('Fecha')
    fig, ax = plt.subplots(1, 2, figsize=(16, 4.4))
    for y, c, ls in [(2010, AZUL, '--'), (2011, VERDE, '-')]:
        oficial = pd.Timestamp({2010: '2010-12-31', 2011: '2011-12-30'}[y])
        w = cad.loc[oficial - pd.Timedelta(weeks=4): oficial + pd.Timedelta(weeks=1)]
        ax[0].plot(range(-4, 2), w.total.values / 1e6, ls, marker='o', color=c, label=str(y))
    ax[0].axvline(0, color=NARANJA, ls=':'); ax[0].text(0.05, ax[0].get_ylim()[0] + 2, 'semana\nmarcada', color=NARANJA, fontsize=9)
    ax[0].set_xlabel('semanas respecto de la semana marcada como feriado'); ax[0].set_ylabel('MM $'); ax[0].legend(); ax[0].set_title('Navidad: el peak es la semana anterior a la marcada')
    ax[1].bar(['viernes 23/12/2011\n(previa, no marcada)', 'viernes 30/12/2011\n(marcada)'], [ka.Ventas_Semanales.sum() / 1e6, kb.Ventas_Semanales.sum() / 1e6], color=[NARANJA, ROJO])
    ax[1].set_title(f'Mismos {len(comunes):,} pares tienda-depto en ambas semanas (MM $)'.replace(',', '.'))
    for i, x in enumerate([ka.Ventas_Semanales.sum(), kb.Ventas_Semanales.sum()]):
        ax[1].text(i, x / 1e6 + .8, f'{x / 1e6:,.2f}'.replace('.', ','), ha='center')
    plt.tight_layout(); guardar(fig, 'p_1_4_navidad.png')


def fig_2_1_cortes():
    """2.1: línea de tiempo de los cortes de validación y del test."""
    cortes = [('Corte A', '2010-02-05', '2011-04-29', '2011-10-28'), ('Corte B', '2010-02-05', '2011-10-28', '2012-04-27'),
              ('Corte C (promos)', '2010-02-05', '2012-02-03', '2012-04-27'), ('Test final', '2010-02-05', '2012-04-27', '2012-10-26')]
    fig, ax = plt.subplots(figsize=(15, 3.6))
    for i, (n, ini, o, f) in enumerate(cortes):
        ini, o, f = map(pd.Timestamp, (ini, o, f)); y = len(cortes) - i
        ax.barh(y, (o - ini).days, left=ini.toordinal(), color=AZUL if n != 'Test final' else GRIS, height=.5, label='entrena' if i == 0 else None)
        ax.barh(y, (f - o).days, left=o.toordinal(), color=VERDE if n != 'Test final' else NARANJA, height=.5, label='valida (con ventas reales)' if i == 0 else ('pronostica (sin ventas)' if n == 'Test final' else None))
        ax.text(o.toordinal(), y + .33, f'origen {o.date()}', fontsize=8, ha='center')
    ax.set_yticks(range(1, len(cortes) + 1)); ax.set_yticklabels([c[0] for c in cortes][::-1])
    ticks = pd.date_range('2010-04-01', '2012-10-01', freq='6MS'); ax.set_xticks([t.toordinal() for t in ticks]); ax.set_xticklabels([t.strftime('%Y-%m') for t in ticks])
    ax.legend(loc='upper left', fontsize=8); ax.set_title('Validación temporal: siempre se entrena con el pasado y se pronostican 26 semanas hacia adelante (C: 12)')
    plt.tight_layout(); guardar(fig, 'p_2_1_cortes.png')


def fig_2_2_hiperparametros():
    """2.2: búsqueda de hiperparámetros de los tres modelos."""
    g1 = pd.read_csv(TAB + 'p2_grid_b1.csv'); g2 = pd.read_csv(TAB + 'p2_grid_b2.csv'); gl = pd.read_csv(TAB + 'p2_grid_lgb.csv')
    fig, ax = plt.subplots(1, 3, figsize=(18, 4.6))
    h = g1.pivot(index='k', columns='alpha', values='WMAE_promedio'); h = h.loc[['sin SVD', '4', '8', '12', '20']] if 'sin SVD' in h.index else h
    sns.heatmap(h, annot=True, fmt='.0f', cmap='YlGn_r', ax=ax[0], cbar=False); ax[0].set_title('B1: WMAE promedio por k (SVD) y α (nivel)')
    g2['cfg'] = g2.changepoint_prior_scale.astype(str) + '·' + g2.seasonality_mode.str[:4] + '·m' + g2.mezcla_t52.astype(str)
    g2 = g2.sort_values('WMAE_promedio'); ax[1].barh(g2.cfg[::-1], g2.WMAE_promedio[::-1], color=AZUL); ax[1].set_xlim(g2.WMAE_promedio.min() * .95, g2.WMAE_promedio.max() * 1.02)
    ax[1].set_title('B2 Prophet: 12 configuraciones'); ax[1].set_xlabel('WMAE promedio'); ax[1].tick_params(axis='y', labelsize=7)
    gl = gl.sort_values('WMAE_promedio'); gl['cfg'] = 'hoja ' + gl.num_leaves.astype(str) + ' · lr ' + gl.learning_rate.astype(str) + ' · n ' + gl.n_estimators.astype(str)
    ax[2].barh(gl.cfg[::-1], gl.WMAE_promedio[::-1], color=VERDE); ax[2].set_xlim(gl.WMAE_promedio.min() * .95, gl.WMAE_promedio.max() * 1.02)
    ax[2].set_title('A LightGBM: 6 combinaciones aleatorias'); ax[2].set_xlabel('WMAE promedio'); ax[2].tick_params(axis='y', labelsize=8)
    plt.tight_layout(); guardar(fig, 'p_2_2_hiperparametros.png')


def fig_2_3_wmae():
    """2.3: WMAE por modelo y error en feriados vs normales."""
    w = pd.read_csv(TAB + 'p2_tabla_wmae.csv', index_col=0).sort_values('WMAE promedio')
    fig, ax = plt.subplots(1, 2, figsize=(17, 4.4))
    y = np.arange(len(w)); ax[0].barh(y - .2, w.A, .4, color=AZUL, label='corte A'); ax[0].barh(y + .2, w.B, .4, color=VERDE, label='corte B')
    ax[0].set_yticks(y); ax[0].set_yticklabels(w.index, fontsize=8); ax[0].invert_yaxis(); ax[0].legend(); ax[0].set_title('WMAE por modelo y corte (menor es mejor)')
    ax[1].barh(y - .2, w['MAE feriados (corte B)'], .4, color=NARANJA, label='MAE semanas feriado (corte B)'); ax[1].barh(y + .2, w['MAE normales (prom.)'], .4, color=GRIS, label='MAE semanas normales')
    ax[1].set_yticks(y); ax[1].set_yticklabels(w.index, fontsize=8); ax[1].invert_yaxis(); ax[1].legend(); ax[1].set_title('El error en feriados es el que más pesa en el WMAE (×5)')
    plt.tight_layout(); guardar(fig, 'p_2_3_wmae.png')


def fig_3_1_exogenas():
    """3.1: ablación de desempleo/combustible y permutación."""
    a = pd.read_csv(TAB + 'p3_ablacion.csv', index_col=0); p = pd.read_csv(TAB + 'p3_permutacion.csv', index_col=0)
    fig, ax = plt.subplots(1, 2, figsize=(17, 4.4))
    d = a[['Δ vs completo', 'Δ ensamble vs completo']].rename(columns={'Δ vs completo': 'LightGBM solo', 'Δ ensamble vs completo': 'Ensamble final'})
    d.plot.barh(ax=ax[0], color=[AZUL, VERDE]); ax[0].axvline(0, color='k'); ax[0].invert_yaxis()
    ax[0].set_title('Ablación: cambio del WMAE al quitar variables (negativo = mejora)'); ax[0].set_xlabel('Δ WMAE vs modelo completo'); ax[0].tick_params(axis='y', labelsize=8)
    p['promedio'].sort_values().plot.barh(ax=ax[1], color=GRIS); ax[1].set_xscale('symlog', linthresh=10)
    ax[1].set_title('Permutación: alza del WMAE al desordenar cada grupo (escala log)'); ax[1].set_xlabel('Δ WMAE')
    plt.tight_layout(); guardar(fig, 'p_3_1_exogenas.png')


def fig_3_2_promos():
    """3.2: promociones vs calendario, por semana, y ablación del corte C."""
    s = pd.read_csv(TAB + 'p3_2_promos_vs_navidad.csv', index_col=0, parse_dates=True); c = pd.read_csv(TAB + 'p3_2_ablacion_promos_corteC.csv', index_col=0)
    fig, ax = plt.subplots(1, 2, figsize=(17, 4.4))
    (s[['alza_vs_semana_tipica', 'efecto_promos']] / 1e6).rename(columns={'alza_vs_semana_tipica': 'alza de calendario', 'efecto_promos': 'aporte de promociones'}).plot.bar(ax=ax[0], color=[ROJO, '#e0b000'])
    ax[0].set_xticklabels([d.strftime('%m-%d') for d in s.index], rotation=60); ax[0].set_ylabel('MM $ (cadena)'); ax[0].set_title('Nov-2011 a feb-2012: calendario vs promociones')
    c[['Δ LightGBM vs con promos', 'Δ ensamble vs con promos']].plot.barh(ax=ax[1], color=[AZUL, VERDE]); ax[1].axvline(0, color='k'); ax[1].invert_yaxis()
    ax[1].set_title('Corte C: cambio del WMAE al quitar promociones (positivo = empeora)'); ax[1].tick_params(axis='y', labelsize=8)
    plt.tight_layout(); guardar(fig, 'p_3_2_promos.png')


def fig_3_3_stock():
    """3.3: venta del Super Bowl por depto en tiendas B y plan de stock 2013."""
    sb = pd.read_csv(TAB + 'p3_3_superbowl_tipoB.csv', index_col=0); pl = pd.read_csv(TAB + 'p3_3_plan_stock_SB2013.csv', index_col=0)
    top = sb.sort_values('venta_SB_media', ascending=False).head(10)
    fig, ax = plt.subplots(1, 2, figsize=(17, 4.6))
    x = np.arange(len(top)); ax[0].bar(x - .2, top.venta_vecinas_media / 1e3, .4, color=GRIS, label='semanas vecinas (±2)'); ax[0].bar(x + .2, top.venta_SB_media / 1e3, .4, color=VERDE, label='semana Super Bowl')
    ax[0].set_xticks(x); ax[0].set_xticklabels([str(i) for i in top.index]); ax[0].set_xlabel('ID_Depto'); ax[0].set_ylabel('miles $ (17 tiendas B)'); ax[0].legend()
    ax[0].set_title('Tipo B: venta del Super Bowl vs semanas vecinas (prom. 2010-2012)')
    x = np.arange(len(pl)); ax[1].bar(x - .27, pl.pronostico_SB2013 / 1e3, .27, color=AZUL, label='pronóstico SB 2013'); ax[1].bar(x, pl.stock_objetivo_semana_SB / 1e3, .27, color=VERDE, label='stock objetivo (pronóstico + 1,645σ)')
    ax[1].bar(x + .27, pl['stock_post_evento (sem +1)'] / 1e3, .27, color=NARANJA, label='nivel post-evento (semana +1)')
    ax[1].set_xticks(x); ax[1].set_xticklabels([str(i) for i in pl.index]); ax[1].set_xlabel('ID_Depto'); ax[1].set_ylabel('miles $'); ax[1].legend(fontsize=8)
    ax[1].set_title('Plan de stock para el Super Bowl 2013 (2013-02-08), tiendas B')
    plt.tight_layout(); guardar(fig, 'p_3_3_stock.png')


if __name__ == '__main__':
    train = pd.read_csv(RAW + 'train.csv', parse_dates=['Fecha']); test = pd.read_csv(RAW + 'test.csv', parse_dates=['Fecha'])
    exo = pd.read_csv(RAW + 'variables_exogenas.csv', parse_dates=['Fecha']); tiendas = pd.read_csv(RAW + 'info_tiendas.csv')
    maestro = pd.read_csv(PROC + 'consolidated_dataset.csv', parse_dates=['Fecha'])
    tr = maestro[maestro.Conjunto == 'train']
    fig_1_1_uniones(train, test, exo, tiendas, maestro)
    fig_1_2_atipicos(tr, tiendas)
    fig_1_3_nulos(exo, tr)
    fig_1_4_estacionalidad(tr)
    fig_2_1_cortes(); fig_2_2_hiperparametros(); fig_2_3_wmae(); fig_3_1_exogenas(); fig_3_2_promos(); fig_3_3_stock()
    json.dump(CIFRAS, open(TAB + 'cifras_pagina.json', 'w'), ensure_ascii=False, indent=1, default=float)
    print('listo', sorted(f for f in os.listdir(FIG) if f.startswith('p_')))
