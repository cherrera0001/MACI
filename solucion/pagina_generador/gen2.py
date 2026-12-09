import ast, base64, io, re, html, json
import pandas as pd, numpy as np
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter
from PIL import Image

SOL = '/workspace/maci/solucion/'
src = open(SOL + 'nb_src.py', encoding='utf-8').read()
code = '\n'.join(b for b in re.split(r'^# %%', src, flags=re.M)[1:] if not b.startswith(' [markdown]'))
code = '\n'.join(l for l in code.split('\n'))
tree = ast.parse(code)
FUN = {n.name: ast.get_source_segment(code, n) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}

def tramo(ini, fin):
    i = src.index(ini); j = src.index(fin, i)
    return src[i:j].rstrip()

FMT = HtmlFormatter(nowrap=True)
def py(c, titulo=None):
    h = highlight(c.strip('\n'), PythonLexer(), FMT)
    cab = f'<div class="nr-code-t">{html.escape(titulo)}</div>' if titulo else ''
    return f'<figure class="nr-code">{cab}<pre><code>{h}</code></pre></figure>'
def fn(*names, titulo=None):
    return py('\n\n'.join(FUN[n] for n in names), titulo or ('Funciones: ' + ', '.join(f'{n}()' for n in names)))

def img(nombre, alt, ancho=1100):
    im = Image.open(SOL + 'outputs/figuras/' + nombre).convert('RGB')
    if im.width > ancho:
        im = im.resize((ancho, int(im.height * ancho / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=78)
    return f'<img class="nr-img" alt="{html.escape(alt)}" src="data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}">'

def n(x, d=1):
    s = f'{x:,.{d}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')
def tabla(df, caption, fmt=None, index=True):
    fmt = fmt or {}
    cols = list(df.columns)
    th = (f'<th>{html.escape(str(df.index.name or ""))}</th>' if index else '') + ''.join(f'<th>{html.escape(str(c))}</th>' for c in cols)
    filas = []
    for idx, r in df.iterrows():
        tds = (f'<th scope="row">{html.escape(str(idx))}</th>' if index else '')
        for c in cols:
            v = r[c]
            if isinstance(v, (float, np.floating, int, np.integer)) and not isinstance(v, bool):
                v = '—' if pd.isna(v) else n(v, fmt.get(c, 1))
            tds += f'<td>{html.escape(str(v))}</td>'
        filas.append(f'<tr>{tds}</tr>')
    return f'<div class="nr-data"><table><caption><small>{caption}</small></caption><thead><tr>{th}</tr></thead><tbody>{"".join(filas)}</tbody></table></div>'

CIF = json.load(open(SOL + 'outputs/tablas/cifras_pagina.json', encoding='utf-8'))
TS = CIF['tipos_semana']; NP = CIF['navidad_pares']
_fsrc = open(SOL + 'figuras_pagina.py', encoding='utf-8').read(); _ft = ast.parse(_fsrc)
FUN2 = {n_.name: ast.get_source_segment(_fsrc, n_) for n_ in _ft.body if isinstance(n_, ast.FunctionDef)}
def figfn(name):
    return py(FUN2[name] + "\n\n# se ejecuta con: " + name + "(...)  (ver figuras_pagina.py)", 'Código que genera el gráfico: ' + name + '()  [figuras_pagina.py]')
T = lambda f, **k: pd.read_csv(SOL + 'outputs/tablas/' + f, **k)
wm = T('p2_tabla_wmae.csv', index_col=0)
fer = T('p1_4_feriados.csv')
gb1 = T('p2_grid_b1.csv'); gb2 = T('p2_grid_b2.csv'); glg = T('p2_grid_lgb.csv')
perm = T('p3_permutacion.csv', index_col=0); imp = T('p3_importancia_gain.csv', index_col=0)
abl = T('p3_ablacion.csv', index_col=0); ablC = T('p3_2_ablacion_promos_corteC.csv', index_col=0)
ipromo = T('p3_2_importancia_promos.csv', index_col=0); pvn = T('p3_2_promos_vs_navidad.csv', index_col=0)
sb = T('p3_3_superbowl_tipoB.csv', index_col=0); plan = T('p3_3_plan_stock_SB2013.csv', index_col=0)
tie = T('p1_2_tiendas.csv', index_col=0); dep = T('p1_2_departamentos.csv', index_col=0)
sub = pd.read_csv(SOL + 'submission.csv')
mae = pd.read_csv(SOL + 'data/processed/consolidated_dataset.csv', usecols=['Fecha', 'Conjunto', 'Es_Feriado', 'Ventas_Semanales'], parse_dates=['Fecha'])
trn = mae[mae.Conjunto == 'train']
vb = trn[(trn.Fecha > '2011-10-28') & (trn.Fecha <= '2012-04-27')]
nf, nn = int(vb.Es_Feriado.sum()), int((~vb.Es_Feriado).sum())
E = 'Ensamble A+B1'
wB, mfB = wm.loc[E, 'B'], wm.loc[E, 'MAE feriados (corte B)']
mnB = (wB * (5 * nf + nn) - 5 * nf * mfB) / nn
v = trn.Ventas_Semanales
TOT = dict(n_train=len(trn), n_test=int((mae.Conjunto == 'test').sum()), n_total=len(mae))
pn = pvn.loc['2011-12-23']
best_b1 = gb1.iloc[0]; best_b2 = gb2.iloc[0]; best_lg = glg.iloc[0]

# ---------- ejemplo numérico WMAE ----------
ej = pd.DataFrame({'Semana': ['2011-12-16', '2011-12-23', '2011-12-30 (feriado)', '2012-02-10 (feriado)'],
                   'Real y': [21500.0, 30200.0, 18400.0, 24100.0], 'Pronóstico ŷ': [20000.0, 27600.0, 21000.0, 23300.0]})
ej['|y−ŷ|'] = (ej['Real y'] - ej['Pronóstico ŷ']).abs()
ej['Peso w'] = [1, 1, 5, 5]
ej['w·|y−ŷ|'] = ej['Peso w'] * ej['|y−ŷ|']
ej_w = ej['w·|y−ŷ|'].sum() / ej['Peso w'].sum(); ej_m = ej['|y−ŷ|'].mean()
ejt = ej.set_index('Semana')

MATH_WMAE = '''<math display="block"><mrow><mi>WMAE</mi><mo>=</mo><mfrac><mrow><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msub><mi>w</mi><mi>i</mi></msub><mo>⁢</mo><mrow><mo>|</mo><msub><mi>y</mi><mi>i</mi></msub><mo>−</mo><msub><mover><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>|</mo></mrow></mrow><mrow><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msub><mi>w</mi><mi>i</mi></msub></mrow></mfrac><mspace width="1.5em"/><msub><mi>w</mi><mi>i</mi></msub><mo>=</mo><mrow><mo>{</mo><mtable><mtr><mtd><mn>5</mn></mtd><mtd><mtext>si Es_Feriado = True</mtext></mtd></mtr><mtr><mtd><mn>1</mn></mtd><mtd><mtext>en otro caso</mtext></mtd></mtr></mtable></mrow></mrow></math>'''
MATH_DESC = '''<math display="block"><mrow><mi>WMAE</mi><mo>=</mo><mfrac><mrow><mn>5</mn><mo>⁢</mo><msub><mi>n</mi><mi>F</mi></msub><mo>⁢</mo><msub><mi>MAE</mi><mi>F</mi></msub><mo>+</mo><msub><mi>n</mi><mi>N</mi></msub><mo>⁢</mo><msub><mi>MAE</mi><mi>N</mi></msub></mrow><mrow><mn>5</mn><mo>⁢</mo><msub><mi>n</mi><mi>F</mi></msub><mo>+</mo><msub><mi>n</mi><mi>N</mi></msub></mrow></mfrac></mrow></math>'''
MATH_MAE = '<math display="block"><mrow><mi>MAE</mi><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><mrow><mo>|</mo><msub><mi>y</mi><mi>i</mi></msub><mo>−</mo><msub><mover><mi>y</mi><mo>^</mo></mover><mi>i</mi></msub><mo>|</mo></mrow></mrow></math>'
MATH_LIFT = '<math display="block"><mrow><mtext>Alza</mtext><mo>(%)</mo><mo>=</mo><mn>100</mn><mo>⋅</mo><mrow><mo>(</mo><mfrac><msub><mi>V</mi><mtext>feriado</mtext></msub><mrow><mfrac><mn>1</mn><mn>4</mn></mfrac><munder><mo>∑</mo><mrow><mi>k</mi><mo>∈</mo><mo>{</mo><mo>−</mo><mn>2</mn><mo>,</mo><mo>−</mo><mn>1</mn><mo>,</mo><mn>1</mn><mo>,</mo><mn>2</mn><mo>}</mo></mrow></munder><msub><mi>V</mi><mrow><mi>t</mi><mo>+</mo><mi>k</mi></mrow></msub></mrow></mfrac><mo>−</mo><mn>1</mn><mo>)</mo></mrow></mrow></math>'
MATH_Z = '<math display="block"><mrow><msub><mi>z</mi><mi>j</mi></msub><mo>=</mo><mfrac><mrow><msub><mi>g</mi><mi>j</mi></msub><mo>−</mo><mover><mi>g</mi><mo>¯</mo></mover></mrow><msub><mi>s</mi><mi>g</mi></msub></mfrac><mo>,</mo><mspace width="1em"/><msub><mi>g</mi><mi>j</mi></msub><mo>=</mo><mn>100</mn><mo>⋅</mo><mrow><mo>(</mo><mfrac><msub><mi>V</mi><mrow><mi>j</mi><mo>,</mo><mn>2011</mn></mrow></msub><msub><mi>V</mi><mrow><mi>j</mi><mo>,</mo><mn>2010</mn></mrow></msub></mfrac><mo>−</mo><mn>1</mn><mo>)</mo></mrow><mo>,</mo><mspace width="1em"/><mtext>IQR: </mtext><mo>[</mo><msub><mi>Q</mi><mn>1</mn></msub><mo>−</mo><mn>1.5</mn><mo>⋅</mo><mi>IQR</mi><mo>,</mo><msub><mi>Q</mi><mn>3</mn></msub><mo>+</mo><mn>1.5</mn><mo>⋅</mo><mi>IQR</mi><mo>]</mo></mrow></math>'
MATH_SVD = '<math display="block"><mrow><msub><mi>M</mi><mi>d</mi></msub><mo>=</mo><mi>U</mi><mi>Σ</mi><msup><mi>V</mi><mo>⊤</mo></msup><mspace width="1em"/><mo>⇒</mo><mspace width="1em"/><msub><mover><mi>M</mi><mo>~</mo></mover><mi>d</mi></msub><mo>=</mo><munderover><mo>∑</mo><mrow><mi>r</mi><mo>=</mo><mn>1</mn></mrow><mi>k</mi></munderover><msub><mi>σ</mi><mi>r</mi></msub><mo>⁢</mo><msub><mi>u</mi><mi>r</mi></msub><msubsup><mi>v</mi><mi>r</mi><mo>⊤</mo></msubsup></mrow></math>'
MATH_B1 = '<math display="block"><mrow><msub><mover><mi>y</mi><mo>^</mo></mover><mrow><mi>s</mi><mo>,</mo><mi>d</mi><mo>,</mo><mi>t</mi></mrow></msub><mo>=</mo><msub><mover><mi>y</mi><mo>~</mo></mover><mrow><mi>s</mi><mo>,</mo><mi>d</mi><mo>,</mo><mi>t</mi><mo>−</mo><mn>52</mn></mrow></msub><mo>⋅</mo><mrow><mo>(</mo><mn>1</mn><mo>+</mo><mi>α</mi><mo>(</mo><msub><mi>g</mi><mrow><mi>s</mi><mo>,</mo><mi>d</mi></mrow></msub><mo>−</mo><mn>1</mn><mo>)</mo><mo>)</mo></mrow><mo>,</mo><mspace width="1em"/><msub><mi>g</mi><mrow><mi>s</mi><mo>,</mo><mi>d</mi></mrow></msub><mo>=</mo><mtext>clip</mtext><mrow><mo>(</mo><mfrac><mrow><msubsup><mo>∑</mo><mrow><mi>h</mi><mo>=</mo><mn>0</mn></mrow><mn>7</mn></msubsup><msub><mover><mi>y</mi><mo>~</mo></mover><mrow><mi>o</mi><mo>−</mo><mi>h</mi></mrow></msub></mrow><mrow><msubsup><mo>∑</mo><mrow><mi>h</mi><mo>=</mo><mn>0</mn></mrow><mn>7</mn></msubsup><msub><mover><mi>y</mi><mo>~</mo></mover><mrow><mi>o</mi><mo>−</mo><mn>52</mn><mo>−</mo><mi>h</mi></mrow></msub></mrow></mfrac><mo>;</mo><mn>0.7</mn><mo>;</mo><mn>1.4</mn><mo>)</mo></mrow></mrow></math>'
MATH_PROPHET = '<math display="block"><mrow><msub><mi>Y</mi><mrow><mi>s</mi><mo>,</mo><mi>t</mi></mrow></msub><mo>=</mo><mi>g</mi><mo>(</mo><mi>t</mi><mo>)</mo><mo>+</mo><mi>s</mi><mo>(</mo><mi>t</mi><mo>)</mo><mo>+</mo><mi>h</mi><mo>(</mo><mi>t</mi><mo>)</mo><mo>+</mo><msub><mi>ε</mi><mi>t</mi></msub><mo>,</mo><mspace width="1em"/><msub><mover><mi>y</mi><mo>^</mo></mover><mrow><mi>s</mi><mo>,</mo><mi>d</mi><mo>,</mo><mi>t</mi></mrow></msub><mo>=</mo><msub><mover><mi>Y</mi><mo>^</mo></mover><mrow><mi>s</mi><mo>,</mo><mi>t</mi></mrow></msub><mo>⋅</mo><mrow><mo>[</mo><mi>m</mi><mo>⁢</mo><msub><mi>p</mi><mrow><mi>s</mi><mo>,</mo><mi>d</mi><mo>,</mo><mi>t</mi><mo>−</mo><mn>52</mn></mrow></msub><mo>+</mo><mo>(</mo><mn>1</mn><mo>−</mo><mi>m</mi><mo>)</mo><mo>⁢</mo><msubsup><mi>p</mi><mrow><mi>s</mi><mo>,</mo><mi>d</mi></mrow><mtext>8 sem</mtext></msubsup><mo>]</mo></mrow></mrow></math>'
MATH_LGB = '<math display="block"><mrow><munder><mo>min</mo><mi>f</mi></munder><munder><mo>∑</mo><mi>i</mi></munder><msub><mi>w</mi><mi>i</mi></msub><msub><mi>e</mi><mi>i</mi></msub><mo>⁢</mo><mrow><mo>|</mo><mfrac><msub><mi>y</mi><mi>i</mi></msub><msub><mi>e</mi><mi>i</mi></msub></mfrac><mo>−</mo><mi>f</mi><mo>(</mo><msub><mi>x</mi><mi>i</mi></msub><mo>)</mo><mo>|</mo></mrow><mo>=</mo><munder><mo>∑</mo><mi>i</mi></munder><msub><mi>w</mi><mi>i</mi></msub><mo>⁢</mo><mrow><mo>|</mo><msub><mi>y</mi><mi>i</mi></msub><mo>−</mo><msub><mi>e</mi><mi>i</mi></msub><mi>f</mi><mo>(</mo><msub><mi>x</mi><mi>i</mi></msub><mo>)</mo><mo>|</mo></mrow><mo>,</mo><mspace width="1em"/><msub><mi>e</mi><mi>i</mi></msub><mo>=</mo><mtext>promedio de |ventas| de la serie en entrenamiento</mtext></mrow></math>'
MATH_ENS = f'<math display="block"><mrow><msub><mover><mi>y</mi><mo>^</mo></mover><mtext>ens</mtext></msub><mo>=</mo><mn>{n(0.3,1)}</mn><mo>⋅</mo><msub><mover><mi>y</mi><mo>^</mo></mover><mtext>LightGBM</mtext></msub><mo>+</mo><mn>{n(0.7,1)}</mn><mo>⋅</mo><msub><mover><mi>y</mi><mo>^</mo></mover><mtext>B1</mtext></msub></mrow></math>'
MATH_PERM = '<math display="block"><mrow><msub><mi>I</mi><mi>G</mi></msub><mo>=</mo><mfrac><mn>1</mn><mi>R</mi></mfrac><munderover><mo>∑</mo><mrow><mi>r</mi><mo>=</mo><mn>1</mn></mrow><mi>R</mi></munderover><mrow><mo>[</mo><mi>WMAE</mi><mo>(</mo><msub><mi>X</mi><mrow><mi>G</mi><mtext> permutado</mtext><mo>,</mo><mi>r</mi></mrow></msub><mo>)</mo><mo>−</mo><mi>WMAE</mi><mo>(</mo><mi>X</mi><mo>)</mo><mo>]</mo></mrow><mo>,</mo><mspace width="1em"/><mi>R</mi><mo>=</mo><mn>3</mn></mrow></math>'
MATH_CF = '<math display="block"><mrow><msub><mi>Δ</mi><mtext>promo</mtext></msub><mo>(</mo><mi>t</mi><mo>)</mo><mo>=</mo><munder><mo>∑</mo><mrow><mi>s</mi><mo>,</mo><mi>d</mi></mrow></munder><mrow><mo>[</mo><mover><mi>f</mi><mo>^</mo></mover><mo>(</mo><msub><mi>x</mi><mrow><mi>s</mi><mo>,</mo><mi>d</mi><mo>,</mo><mi>t</mi></mrow></msub><mo>)</mo><mo>−</mo><mover><mi>f</mi><mo>^</mo></mover><mo>(</mo><msub><mi>x</mi><mrow><mi>s</mi><mo>,</mo><mi>d</mi><mo>,</mo><mi>t</mi></mrow></msub><mo>∣</mo><mtext>Promo</mtext><mo>=</mo><mn>0</mn><mo>)</mo><mo>]</mo></mrow></mrow></math>'
MATH_SS = '<math display="block"><mrow><msub><mi>S</mi><mi>d</mi></msub><mo>=</mo><msub><mover><mi>y</mi><mo>^</mo></mover><mrow><mi>d</mi><mo>,</mo><mtext>SB2013</mtext></mrow></msub><mo>+</mo><munder><munder><mrow><mn>1.645</mn><mo>⋅</mo><msub><mi>σ</mi><mi>d</mi></msub></mrow><mo>⏟</mo></munder><mtext>stock de seguridad (95%)</mtext></munder><mo>,</mo><mspace width="1em"/><msub><mi>σ</mi><mi>d</mi></msub><mo>=</mo><msqrt><mrow><munder><mo>∑</mo><mrow><mi>s</mi><mo>∈</mo><mi>B</mi></mrow></munder><msup><mrow><mo>(</mo><msub><mi>y</mi><mrow><mi>s</mi><mo>,</mo><mi>d</mi></mrow></msub><mo>−</mo><msub><mover><mi>y</mi><mo>^</mo></mover><mrow><mi>s</mi><mo>,</mo><mi>d</mi></mrow></msub><mo>)</mo></mrow><mn>2</mn></msup></mrow></msqrt><mtext> en SB 2012</mtext></mrow></math>'

# ---------- tablas formateadas ----------
wm_t = wm[['A', 'B', 'WMAE promedio', 'Mejora vs promedio histórico (%)', 'MAE feriados (corte B)', 'MAE normales (prom.)']].rename(columns={'A': 'WMAE corte A', 'B': 'WMAE corte B'})
fer_t = fer.set_index('Fecha')
gb1_t = gb1.head(6).set_index('k'); gb2_t = gb2.head(5).reset_index(drop=True); glg_t = glg.reset_index(drop=True)
abl_t = abl[['WMAE_A', 'WMAE_B', 'WMAE_prom', 'Δ vs completo', 'WMAE_prom_ensamble', 'Δ ensamble vs completo']]
imp_t = imp[['gain_%']].head(12); imp_t.index.name = 'Variable'
perm_t = perm.rename(columns={'A': 'Corte A', 'B': 'Corte B', 'promedio': 'Promedio'}); perm_t.index.name = 'Grupo permutado'
pvn_t = (pvn[['venta_real', 'efecto_promos', 'alza_vs_semana_tipica']] / 1e6).assign(**{'efecto_promos_%': pvn['efecto_promos_%']}).rename(columns={'venta_real': 'Venta real (MM)', 'efecto_promos': 'Aporte promos (MM)', 'alza_vs_semana_tipica': 'Alza vs semana típica (MM)', 'efecto_promos_%': 'Aporte promos (%)'})
sbv = sb.sort_values('venta_SB_media', ascending=False).head(8)[['venta_SB_media', 'venta_vecinas_media', 'alza_media_pct', 'alza_min_pct', 'participacion_SB_%']]
sba = sb[(sb.venta_vecinas_media > 20000) & (sb.anios == 3)].sort_values('alza_abs_media', ascending=False).head(6)[['venta_SB_media', 'venta_vecinas_media', 'alza_abs_media', 'alza_media_pct', 'alza_min_pct']]
plan_t = plan[['pronostico_SB2013', 'error_modelo_SB2012', 'stock_seguridad_95%', 'stock_objetivo_semana_SB', 'stock_post_evento (sem +1)', 'criterio']]
tie_t = tie[(tie.z_crecimiento.abs() > 2) | tie.atipica_en_su_tipo | tie.index.isin([33, 36])][['Tipo', 'Tamaño', 'venta_media_semanal', 'crec_2011_vs_2010_pct', 'z_crecimiento']]
dep_t = dep.sort_values('pico_sobre_mediana', ascending=False).head(8)[['venta_media_semanal_cadena', 'pico_sobre_mediana', 'semana_pico', 'evento_semana_pico', 'n_tiendas', 'pct_obs_negativas']]

CSS_PYG = HtmlFormatter(style='friendly').get_style_defs('.nr-code')
def sec(id_, titulo, cuerpo):
    return f'<section id="{id_}"><h2>{titulo}</h2>\n{cuerpo}\n</section>\n'

import html
# ---------- helpers de anotación y estructura ----------
def anotar(code, notas):
    """Agrega comentarios explicativos (solo para la página) al final de las líneas que contienen el fragmento."""
    lines = code.split('\n')
    for frag, com in notas.items():
        hit = [i for i, l in enumerate(lines) if frag in l]
        assert hit, 'fragmento no encontrado: ' + frag
        i = hit[0]
        lines[i] = lines[i].rstrip() + '   # ' + com
    return '\n'.join(lines)
def fna(name, notas, titulo=None):
    return py(anotar(FUN[name], notas), titulo or ('Código: ' + name + '()  (comentarios agregados para esta página)'))
def figa(name, notas):
    return py(anotar(FUN2[name], notas) , 'Código del gráfico: ' + name + '()  [figuras_pagina.py; comentarios agregados para esta página]')
def tra(ini, fin, notas, titulo):
    return py(anotar(tramo(ini, fin), notas), titulo)
def preg(id_, titulo, a, b, c, d, e, f, g_, h):
    return (f'<h3 id="{id_}">{titulo}</h3><div class="nr-q">'
            f'<h4>a) Qué pide el enunciado, en simple</h4>{a}'
            f'<h4>b) Por qué importa para el negocio</h4>{b}'
            f'<h4>c) Cómo lo resolví, paso a paso</h4>{c}'
            f'<h4>d) La fórmula, símbolo por símbolo, con un ejemplo a mano</h4>{d}'
            f'<h4>e) El código Python (con comentarios en lo importante)</h4>{e}'
            f'<h4>f) El gráfico: qué mirar</h4>{f}'
            f'<h4>g) La respuesta</h4>{g_}'
            f'<h4>h) Qué significa y qué decisión tomar</h4>{h}</div>')
def ej_(t):  # ejemplo inventado
    return f'<p class="nr-ej"><b>Ejemplo inventado</b> (solo para entender la cuenta): {t}</p>'

# ---------- números de apoyo ----------
mu_g, sd_g = tie.crec_2011_vs_2010_pct.mean(), tie.crec_2011_vs_2010_pct.std()
z35 = tie.loc[35, 'z_crecimiento']; g35 = tie.loc[35, 'crec_2011_vs_2010_pct']
vm, vmed = v.mean(), v.median()
b_ = wm.loc[E]
w_sd = abl.loc['Sin Desempleo ni Precio_Combustible']
sem_n = TS['Normal']; sem_t = TS['Thanksgiving']
alza_tg = 100 * (sem_t['total'] / sem_n['total'] - 1)
pre = TS['Previa a Navidad (no marcada)']; nav = TS['Navidad (marcada)']
ven_ctx = sbv.index.tolist()
pl72 = plan.loc[72]

GLOS = [
 ('serie', 'serie de tiempo|series de tiempo', 'Serie de tiempo', 'Una lista de valores ordenados por fecha. Aquí, las ventas semanales de un departamento de una tienda: una serie por cada par tienda-departamento (hay 3.313).'),
 ('pronostico', 'pronóstico|pronósticos|pronosticar|pronostica|pronosticamos|pronosticas', 'Pronóstico', 'Una estimación de cuánto se va a vender en semanas que todavía no ocurren. No es adivinar: se calcula con lo que pasó antes.'),
 ('train', 'train|entrenamiento|entrenar|entrena', 'Train, entrenamiento', 'El archivo con las ventas pasadas (con respuesta conocida). Con él el modelo «aprende» patrones. Entrenar = ajustar el modelo a esos datos.'),
 ('test', 'test', 'Test', 'El archivo con las semanas que hay que pronosticar (mayo a octubre de 2012). No trae las ventas reales, así que su error no se puede calcular con estos archivos.'),
 ('validacion', 'validación temporal|validación', 'Validación temporal', 'Probar un modelo «como si» estuviéramos en el pasado: entrenar solo con datos hasta una fecha, pronosticar lo que sigue y comparar con lo que de verdad se vendió. Nunca se mezclan fechas al azar, porque eso dejaría al modelo ver el futuro.'),
 ('corte', 'corte|cortes|origen', 'Corte u origen', 'La fecha hasta la que el modelo puede mirar. Todo lo posterior a esa fecha se esconde para evaluar. Usamos tres: A, B y C.'),
 ('horizonte', 'horizonte', 'Horizonte de 26 semanas', 'Qué tan hacia adelante hay que pronosticar: medio año (26 viernes) desde el último dato conocido. Pronosticar más lejos es más difícil.'),
 ('mae', 'MAE', 'MAE (error absoluto medio)', 'El promedio de cuánto nos equivocamos, en dólares, sin importar si fue por arriba o por abajo. MAE de 1.000 = en promedio erramos por $1.000 en cada fila.'),
 ('wmae', 'WMAE', 'WMAE (error absoluto medio ponderado)', 'Igual que el MAE, pero las filas de semanas feriado cuentan 5 veces más (peso 5) que las normales (peso 1), porque el negocio prioriza acertar en esas semanas. Es la nota oficial del enunciado.'),
 ('peso', 'peso|pesos|ponderado|ponderada', 'Peso', 'Cuánto cuenta cada fila al calcular el error. Fila normal: peso 1. Fila de feriado: peso 5.'),
 ('naive', 'naive estacional|baseline|naive', 'Baseline o naive estacional', 'La regla más simple posible: pronosticar lo que se vendió el mismo viernes del año anterior (52 semanas atrás). Sirve de vara: un modelo complejo tiene que superarla para justificarse.'),
 ('svd', 'SVD', 'SVD', 'Una técnica matemática que «limpia» una tabla quedándose con sus patrones principales y descartando el ruido. Aquí limpia las ventas de un departamento en las 45 tiendas, y el parámetro k dice cuántos patrones se conservan.'),
 ('nivel', 'ajuste de nivel', 'Ajuste de nivel', 'Corregir el pronóstico según cómo viene el año: si en las últimas 8 semanas se vendió 10% más que en las mismas 8 semanas del año pasado, se sube el pronóstico (en parte, según el parámetro α).'),
 ('prophet', 'Prophet', 'Prophet', 'Un modelo de series de tiempo (de Facebook/Meta) que suma una tendencia, un patrón anual y el efecto de feriados.'),
 ('lightgbm', 'LightGBM', 'LightGBM', 'Un modelo de «árboles de decisión»: cientos de pequeños árboles de preguntas sí/no («¿es diciembre?, ¿es el depto 72?…»), donde cada uno corrige los errores de los anteriores.'),
 ('hiper', 'hiperparámetros|hiperparámetro', 'Hiperparámetros', 'Las perillas de un modelo que se fijan antes de entrenar (por ejemplo cuántos árboles o qué tan rápido aprende). Se prueban varias combinaciones y se queda la que da menor error de validación.'),
 ('ensamble', 'ensamble', 'Ensamble', 'Combinar dos modelos con un promedio ponderado. Si se equivocan en lugares distintos, el promedio se equivoca menos que cada uno.'),
 ('ablacion', 'ablación|ablaciones', 'Ablación', 'Quitar una variable (o un grupo) y volver a entrenar para ver si el error empeora. Si no empeora, esa variable no estaba ayudando.'),
 ('contrafactual', 'contrafactual', 'Contrafactual', 'Una pregunta «¿qué habría pasado si…?»: aquí, el mismo modelo con las promociones puestas en cero, para ver cuánto aportaban.'),
 ('semilla', 'semilla', 'Semilla', 'El número que fija el azar interno de un modelo. Cambiarla da resultados levemente distintos aunque los datos sean los mismos.'),
 ('ruido', 'ruido', 'Ruido', 'La variación que no significa nada, solo azar. Si una diferencia es del tamaño del ruido (por ejemplo, lo que cambia el resultado al cambiar la semilla), no se puede considerar un efecto real.'),
 ('asimetria', 'asimetría', 'Asimetría', 'Cuánto se «estira» una distribución hacia un lado. Asimetría positiva alta = muchas ventas chicas y pocas ventas gigantes.'),
 ('media', 'media|promedio', 'Media y mediana', 'La media es el promedio (suma ÷ cantidad) y se deja arrastrar por valores extremos. La mediana es el valor del medio al ordenar los datos y casi no se mueve por extremos.'),
 ('atipico', 'atípico|atípicos|atípica|atípicas', 'Atípico', 'Un dato (o una tienda, o un departamento) que se comporta muy distinto al resto. No significa que sea un error.'),
 ('imputacion', 'imputación|imputar|imputo|imputado|imputamos', 'Imputación', 'Rellenar datos que faltan con un valor decidido, en vez de dejarlos vacíos.'),
 ('flag', 'indicador|flag', 'Indicador (flag)', 'Una columna de 1 y 0 que avisa si algo ocurrió. Ejemplo: Promo_1_activa vale 1 si había dato de la promoción y 0 si no.'),
 ('join', 'merge|join|unir|unión|uniones', 'Unir tablas (merge o join)', 'Pegar dos tablas usando una clave en común (por ejemplo tienda + fecha) para que cada fila reciba las columnas de la otra tabla.'),
 ('sigma', 'desviación estándar', 'Desviación estándar (σ)', 'Una medida de cuánto se alejan normalmente los datos de su promedio. Con σ chica, los datos son parecidos; con σ grande, son muy variables. Se escribe con la letra griega σ (sigma).'),
 ('zscore', 'z-score', 'Z-score', 'Cuántas desviaciones estándar se aleja un valor del promedio. Un z de −3,5 es muy raro: está 3,5 σ por debajo.'),
 ('iqr', 'IQR|rango intercuartílico', 'IQR', 'El ancho de la «caja» que contiene la mitad central de los datos (del percentil 25 al 75). La regla 1,5·IQR marca como atípico lo que cae muy fuera de esa caja.'),
 ('nivelserv', 'nivel de servicio', 'Nivel de servicio', 'La probabilidad que nos fijamos de tener stock suficiente. 95% significa aceptar quedarnos cortos solo 1 vez de cada 20.'),
 ('k1645', '1,645', 'El número 1,645', 'En una curva normal, el 95% de los casos queda por debajo de «promedio + 1,645 σ». Por eso se usa para llegar a 95% de nivel de servicio.'),
 ('stockseg', 'stock de seguridad|stock objetivo', 'Stock de seguridad', 'Mercadería extra por sobre lo pronosticado para cubrir que el pronóstico se puede equivocar.'),
 ('quiebre', 'quiebres de stock|quiebre de stock|quiebres', 'Quiebre de stock', 'Quedarse sin producto: se pierden ventas.'),
 ('feature', 'variables|variable|features', 'Variable (feature)', 'Una columna de datos que el modelo puede usar para pronosticar: mes, tienda, temperatura, promoción, etc.'),
 ('importancia', 'importancia de variables|importancia', 'Importancia de variables', 'Una medida de cuánto usa el modelo cada variable. Hay varias formas de medirla (gain y permutación); por eso se contrastan con la ablación.'),
 ('permutacion', 'permutación|permutar|desordenar|desordena', 'Permutación', 'Desordenar al azar los valores de una variable y ver cuánto sube el error. Si sube poco, el modelo no dependía de ella.'),
 ('sobreajuste', 'sobreajuste|optimista|optimismo', 'Sobreajuste u optimismo', 'Cuando un modelo o una elección se ajusta tanto a los datos de prueba que su resultado se ve mejor de lo que será en el futuro real.'),
 ('escalalog', 'escala logarítmica|escala log', 'Escala logarítmica', 'Un eje donde cada marca vale 10 veces la anterior ($10, $100, $1 mil…). Permite ver juntas ventas chicas y gigantes.'),
 ('peak', 'peak|pico|picos', 'Peak o pico', 'Una semana en que la venta sube mucho respecto de las demás.'),
]

GLOS += [
 ('estacionalidad', 'estacionalidad|estacional|estacionales', 'Estacionalidad', 'Un patrón que se repite en las mismas épocas del año: por ejemplo, vender más en diciembre cada año.'),
 ('exogenas', 'variables exógenas|exógenas|exógena|contexto', 'Variables exógenas', 'Datos del entorno que no controla la tienda: temperatura, precio del combustible, IPC (inflación), desempleo y promociones.'),
 ('interanual', 'interanual', 'Interanual', 'Comparar un periodo con el mismo periodo del año anterior (por ejemplo, 2011 contra 2010).'),
 ('l1', 'pérdida L1|L1', 'Pérdida L1', 'La regla con que el modelo mide su error mientras aprende: el valor absoluto de cada error (sin elevarlo al cuadrado). Es la misma lógica del MAE y del WMAE.'),
 ('gain', 'gain', 'Gain', 'Una medida de importancia: cuánto redujo el error cada variable al ser usada en los árboles. Puede ser engañosa, por eso se contrasta con la permutación.'),
 ('arbol', 'árboles|árbol|hojas', 'Árbol de decisión y hojas', 'Un diagrama de preguntas sí/no que termina en una «hoja» con un valor pronosticado. Más hojas = reglas más finas.'),
 ('histograma', 'histograma', 'Histograma', 'Un gráfico de barras que muestra cuántos datos caen en cada rango de valores.'),
 ('percentil', 'percentiles|percentil|cuartil', 'Percentil', 'El valor bajo el cual queda cierto porcentaje de los datos: el percentil 25 deja el 25% de los datos por debajo.'),
 ('tendencia', 'tendencia', 'Tendencia', 'La dirección general de largo plazo de una serie: si en promedio sube, baja o se mantiene.'),
 ('tipotienda', 'tipo de tienda|tiendas tipo B|tipo B|tipo A|tipo C|tiendas B', 'Tipo de tienda (A, B, C)', 'Una clasificación de las 45 tiendas que viene en el archivo de tiendas. Por tamaño, las A suelen ser las más grandes y las C las más chicas, pero hay excepciones (ver 1.2).'),
 ('escalaserie', 'escala de la serie|escala de cada serie|escala de esa serie', 'Escala de una serie', 'El tamaño típico de las ventas de un departamento en una tienda (su promedio de ventas absolutas). Dividir por ella hace comparables series de tamaños muy distintos.'),
 ('filtracion', 'filtración del futuro|filtración', 'Filtración del futuro', 'Error de método: que el modelo vea, sin querer, información que en la práctica todavía no existiría. Hace que la prueba se vea mejor de lo que será la realidad.'),
]
GLOS.sort(key=lambda g: g[2].lower().replace('á','a').replace('é','e').replace('í','i').replace('ó','o').replace('ú','u'))

partes = []
partes.append(sec('como-leer', 'Cómo leer esta página', f'''
<p>Esta página resuelve la Tarea 2 de Analítica de Datos para una cadena de tiendas ficticia, <b>NorthRetail</b>. Está escrita para alguien que <b>no sabe estadística ni machine learning</b>: cada palabra técnica se explica en el <a href="#glosario">glosario</a> y la primera vez que aparece en el texto es un enlace (pasa el mouse por encima y ves la definición).</p>
<ul>
<li><b>Una «fila»</b> es la venta de <b>un departamento de una tienda en una semana</b>. Las semanas terminan en viernes. Hay {n(TOT["n_train"],0)} filas con ventas conocidas (el pasado) y {n(TOT["n_test"],0)} filas por pronosticar (el futuro).</li>
<li><b>Unidades:</b> las ventas están en dólares ($). <b>MM</b> significa «millones de dólares». Cuando un porcentaje se compara con algo, se dice con qué.</li>
<li><b>Cada pregunta del enunciado</b> sigue siempre el mismo orden: (a) qué pide, (b) por qué importa, (c) cómo lo resolví, (d) la fórmula con un ejemplo, (e) el código, (f) el gráfico y qué mirar, (g) la respuesta y (h) qué decisión tomar.</li>
<li><b>«Ejemplo inventado»</b> = números chicos que puse yo para que puedas hacer la cuenta a mano. <b>Todo lo demás</b> (tablas, gráficos, cifras del texto) sale de la ejecución completa del notebook <code>Tarea2_NorthRetail.ipynb</code>.</li>
<li><b>El código</b> es el que se ejecutó. En la página le agregué comentarios (después de un <code>#</code>) para explicar las líneas importantes; esos comentarios no cambian lo que hace.</li>
</ul>'''))

partes.append(sec('resumen', 'Resumen ejecutivo (en simple)', f'''
<div class="nr-steps"><div><b>Mejor modelo</b><br>Ensamble 0,3·LightGBM + 0,7·B1</div><div><b>Error (WMAE) de validación</b><br>${n(b_["WMAE promedio"],0)} por fila (promedio de 2 cortes)</div><div><b>Práctica actual</b><br>${n(wm.loc["Ref. 0 · Promedio histórico","WMAE promedio"],0)} por fila</div><div><b>Mejora</b><br>−{n(b_["Mejora vs promedio histórico (%)"])}% de error</div></div>
<ul>
<li><b>Qué hice:</b> armé un modelo que pronostica las ventas semanales de cada departamento de cada tienda para las próximas 26 semanas, y lo probé «como si» estuviera en el pasado, escondiéndole el futuro.</li>
<li><b>Cómo le fue:</b> hoy la empresa pronostica con promedios históricos y se equivoca en promedio ${n(wm.loc["Ref. 0 · Promedio histórico","WMAE promedio"],0)} por fila. Mi ensamble se equivoca ${n(b_["WMAE promedio"],0)}: <b>casi la mitad</b> (−{n(b_["Mejora vs promedio histórico (%)"])}%). Los errores se miden en dólares por fila, contando 5 veces las semanas de feriado.</li>
<li><b>Qué mueve las ventas:</b> el calendario. Thanksgiving vende +{n(alza_tg,0)}% sobre una semana normal. Y la semana <b>previa</b> a Navidad (que el archivo <b>no</b> marca como feriado) es la más fuerte del año; la que sí está marcada como «Navidad» vende menos.</li>
<li><b>Desempleo y precio del combustible:</b> no ayudan a pronosticar. Si se quitan, el error no empeora.</li>
<li><b>Promociones:</b> ayudan un poco (≈{n(pvn["efecto_promos_%"].mean())}% de la venta semanal), pero son casi invisibles frente a la Navidad: la semana previa vende {n(pn.alza_vs_semana_tipica/1e6,1)} MM más que una semana típica y las promociones explican solo {n(pn.efecto_promos/1e6,2)} MM.</li>
<li><b>Super Bowl, tiendas tipo B:</b> hay que reforzar stock en los departamentos 72, 38, 40, 2, 95 y 92 (los que más venden) y vigilar el 72, el 1 y el 67 (los que más suben). Para cada uno hay un stock objetivo y un nivel al que volver la semana siguiente.</li>
<li><b>Bonus:</b> entregué <code>submission.csv</code> con las {n(len(sub),0)} predicciones pedidas.</li>
</ul>'''))

gl_html = ''.join(f'<div id="g-{k}" class="gl-item"><dt>{t}</dt><dd>{d}</dd></div>' for k, _, t, d in GLOS)
partes.append('<!--GL--><section id="glosario"><h2>Glosario: las palabras técnicas, en simple</h2><p class="muted">Si un término te suena raro, vuelve aquí. En el resto de la página, la primera vez que aparece cada uno es un enlace con su definición.</p><dl class="nr-gl">' + gl_html + '</dl></section><!--/GL-->\n')

partes.append(sec('wmae', 'La métrica oficial: WMAE', f'''
<p><strong>Qué mide, en una frase.</strong> Cuántos dólares nos equivocamos en promedio por fila, haciendo que una semana de feriado cuente 5 veces más que una normal. Es la «nota» del enunciado: menor es mejor.</p>
<p><strong>Por qué existe.</strong> El negocio pierde más plata si falla en Super Bowl, Labor Day, Thanksgiving o fin de año que en una semana corriente. El peso 5 obliga al modelo a esforzarse más en esas fechas.</p>
{MATH_WMAE}
<p><b>Cada símbolo:</b> <i>n</i> = número de filas evaluadas. <i>i</i> = una fila cualquiera (de 1 a <i>n</i>). <i>y<sub>i</sub></i> = lo que realmente se vendió en esa fila. <i>ŷ<sub>i</sub></i> (se lee «y sombrero») = lo que pronosticamos. |<i>y<sub>i</sub></i> − <i>ŷ<sub>i</sub></i>| = el error de esa fila, en dólares, sin signo. <i>w<sub>i</sub></i> = el peso: 5 si la semana es feriado (<code>Es_Feriado = True</code>) y 1 si no. ∑ significa «sumar todas las filas». En palabras: <b>(suma de errores × peso) ÷ (suma de pesos)</b>.</p>
<h3>Ejemplo numérico paso a paso</h3>
{tabla(ejt, 'Ejemplo inventado con 4 filas (no son datos de NorthRetail). Las dos últimas semanas son feriado, por eso su peso es 5.', {'Peso w': 0, 'Real y': 0, 'Pronóstico ŷ': 0, '|y−ŷ|': 0, 'w·|y−ŷ|': 0})}
<ol><li>Error de cada fila: |21.500 − 20.000| = 1.500; 2.600; 2.600; 800.</li><li>Multiplicar por el peso: 1.500·1 + 2.600·1 + 2.600·5 + 800·5 = <b>{n(ej["w·|y−ŷ|"].sum(),0)}</b>.</li><li>Sumar los pesos: 1 + 1 + 5 + 5 = <b>12</b>.</li><li>Dividir: {n(ej["w·|y−ŷ|"].sum(),0)} ÷ 12 = <b>{n(ej_w,2)}</b> dólares.</li></ol>
<p>Sin pesos, el MAE sería {n(ej_m,2)}. El WMAE es mayor porque el error de 2.600 cayó en una semana de feriado y pesó 5 veces.</p>
<h3>Por qué los feriados pesan tanto: con datos reales</h3>
<p>Separando las filas en feriado (<i>F</i>) y normales (<i>N</i>), el WMAE es un promedio de los dos errores medios, ponderado por 5·<i>n<sub>F</sub></i> y <i>n<sub>N</sub></i>:</p>
{MATH_DESC}
<p>En el corte B, con el mejor modelo: <i>n<sub>F</sub></i> = {n(nf,0)} filas de feriado y <i>n<sub>N</sub></i> = {n(nn,0)} normales. El error medio en feriados fue ${n(mfB)} y en normales ≈${n(mnB)} (este último se despeja de la fórmula). Las filas de feriado son solo el {n(100*nf/(nf+nn))}% de las filas, pero valen el <b>{n(100*5*nf/(5*nf+nn))}%</b> del denominador, y el WMAE queda en <b>${n(wB)}</b>.</p>
<div class="nr-lab" id="nr-calcula"><h3>Calculadora de WMAE: cámbiale los números</h3><div class="nr-controls">
<label>Filas normales <input id="c-nn" type="number" min="0" value="{nn}"></label><label>Error medio normales ($) <input id="c-mn" type="number" min="0" value="{round(mnB,1)}"></label>
<label>Filas feriado <input id="c-nf" type="number" min="0" value="{nf}"></label><label>Error medio feriados ($) <input id="c-mf" type="number" min="0" value="{round(mfB,1)}"></label></div>
<p>WMAE = <output id="c-out"></output> $ · MAE simple (sin pesos) = <output id="c-out2"></output> $</p></div>
<h3>Otras métricas, y por qué no se usan</h3>
{MATH_MAE}
<p>El <b>MAE</b> es lo mismo sin pesos (<i>w<sub>i</sub></i> = 1 para todas); lo uso para mirar por separado feriados y normales. <b>No uso el error porcentual (MAPE)</b> porque hay {n(int((v<0).sum()),0)} ventas negativas y {n(int((v==0).sum()),0)} ceros: dividir por cero o por un negativo no tiene sentido. Tampoco uso el error al cuadrado, porque la métrica oficial es absoluta: entreno los modelos con pérdida absoluta ponderada para optimizar exactamente lo que se evalúa.</p>
{py(anotar(FUN["wmae"], {"w = np.where": "peso 5 si es feriado, 1 si no", "return float": "(suma de peso × error absoluto) ÷ (suma de pesos)"}), "Código: wmae() — la métrica, tal como se usa en todo el notebook")}'''))

P1 = []
# ---------------- 1.1 ----------------
P1.append(preg('p11', '1.1 Consolidado (2 pts): ¿cómo junto los datos sin multiplicar ventas?',
a=f'''<p>Hay cuatro archivos sueltos: las ventas pasadas (<code>train.csv</code>), las semanas por pronosticar (<code>test.csv</code>), el contexto de cada tienda y semana (<code>variables_exogenas.csv</code>: temperatura, combustible, promociones, IPC, desempleo) y la ficha de cada tienda (<code>info_tiendas.csv</code>: tipo y tamaño). El enunciado pide <b>unirlos en una sola tabla</b> y guardarla como <code>consolidated_dataset.csv</code>.</p>''',
b=f'''<p>Unir tablas es la operación donde más fácil se arruinan los datos sin darse cuenta. Si se une con la clave equivocada, cada venta se copia muchas veces: el total se infla, los modelos aprenden de ventas que no existen y todo lo que viene después (errores, stock, decisiones) sale mal sin que nada avise.</p>''',
c=f'''<ol><li><b>Apilar</b> las ventas pasadas y las semanas por pronosticar en una sola lista (una columna <code>Conjunto</code> dice cuál es cuál). En las filas de test, la venta queda vacía porque es justo lo que hay que predecir.</li>
<li><b>Pegar el contexto</b> con la clave <b>tienda + fecha</b> (el clima de la tienda 3 en esa semana no sirve para la tienda 7).</li>
<li><b>Pegar la ficha</b> de la tienda con la clave <b>tienda</b>.</li>
<li><b>Rellenar</b> las promociones vacías con 0 (se explica en 1.3) y agregar columnas de calendario (semana del año, días que faltan para Navidad, etc.).</li>
<li><b>Comprobar</b> después de cada paso: mismo número de filas y misma venta total.</li></ol>''',
d=f'''<p>Al unir, cada fila de la tabla de la izquierda se repite tantas veces como filas de la derecha le correspondan:</p>
<math display="block"><mrow><mtext>filas después de unir</mtext><mo>=</mo><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msub><mi>m</mi><mi>i</mi></msub></mrow></math>
<p><b>Símbolos:</b> <i>n</i> = filas de la tabla de la izquierda (las ventas); <i>m<sub>i</sub></i> = cuántas filas de la otra tabla coinciden con la fila <i>i</i>. Si la clave identifica una sola fila en la otra tabla, <i>m<sub>i</sub></i> = 1 para todas y nada se multiplica.</p>
{ej_("tienes 3 ventas de la tienda 1 (3 viernes). El contexto trae 1 fila por tienda y viernes. Uniendo por <b>tienda + fecha</b>: <i>m</i> = 1, 1, 1 → 1 + 1 + 1 = <b>3 filas</b>. Si unes solo por <b>fecha</b> y cada fecha aparece en 45 tiendas del contexto: <i>m</i> = 45, 45, 45 → <b>135 filas</b>, cada venta repetida 45 veces.")}
<p>Con los datos reales: unir train solo por fecha da <b>{n(CIF["union_solo_fecha_filas"],0)}</b> filas en vez de {n(TOT["n_train"],0)} (exactamente 45 veces más).</p>''',
e=fna("construir_maestro", {"base = pd.concat": "paso 1: apilar train y test en una sola lista", "e = exo.drop": "el contexto trae su propio Es_Feriado; se descarta para no duplicarlo", "e[p + '_activa']": "indicador: 1 si había dato de la promoción, 0 si no", "e[p] = e[p].fillna": "paso 4: promoción vacía = «no hubo campaña» = 0", "df = base.merge(e": "pasos 2 y 3: unir por tienda+fecha y luego por tienda (how='left' = no se pierde ninguna venta)", "df['Evento']": "nombre del feriado de esa semana (o 'Normal')", "df['Dias_a_Navidad']": "días que faltan para el 25 de diciembre"}, "Código: construir_maestro() — arma la tabla maestra") + figa("fig_1_1_uniones", {"paso2 = ": "unir contexto por tienda + fecha", "paso3 = ": "unir ficha de la tienda por tienda", "mal = train.merge": "el error típico: unir solo por Fecha (se usa solo para mostrar el daño)", "ventas = {": "venta total de train después de cada paso"}),
f=f'''<figure class="nr-chart"><h3>Filas y venta total antes y después de cada unión</h3>{img("p_1_1_uniones.png", "Filas y venta total en cada paso de la unión", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) el número de filas queda en {n(TOT["n_total"],0)} después de cada unión; (centro) la venta total de train es idéntica en los cuatro pasos (${n(CIF["union_ventas"]["train original"],2)}); (derecha) la barra roja muestra lo que habría pasado uniendo solo por fecha. La tabla de contexto no tiene claves repetidas ({CIF["claves_dup_exo"]} duplicados).</small></figcaption></figure>''',
g_=f'''<p>Se unen las tablas con las claves <b>tienda + fecha</b> (contexto) y <b>tienda</b> (ficha), siempre conservando todas las filas de ventas. Resultado: <code>consolidated_dataset.csv</code> con <b>{n(TOT["n_total"],0)} filas</b> ({n(TOT["n_train"],0)} de train y {n(TOT["n_test"],0)} de test). No hay filas perdidas ni repetidas, y la venta total de train no cambia: ${n(CIF["union_ventas"]["train original"],2)}.</p>''',
h=f'''<p>Se puede confiar en la tabla maestra: cada venta aparece una sola vez. Regla práctica para cualquier proyecto: <b>después de cada unión, comparar filas y venta total</b>. Nota: son filas, no semanas; el histórico tiene 117 viernes y el test 26.</p>'''))

# ---------------- 1.2 ----------------
P1.append(preg('p12', '1.2 Distribución y atípicos (3 pts): ¿una venta rara es un error?',
a=f'''<p>Mirar cómo se reparten las ventas semanales y decir si hay tiendas o departamentos que se comportan de manera muy distinta al resto («atípicos»), explicándolo en el notebook.</p>''',
b=f'''<p>Lo que hagas con los datos raros cambia el modelo. Si borras un pico que en realidad se repite cada año, le quitas justo lo que tiene que aprender (por ejemplo, el Black Friday). Si dejas un error de digitación, lo confundes. Por eso hay que <b>distinguir un pico real de un dato sospechoso</b>.</p>''',
c=f'''<ol><li><b>Mirar la forma</b> de las ventas con un histograma (en escala logarítmica, para ver juntas ventas chicas y gigantes).</li>
<li><b>Tiendas:</b> medir cuánto creció cada una de 2010 a 2011 y qué tan lejos queda del promedio (z-score); además ver si su venta media cae fuera de lo normal para su tipo (regla 1,5·IQR).</li>
<li><b>Departamentos:</b> comparar su semana más alta con su semana típica (pico ÷ mediana), cuántas semanas tienen ventas negativas y en cuántas tiendas existen.</li>
<li><b>Decidir caso a caso:</b> un pico que se repite en la misma fecha comercial se conserva; una serie corta, con ceros y negativos, se marca para revisar la fuente.</li></ol>''',
d=f'''{MATH_Z}
<p><b>Símbolos:</b> <i>g<sub>j</sub></i> = crecimiento de la tienda <i>j</i> (en %), comparando las mismas 39 semanas de 2011 contra las de 2010 (<i>V</i> = venta total de esas semanas). <i>ḡ</i> = el crecimiento promedio de las 45 tiendas. <i>s<sub>g</sub></i> = la desviación estándar de esos crecimientos (qué tanto suelen alejarse del promedio). <i>z<sub>j</sub></i> = cuántas desviaciones se aleja la tienda <i>j</i> del promedio; si |<i>z</i>| &gt; 2 la llamo atípica. <i>Q</i><sub>1</sub> y <i>Q</i><sub>3</sub> = los percentiles 25 y 75 (valores bajo los que queda el 25% y el 75% de las tiendas); IQR = <i>Q</i><sub>3</sub> − <i>Q</i><sub>1</sub>.</p>
{ej_("ventas semanales de 4 filas: 1, 2, 3 y 100 mil. La <b>media</b> es (1+2+3+100)÷4 = 26,5 mil y la <b>mediana</b> (el valor del medio, promediando 2 y 3) es 2,5 mil. Un solo dato gigante arrastra a la media; por eso comparo ambas.")}
<p><b>Con datos reales, tienda 35:</b> creció {n(g35,1)}% (el promedio de las tiendas fue {n(mu_g,1)}% y la desviación estándar {n(sd_g,1)} puntos). Entonces <i>z</i> = ({n(g35,1)} − ({n(mu_g,1)})) ÷ {n(sd_g,1)} = <b>{n(z35,2)}</b>: está {n(abs(z35),1)} desviaciones por debajo del promedio, muy raro.</p>''',
e=tra("# --- Tiendas: tamaño de venta", "print('Tiendas con crecimiento", {"st_sem = ": "venta total de cada tienda en cada semana", "v10 = ": "venta de la tienda en 39 semanas de 2010", "v11 = ": "las mismas 39 semanas de 2011", "z = (tiendas_res": "z-score: (crecimiento − promedio) ÷ desviación estándar", "q = tiendas_res.groupby": "percentiles 25 y 75 de cada tipo de tienda", "tiendas_res['atipica_en_su_tipo']": "True si queda fuera de [Q1 − 1,5·IQR, Q3 + 1,5·IQR]"}, "Código: tiendas atípicas (notebook)") + figa("fig_1_2_atipicos", {"st = tr.groupby": "venta media por fila de cada tienda, con su tipo y tamaño", "neg = tr[": "departamentos con más ventas negativas (devoluciones)", "ax[0].hist(np.log10": "histograma de las ventas en escala logarítmica (base 10)"}),
f=f'''<figure class="nr-chart"><h3>Distribución en escala log, tiendas atípicas y devoluciones</h3>{img("p_1_2_atipicos.png", "Histograma log, tiendas y negativas", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) en escala logarítmica la distribución se ve casi simétrica: la cola de ventas gigantes es real; la línea roja punteada es la mediana. (centro) cada punto es una tienda: la <b>10</b> (tipo B) vende como una tipo A, y la <b>33</b> y la <b>36</b> son tipo A pero con tamaño de tipo C (anotada también la 35, la que más cae). (derecha) los departamentos 47, 18 y 54 tienen más ventas negativas.</small></figcaption></figure>
<figure class="nr-chart"><h3>Un pico que se repite vs una serie sospechosa</h3>{img("p_1_2_picos.png", "Pico real y serie sospechosa", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) los dos puntos rojos son los Thanksgiving de 2010 y 2011 (${n(CIF["t10d72_top"][0][1],0)} y ${n(CIF["t10d72_top"][1][1],0)}), contra una mediana de ${n(CIF["t10d72_mediana"],0)}: el pico se repite en la misma fecha, no es un error. (derecha) la tienda 12, depto 47, tiene solo {CIF["t12d47_n"]} semanas con datos, {CIF["t12d47_neg"]} negativas y {CIF["t12d47_cero"]} cero: ahí hay que revisar la fuente.</small></figcaption></figure>
{tabla(tie_t, 'Tiendas atípicas: crecimiento extremo (|z| > 2), fuera de su tipo o tipo A con tamaño de tipo C. Venta media semanal en $.', {'Tamaño': 0, 'venta_media_semanal': 0, 'crec_2011_vs_2010_pct': 1, 'z_crecimiento': 2})}
{tabla(dep_t, 'Departamentos más estacionales: pico_sobre_mediana = su mejor semana ÷ su semana mediana (veces).', {'venta_media_semanal_cadena': 0, 'pico_sobre_mediana': 1, 'n_tiendas': 0, 'pct_obs_negativas': 1})}''',
g_=f'''<p><b>Una venta rara no es necesariamente un error.</b> Las ventas son muy asimétricas (asimetría {n(v.skew(),2)}): media ${n(vm,0)} contra mediana ${n(vmed,0)} y un máximo de ${n(v.max(),0)}. Hay {n(CIF["negativas"],0)} ventas negativas (0,3%, probablemente devoluciones) y {CIF["ceros"]} ceros. Entre los atípicos hay <b>tiendas</b> (la 10, la 33, la 36 y la 35, que cae {n(abs(g35),0)}% interanual) y <b>departamentos</b> (el 99 y el 77 se disparan en Thanksgiving respecto de su semana típica; el 47 tiene venta media negativa; el 65 existe en una sola tienda).</p>''',
h=f'''<p><b>No se eliminan datos raros</b>: forman parte de lo que se evalúa. Los picos repetidos en una misma fecha comercial se conservan y se le enseñan al modelo con variables de calendario. Lo que sí hay que hacer es <b>revisar con quien maneja los datos</b> el depto 47 (¿devoluciones o error de registro?), la clasificación de las tiendas 10, 33 y 36, y por qué cae la tienda 35. Un negativo puede ser devolución o ajuste (el archivo no lo dice) y un cero registrado no es lo mismo que un dato faltante.</p>'''))

# ---------------- 1.3 ----------------
P1.append(preg('p13', '1.3 Imputación (5 pts): ¿qué hago cuando falta una promoción?',
a=f'''<p>Las cinco columnas de promociones (<code>Promo_1</code> a <code>Promo_5</code>) tienen muchísimos vacíos. El enunciado pregunta qué estrategia propongo para rellenarlos y por qué, y sugiere pensar <b>qué significa un vacío en una promoción</b>.</p>''',
b=f'''<p>Rellenar mal inventa información. Si pones el promedio donde no hubo campaña, el modelo creerá que hubo descuentos que nunca existieron y estimará mal el efecto de las promociones, que es una de las preguntas de negocio (3.2).</p>''',
c=f'''<ol><li><b>Entender qué significa el vacío.</b> Según el enunciado, vacío = «esa semana no hubo esa campaña». No es un dato perdido al azar.</li>
<li><b>Rellenar con 0</b> (descuento cero = sin campaña), solo en las cinco columnas de promoción. No se inventan ventas ni se tocan los negativos.</li>
<li><b>Agregar un indicador</b> <code>Promo_k_activa</code> (1 = había dato, 0 = vacío) para no confundir «cero que puse yo» con «monto registrado».</li>
<li><b>Mirar cuándo hay datos.</b> Descubrí que antes del <b>2011-11-11</b> no hay ningún dato de promociones en ninguna tienda: antes no se registraban.</li></ol>''',
d=f'''<math display="block"><mrow><msub><mi>P</mi><mi>k</mi></msub><mo>=</mo><mrow><mo>{{</mo><mtable><mtr><mtd><mtext>monto registrado</mtext></mtd><mtd><mtext>si hay dato</mtext></mtd></mtr><mtr><mtd><mn>0</mn></mtd><mtd><mtext>si está vacío</mtext></mtd></mtr></mtable></mrow><mspace width="1.5em"/><msub><mi>A</mi><mi>k</mi></msub><mo>=</mo><mrow><mo>{{</mo><mtable><mtr><mtd><mn>1</mn></mtd><mtd><mtext>si hay dato</mtext></mtd></mtr><mtr><mtd><mn>0</mn></mtd><mtd><mtext>si está vacío</mtext></mtd></mtr></mtable></mrow></mrow></math>
<p><b>Símbolos:</b> <i>P<sub>k</sub></i> = valor final de la promoción <i>k</i> (de 1 a 5); <i>A<sub>k</sub></i> = el indicador «activa» de esa promoción.</p>
{ej_("una tienda tiene Promo_1 = (vacío, 1.200, vacío) en tres semanas. Después de imputar: <i>P</i><sub>1</sub> = (0, 1.200, 0) y <i>A</i><sub>1</sub> = (0, 1, 0). El modelo ahora puede distinguir «sin campaña» de «campaña de $1.200».")}
<p>Con datos reales: el {n(CIF["filas_train_antes_corte_pct"],1)}% de las filas de train es anterior al 2011-11-11, así que ese porcentaje de las filas tiene un 0 imputado que <b>no prueba</b> que no hubiera campañas.</p>''',
e=py(anotar("e = exo.drop(columns='Es_Feriado').copy()\nfor p in PROMOS:\n    e[p + '_activa'] = e[p].notna().astype(int)\n    e[p] = e[p].fillna(0.0)", {"e[p + '_activa']": "indicador: 1 si había dato, 0 si estaba vacío (se crea ANTES de rellenar)", "e[p] = e[p].fillna": "vacío = no hubo campaña = 0"}), "Código: las líneas que imputan (dentro de construir_maestro)") + figa("fig_1_3_nulos", {"antes = tr.Fecha": "filas anteriores al inicio del registro (2011-11-11)", "activa = tr[p + '_activa']": "True donde había dato real", "filas[p] = {": "qué porcentaje de filas es dato real, cero imputado antes del registro, o cero imputado después"}),
f=f'''<figure class="nr-chart"><h3>Cobertura de las promociones en el tiempo y qué es cada fila después de imputar</h3>{img("p_1_3_nulos.png", "Cobertura de promociones y composición tras imputar", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) hasta la línea roja (2011-11-11) todas las promociones valen 0% de cobertura; después casi todas las tiendas tienen dato. (centro) la barra gris es el cero imputado <b>antes</b> del registro ({n(CIF["filas_train_antes_corte_pct"],1)}% de las filas de train): es «no sabemos», no «no hubo». La verde es el dato real. (derecha) los montos registrados no se tocan al imputar.</small></figcaption></figure>
<p class="muted"><small>Vacíos en la tabla de contexto original: {", ".join(f"{k} {n(x,1)}%" for k, x in CIF["nulos_exo_pct"].items())}. IPC y Desempleo solo tienen vacíos entre mayo y julio de 2013, fuera de train y test, así que no hubo que rellenarlos.</small></p>''',
g_=f'''<p>Propongo rellenar los vacíos de <code>Promo_1</code> a <code>Promo_5</code> con <b>0</b> y agregar un <b>indicador de promoción activa</b>. Se hace así porque el vacío significa «no hubo campaña»; la media o la mediana inventarían descuentos que no ocurrieron. No hay datos de promociones antes del <b>2011-11-11</b>, así que los ceros anteriores a esa fecha significan «sin registro».</p>''',
h=f'''<p>El efecto de las promociones <b>solo se puede estudiar con ~6 meses</b> (nov-2011 a abr-2012), que incluyen una sola Navidad y un solo Super Bowl. Por eso, para la pregunta 3.2 uso un corte de validación especial (el corte C) en vez de los A y B, donde las promociones no existen. Recomendación al negocio: <b>registrar siempre las promociones</b>, con fecha y monto, y distinguir «no hubo» de «no se anotó».</p>'''))

# ---------------- 1.4 ----------------
P1.append(preg('p14', '1.4 Estacionalidad (5 pts): ¿subió la venta o había más filas?',
a=f'''<p>Mostrar con gráficos cómo se comportan las ventas en las semanas marcadas como feriado frente a las normales, <b>indicando a qué feriado corresponde cada fecha</b>.</p>''',
b=f'''<p>Si el modelo no entiende el calendario, falla justo cuando más cuesta: los peaks de demanda generan quiebres de stock y las semanas flojas generan exceso de inventario. Además, el WMAE pesa 5 veces los feriados, así que entender cada uno es clave.</p>''',
c=f'''<ol><li><b>Ubicar cada fecha marcada</b> con su feriado real: 2010-02-12, 2011-02-11 y 2012-02-10 = Super Bowl; 2010-09-10 y 2011-09-09 = Labor Day (en test: 2012-09-07); 2010-11-26 y 2011-11-25 = Thanksgiving; 2010-12-31 y 2011-12-30 = fin de año («Navidad»).</li>
<li><b>Sumar la venta de toda la cadena por semana</b> y promediar según el tipo de semana. Para no engañarnos, mirar también <b>cuántas filas</b> hay y la <b>venta media por fila</b>: así se sabe si la venta subió porque se vendió más o porque la tabla tenía más filas.</li>
<li><b>Comparar cada feriado con sus semanas vecinas</b> (2 antes y 2 después), para no confundir un feriado con la época del año.</li>
<li><b>Revisar Navidad con cuidado:</b> comparar la semana marcada con la anterior usando exactamente los mismos pares tienda-departamento.</li></ol>''',
d=f'''{MATH_LIFT}
<p><b>Símbolos:</b> «Alza» = cuánto más se vendió en la semana del feriado que en lo normal de esa época, en %. <i>V</i><sub>feriado</sub> = venta total de la cadena esa semana. <i>V<sub>t+k</sub></i> = venta total de la semana que está <i>k</i> semanas antes o después (<i>k</i> = −2, −1, +1, +2); se promedian esas cuatro. El «100·(… − 1)» convierte la razón en porcentaje.</p>
{ej_("el feriado vendió 66 MM y las cuatro semanas vecinas vendieron 50, 48, 49 y 53 MM (promedio 50). Alza = 100·(66 ÷ 50 − 1) = <b>32%</b>. Un resultado negativo significaría que ese feriado vende <em>menos</em> que sus vecinas.")}
<p><b>Con datos reales (Thanksgiving):</b> la semana del feriado tiene un alza de ≈{n(fer_t[fer_t.Evento=="Thanksgiving"]["vs ±2 semanas vecinas (%)"].mean(),0)}% sobre sus vecinas. Y el promedio de una semana de Thanksgiving ({n(sem_t["total"]/1e6,1)} MM) contra una normal ({n(sem_n["total"]/1e6,1)} MM) da +{n(alza_tg,0)}%.</p>''',
e=tra("# Comparación justa: cada feriado", "fer = pd.DataFrame(filas)", {"vec = cad[": "las semanas normales que quedan a ±2 semanas del feriado", "filas.append": "guarda: venta del feriado, alza vs la media normal y alza vs sus vecinas"}, "Código: alza de cada feriado vs sus semanas vecinas (notebook)") + figa("fig_1_4_estacionalidad", {"sem = tr.groupby('Fecha')": "por semana: venta total, número de filas, evento y si es la semana previa a Navidad", "res['por_fila']": "venta media por fila = venta total ÷ número de filas", "comunes = set(": "pares tienda-departamento que existen en las dos semanas (comparación justa)", "ka = a[": "ventas de las semanas 23/12 (ka) y 30/12 (kb) solo en esos pares comunes"}),
f=f'''<figure class="nr-chart"><h3>Venta total, número de filas y venta media por fila, según el tipo de semana</h3>{img("p_1_4_tipos_semana.png", "Venta total, filas y venta por fila por tipo de semana", 1250)}
<figcaption><small><b>Fíjate en:</b> en el <b>panel del centro</b> (filas por semana) las seis barras son prácticamente iguales: ≈{n(sem_n["filas"],0)} filas en una semana normal y ≈{n(sem_t["filas"],0)} en Thanksgiving. Entonces el salto de Thanksgiving (barra verde de los paneles izquierdo y derecho) <b>no es porque haya más filas</b>: cada fila vendió más (${n(sem_t["por_fila"],0)} contra ${n(sem_n["por_fila"],0)}). Mira también que la barra naranja (semana previa a Navidad) es la más alta y la roja (la marcada como feriado) la más baja. «Normal» son {n(sem_n["n_sem"],0)} semanas.</small></figcaption></figure>
<figure class="nr-chart"><h3>Navidad: el peak está una semana antes de la fecha marcada</h3>{img("p_1_4_navidad.png", "Serie de Navidad 2010 y 2011 y comparación de pares", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) en 2010 y 2011 la venta sube hasta la semana −1 y <b>cae</b> justo en la semana 0, que es la marcada como feriado. (derecha) comparando exactamente los mismos {n(NP["pares_comunes"],0)} pares tienda-departamento, el viernes 23/12/2011 vendió <b>{n(NP["previa_2011_12_23"]/1e6,2)} MM</b> y el viernes oficial 30/12/2011 solo <b>{n(NP["marcada_2011_12_30"]/1e6,2)} MM</b>.</small></figcaption></figure>
{tabla(fer_t, 'Venta total de la cadena en cada semana marcada como feriado (MM = millones de $). Los porcentajes comparan contra una semana normal y contra las semanas vecinas.', {'Venta cadena (MM)': 2})}''',
g_=f'''<p><b>Subió la venta, no el número de filas.</b> Por semana, la cadena vendió en promedio ${n(sem_n["total"]/1e6,1)} MM en semanas normales, ${n(TS["Labor Day"]["total"]/1e6,1)} MM en Labor Day, ${n(TS["Super Bowl"]["total"]/1e6,1)} MM en Super Bowl y <b>${n(sem_t["total"]/1e6,1)} MM en Thanksgiving</b>, con casi las mismas filas (en la tabla, Thanksgiving aparece con +40% y +42% porque ahí cada feriado se compara con la media de <em>todas</em> las semanas no marcadas, que incluye las semanas previas a Navidad, que son muy altas; el +43% compara contra semanas verdaderamente normales). La semana marcada como Navidad (${n(nav["total"]/1e6,1)} MM) es la <b>posterior</b> a Navidad y vende menos; el verdadero peak (${n(pre["total"]/1e6,1)} MM en promedio) está en la semana anterior, que el archivo no marca.</p>''',
h=f'''<p>Son <b>dos preguntas distintas</b>. Para <b>abastecer</b> hay que mirar cuándo compró la gente: reforzar stock en la semana previa a Navidad y en Thanksgiving. Para <b>medir el error</b> se respeta la bandera oficial del archivo, porque así pondera el WMAE. Por eso agregué variables como <code>Semana_PreNavidad</code> y <code>Dias_a_Navidad</code>: sin ellas, un modelo que solo ve «es feriado» se equivocaría justo en el mayor peak del año. Labor Day, el único feriado dentro del test, casi no mueve la venta.</p>'''))

partes.append(sec('parte-1', 'Parte 1 · Entender y preparar los datos (15 puntos)', '<p class="muted">Cuatro preguntas: 1.1 vale 2 puntos, 1.2 vale 3, 1.3 vale 5 y 1.4 vale 5.</p>' + '\n'.join(P1)))

P2 = []
b1b = best_b1; b2b = best_b2; lgb_ = best_lg
mo = lambda m: wm.loc[m, 'WMAE promedio']
# ---------------- 2.1 ----------------
P2.append(preg('p21', '2.1 Validación temporal (5 pts): ¿qué se sabía al pronosticar?',
a=f'''<p>Diseñar una forma de <b>probar los modelos como si estuviéramos en el pasado</b>, respetando el orden del tiempo, y explicar por qué no se puede barajar los datos al azar.</p>''',
b=f'''<p>El test (mayo–octubre de 2012) no trae las ventas reales: no puedo saber con él si mi modelo funciona. Necesito un examen de práctica fiel. Si el examen es demasiado fácil (por ejemplo, si el modelo ve el futuro sin darse cuenta), me aparece una nota que luego no se cumple en la vida real, y la bodega compra mal.</p>''',
c=f'''<ol><li><b>Fijar una fecha de corte</b> (u «origen»). El modelo solo puede usar datos hasta esa fecha.</li>
<li><b>Esconder</b> las siguientes 26 semanas (el mismo largo que el test) y pronosticarlas.</li>
<li><b>Comparar</b> con lo que de verdad se vendió esas semanas (que sí lo tenemos, porque son del pasado) y medir el WMAE.</li>
<li><b>Repetir con dos cortes</b> para no depender de una sola época: <b>A</b> (entrena hasta 2011-04-29, valida mayo–octubre de 2011, la misma época del año que el test) y <b>B</b> (entrena hasta 2011-10-28, valida noviembre-2011 a abril-2012, con Thanksgiving, Navidad y Super Bowl).</li>
<li>Un <b>corte C</b> (2012-02-03) se usa solo en 3.2, porque ahí hay datos de promociones.</li></ol>
<p><b>Por qué no se usa una partición al azar:</b> si se elige el 20% de las filas al azar para evaluar, el modelo entrena con semanas posteriores a las que evalúa; en la práctica sabría lo que va a pasar en Navidad. Eso se llama «filtración del futuro» y hace que el error se vea falsamente bajo.</p>''',
d=f'''<math display="block"><mrow><mi>entrenamiento</mi><mo>=</mo><mo>{{</mo><mi>t</mi><mo>≤</mo><mi>o</mi><mo>}}</mo><mo>,</mo><mspace width="1em"/><mi>validación</mi><mo>=</mo><mo>{{</mo><mi>o</mi><mo>&lt;</mo><mi>t</mi><mo>≤</mo><mi>o</mi><mo>+</mo><mn>26</mn><mtext> semanas</mtext><mo>}}</mo></mrow></math>
<p><b>Símbolos:</b> <i>t</i> = la fecha de una fila; <i>o</i> = la fecha de corte («origen»). El modelo solo ve filas con <i>t</i> ≤ <i>o</i>; se evalúa en las 26 semanas siguientes.</p>
{ej_("origen <i>o</i> = 2011-10-28. Entreno con todas las filas de fecha ≤ 2011-10-28. Pronostico los viernes 2011-11-04 … 2012-04-27 (26 viernes). Pido a la base de datos las ventas reales de esos viernes y calculo el WMAE. Si hubiera usado diciembre para entrenar, el examen estaría contaminado.")}''',
e=fna("particion", {"return df[df.Fecha <= origen]": "devuelve dos tablas: lo conocido (fecha ≤ origen) y lo escondido (origen < fecha ≤ fin)"}) + figa("fig_2_1_cortes", {"cortes = [": "cada tupla = (nombre, inicio, origen, fin) de un corte", "ax.barh(y, (o - ini).days": "barra azul = lo que el modelo puede ver (entrenamiento)", "ax.barh(y, (f - o).days": "barra verde (o naranja en el test) = las semanas que se pronostican"}),
f=f'''<figure class="nr-chart"><h3>Los cortes de validación en una línea de tiempo</h3>{img("p_2_1_cortes.png", "Línea de tiempo de los cortes", 1250)}
<figcaption><small><b>Fíjate en:</b> en cada fila la barra <b>azul</b> es lo que el modelo puede mirar y la <b>verde</b> lo que se esconde para evaluar. En «Test final» (gris + naranja) la parte naranja es lo que realmente hay que entregar y no tiene ventas reales. Los cortes A y B comparten año pero evalúan épocas distintas.</small></figcaption></figure>''',
g_=f'''<p>Uso <b>validación temporal con origen fijo y horizonte de 26 semanas</b>, con dos cortes (A: 2011-04-29 → 2011-10-28; B: 2011-10-28 → 2012-04-27) y los hiperparámetros se eligen por el <b>WMAE promedio de A y B</b>. Nunca uso una partición aleatoria.</p>''',
h=f'''<p>La nota de validación es una <b>buena estimación, pero levemente optimista</b>: elegí los ajustes mirando esos mismos cortes (sobreajuste). Lo correcto es esperar un error algo mayor en el test real. Además, el corte B es el más difícil (tres feriados de peso 5), así que el WMAE del A y del B no se pueden comparar directamente.</p>'''))

# ---------------- 2.2 ----------------
tab_mod = f'''<div class="nr-data"><table><caption><small>Resumen de los modelos: qué hace cada uno en una frase (mismo orden que en la tabla de resultados).</small></caption>
<thead><tr><th>Modelo</th><th>Idea en simple</th><th>Qué mira</th><th>Sirve cuando…</th><th>Falla cuando…</th><th>WMAE promedio ($)</th></tr></thead><tbody>
<tr><th scope="row">Ref. 0 · Promedio histórico</th><td>Pronosticar el promedio de todas las semanas pasadas</td><td>Solo el promedio de cada serie</td><td>Las ventas casi no varían en el año</td><td>Hay estacionalidad: se pierden todos los peaks</td><td>{n(mo("Ref. 0 · Promedio histórico"),0)}</td></tr>
<tr><th scope="row">Ref. 1 · Naive estacional</th><td>«Lo mismo que el viernes del año pasado»</td><td>La venta de hace 52 semanas</td><td>El año se repite casi igual</td><td>La semana de hace un año fue rara (ruido) o cambió el nivel</td><td>{n(mo("Ref. 1 · Naive estacional (t-52)"),0)}</td></tr>
<tr><th scope="row">B1 · Naive estacional con SVD y nivel</th><td>Lo del año pasado, <b>limpiado de ruido</b> y <b>ajustado por cómo viene este año</b></td><td>Las 45 tiendas del mismo departamento, y las últimas 8 semanas</td><td>Hay patrón anual estable y buen historial</td><td>Una serie con pocos datos o un cambio brusco</td><td>{n(mo("B1 · Naive estacional SVD + nivel"),0)}</td></tr>
<tr><th scope="row">B2 · Prophet jerárquico</th><td>Para cada tienda: tendencia + patrón anual + feriados; luego se reparte entre departamentos</td><td>La venta total de la tienda por semana</td><td>Tendencia clara y feriados conocidos</td><td>Los departamentos se comportan distinto entre sí</td><td>{n(mo("B2 · Prophet jerárquico"),0)}</td></tr>
<tr><th scope="row">A · LightGBM</th><td>Cientos de árboles de preguntas sí/no que aprenden reglas del tipo «si es Thanksgiving y es el depto 72…»</td><td>Calendario, tienda, depto, tipo, tamaño, exógenas, promociones</td><td>Hay muchas variables que se combinan</td><td>Es muy sensible a pocas filas y puede memorizar</td><td>{n(mo("A · LightGBM"),0)}</td></tr>
<tr><th scope="row">Ensamble 0,3·A + 0,7·B1</th><td>Un <b>promedio ponderado</b> de LightGBM y B1</td><td>Lo de ambos</td><td>Los dos se equivocan en lugares distintos</td><td>Los dos se equivocan igual</td><td><b>{n(mo(E),0)}</b></td></tr></tbody></table></div>'''
P2.append(preg('p22', '2.2 Algoritmos (10 pts): ¿por qué no basta un solo modelo?',
a=f'''<p>Entrenar y ajustar <b>al menos dos algoritmos de familias distintas</b> (por ejemplo, uno de series de tiempo y uno de aprendizaje automático con árboles), con «hiperparámetros» elegidos por validación.</p>''',
b=f'''<p>Un modelo más complejo no es mejor por tener un nombre sofisticado. Tiene que ganarle a una regla simple. Y usar familias distintas sirve porque <b>se equivocan en lugares distintos</b>: el primero acierta la forma del año, el otro las combinaciones (feriado + tienda + departamento).</p>''',
c=f'''<ol><li><b>Dos referencias para medir contra algo:</b> el promedio histórico (la práctica actual de NorthRetail) y el naive estacional (lo mismo que hace un año).</li>
<li><b>Modelo B1</b> (familia series de tiempo, mejorando el naive): lo del año pasado, <em>limpiado</em> y <em>ajustado</em>.</li>
<li><b>Modelo B2</b> (Prophet): un modelo estándar de series de tiempo, aplicado por tienda.</li>
<li><b>Modelo A</b> (LightGBM): modelo de árboles con calendario, tienda y departamento.</li>
<li><b>Ajustar las «perillas»</b> (hiperparámetros) de cada uno probando varias combinaciones y quedándome con la de menor WMAE promedio en A y B.</li>
<li><b>Ensamblar</b>: promedio ponderado de A y B1, con el peso elegido en una grilla de 0 a 1 (paso 0,1). El óptimo fue 0,3 para A.</li></ol>
{tab_mod}
<p>Los cinco modelos se explican uno por uno, con fórmula y ejemplo a mano, en el paso (d).</p>''',
d=f'''<h4>Cada modelo explicado sin tecnicismos</h4>
<p><b>Naive estacional (referencia).</b> Piensa en un kiosco: «el viernes de Thanksgiving del año pasado vendí $20.000; este año pronostico $20.000». Cero matemática y sorprendentemente competitivo.</p>
<p><b>B1: el naive, pero limpio y puesto al día.</b> Dos arreglos. <u>Primero (SVD):</u> una venta de hace un año tiene ruido (ese viernes llovió, hubo un error, etc.). Para el departamento <i>d</i> armo una tabla de semanas × tiendas y me quedo solo con los <i>k</i> patrones principales, que son lo que comparten las tiendas; el ruido de cada tienda se descarta. <u>Segundo (ajuste de nivel):</u> si en las últimas 8 semanas se vende 10% más que en las mismas 8 semanas de hace un año, subo el pronóstico, pero solo la mitad de ese 10% (α = 0,5), por prudencia.</p>
{MATH_SVD}{MATH_B1}
<p><b>Símbolos:</b> <i>M<sub>d</sub></i> = tabla de ventas del departamento <i>d</i> (filas = semanas, columnas = tiendas). <i>U</i>, <i>Σ</i>, <i>V</i> = las tres piezas en que SVD descompone la tabla; <i>σ<sub>r</sub></i> = la «fuerza» de cada patrón. <i>k</i> = cuántos patrones se conservan. <i>M̃<sub>d</sub></i> (con tilde) = la tabla limpia. <i>ŷ<sub>s,d,t</sub></i> = el pronóstico de la tienda <i>s</i>, depto <i>d</i> y semana <i>t</i>. <i>ỹ<sub>s,d,t−52</sub></i> = la venta limpia de hace 52 semanas. <i>g</i> = cuánto viene creciendo la serie (últimas 8 semanas ÷ las mismas 8 semanas de hace un año). <i>clip(·; 0,7; 1,4)</i> = limitar <i>g</i> a que esté entre 0,7 y 1,4, para que un dato raro no desbarate el pronóstico. <i>α</i> = cuánto le creo a <i>g</i> (0 = nada, 1 = todo). <i>o</i> = origen; <i>h</i> = cuántas semanas hacia atrás.</p>
{ej_("la venta limpia de hace 52 semanas es $20.000. En las últimas 8 semanas se vendieron $88.000 contra $80.000 en las mismas 8 de hace un año: <i>g</i> = 88.000 ÷ 80.000 = 1,10 (dentro de [0,7; 1,4]). Con α = 0,5: factor = 1 + 0,5·(1,10 − 1) = 1,05. Pronóstico = 20.000 · 1,05 = <b>$21.000</b>. Con α = 1 habría sido 22.000 y con α = 0, 20.000.")}
<p>Mejor combinación de la grilla (5 valores de <i>k</i> × 5 de α = 25 combinaciones): <b>k = {b1b.k}, α = {n(b1b.alpha,2)}</b>, WMAE promedio ${n(b1b.WMAE_promedio,0)}.</p>
<p><b>B2: Prophet.</b> Prophet descompone la venta de una tienda en tres capas que se suman o multiplican: una <b>tendencia</b> (¿sube o baja a largo plazo?), un <b>patrón anual</b> (los meses buenos y malos) y el efecto de los <b>feriados</b>. Como Prophet pronostica series enteras, lo uso para la venta total de la tienda y luego la reparto entre departamentos según la participación que cada uno tuvo hace un año (mezclada con la reciente).</p>
{MATH_PROPHET}
<p><b>Símbolos:</b> <i>Y<sub>s,t</sub></i> = venta total de la tienda <i>s</i> en la semana <i>t</i>. <i>g(t)</i> = tendencia; <i>s(t)</i> = patrón anual; <i>h(t)</i> = efecto de feriados; <i>ε<sub>t</sub></i> = lo que queda sin explicar (azar). <i>m</i> = cuánto pesa la participación de hace un año contra la de las últimas 8 semanas. <i>p</i> = participación del departamento en su tienda.</p>
{ej_("Prophet pronostica que la tienda 4 venderá $1.000.000 esa semana. Hace un año el depto 7 representó el 8% de esa tienda y en las últimas 8 semanas, 6%. Con <i>m</i> = 0,75: participación = 0,75·8% + 0,25·6% = 7,5%. Pronóstico del depto 7 = 1.000.000 · 0,075 = <b>$75.000</b>.")}
<p>Mejor: <code>changepoint_prior_scale</code> = {n(b2b.changepoint_prior_scale,2)} (qué tan flexible es la tendencia; menor = más rígida), patrón anual «{b2b.seasonality_mode}» (multiplica en vez de sumar) y <i>m</i> = {n(b2b.mezcla_t52,2)}. 12 configuraciones probadas.</p>
<p><b>A: LightGBM.</b> Imagina cientos de árboles de decisión pequeños, cada uno con preguntas sí/no («¿es Thanksgiving? ¿es el depto 72? ¿es tienda tipo B?»). El primer árbol hace un pronóstico burdo; cada árbol siguiente <b>corrige los errores de los anteriores</b>. Dos trucos: (1) en vez de predecir la venta, predice <b>venta ÷ escala de la serie</b> (un depto que vende $1 millón y otro que vende $1 mil quedan comparables); (2) usa <b>pérdida L1</b> con peso 5 en feriados, que es justo la definición del WMAE.</p>
{MATH_LGB}
<p><b>Símbolos:</b> <i>f</i> = el modelo (el conjunto de árboles); <i>x<sub>i</sub></i> = las variables de la fila <i>i</i>; <i>y<sub>i</sub></i> = venta real; <i>e<sub>i</sub></i> = la escala de esa serie (promedio de |ventas| en el entrenamiento); <i>w<sub>i</sub></i> = 5 o 1. El primer miembro minimiza el error de la venta normalizada con peso <i>w<sub>i</sub>·e<sub>i</sub></i>, lo que equivale a minimizar el WMAE en dólares.</p>
{ej_("serie con escala <i>e</i> = $10.000, y la venta real <i>y</i> = $25.000 en una semana feriado (<i>w</i> = 5). El árbol predice 2,2 en la escala normalizada (<i>y/e</i> real = 2,5). Error normalizado = |2,5 − 2,2| = 0,3; ponderado = 5·10.000·0,3 = 15.000. En dólares: pronóstico = 2,2·10.000 = $22.000; error = $3.000; ×5 = 15.000. Es la misma cuenta.")}
<p>Búsqueda aleatoria de 6 combinaciones. Mejor: <code>num_leaves</code> = {n(int(lgb_.num_leaves),0)} (cuántas «hojas» tiene cada árbol; más hojas = reglas más finas), <code>learning_rate</code> = {n(lgb_.learning_rate,2)} (cuán rápido aprende), <code>n_estimators</code> = {n(int(lgb_.n_estimators),0)} (número de árboles), <code>min_child_samples</code> = {int(lgb_.min_child_samples)} (mínimo de filas por hoja, para no memorizar), <code>colsample</code> = {n(lgb_.colsample_bytree,1)}, <code>subsample</code> = {n(lgb_.subsample,1)}.</p>
<p><b>Ensamble: por qué promediar ayuda.</b></p>{MATH_ENS}
<p><b>Símbolos:</b> <i>ŷ</i><sub>ens</sub> = pronóstico final; <i>ŷ</i><sub>LightGBM</sub> y <i>ŷ</i><sub>B1</sub> = los pronósticos de cada modelo. Los pesos suman 1.</p>
{ej_("LightGBM dice $20.000 y B1 dice $22.000: ensamble = 0,3·20.000 + 0,7·22.000 = 6.000 + 15.400 = <b>$21.400</b>. Si la venta real fue $21.000, LightGBM erró en 1.000 y B1 en 1.000 (por lados opuestos) y el ensamble solo en 400.")}
<p>Con datos reales: LightGBM solo tiene WMAE ${n(mo("A · LightGBM"),0)}, B1 solo ${n(mo("B1 · Naive estacional SVD + nivel"),0)} y el ensamble ${n(mo(E),0)}: menor que cualquiera de los dos.</p>''',
e=fna("suavizar_svd", {"M = g.pivot_table": "tabla semanas × tiendas del departamento d", "U, s, Vt = np.linalg.svd": "SVD: descompone la tabla en patrones", "M = pd.DataFrame((U[:, :k]": "reconstruye la tabla usando solo los k patrones principales (sin el ruido)"}, "Código B1 · paso 1: suavizar_svd()") + fna("modelo_b1", {"lag = s.assign(Fecha=s.Fecha + pd.Timedelta(weeks=52))": "corre las fechas 52 semanas adelante: la venta de hoy pasa a ser la «base» del viernes del año siguiente", "a = s[s.Fecha > o": "venta de las últimas 8 semanas", "b = s[(s.Fecha > o - pd.Timedelta(weeks=52 + ventana))": "venta de las mismas 8 semanas de hace un año", "crec = (a / b)": "g = cuánto crece; limitado entre 0,7 y 1,4", "return base * (1 + alpha * (g - 1))": "pronóstico = base del año pasado × (1 + α·(g − 1))"}, "Código B1 · paso 2: modelo_b1()") + fna("prediccion_respaldo", {}, "Código B1 · respaldo cuando una serie no existe hace un año") + fna("prophet_tiendas", {"m = Prophet(": "un modelo Prophet con patrón anual y feriados", "m.fit(serie)": "se ajusta con la venta total semanal de la tienda", "salida.append(m.predict": "pronóstico de esa tienda para las fechas pedidas"}, "Código B2 · Prophet por tienda") + fna("participaciones", {"sh = trn.assign": "participación = venta del depto ÷ venta de la tienda esa semana", "return (mezcla * v.sh.fillna": "mezcla: participación de hace 52 sem × m + participación reciente × (1 − m)"}, "Código B2 · reparto entre departamentos") + fna("modelo_b2", {"return pt * participaciones": "pronóstico del depto = pronóstico de la tienda × participación"}, "Código B2 · modelo completo") + fna("preparar", {}, "Código A · preparar variables para LightGBM") + fna("escala", {"sc = trn.groupby": "escala = promedio de |ventas| de cada serie (solo con el pasado)"}, "Código A · escala de cada serie") + fna("entrenar_lgb", {"w = np.where": "peso: 5 en feriados, 1 en normales, por la escala de la serie", "objective='l1'": "error absoluto (L1), igual que el WMAE", "m.fit(": "se predice la venta dividida por la escala"}, "Código A · entrenar LightGBM") + fna("predecir_lgb", {"return m.predict": "el pronóstico vuelve a dólares multiplicando por la escala"}, "Código A · predecir con LightGBM") + figa("fig_2_2_hiperparametros", {"g1 = pd.read_csv": "tablas de resultados de cada búsqueda", "h = g1.pivot": "B1: matriz k × α con el WMAE de cada combinación", "sns.heatmap": "mapa de calor: más claro = menor error", "g2['cfg']": "etiqueta de cada configuración de Prophet"}),
f=f'''<figure class="nr-chart"><h3>Resultados de la búsqueda de hiperparámetros de los tres modelos</h3>{img("p_2_2_hiperparametros.png", "Hiperparámetros de B1, Prophet y LightGBM", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) cada casilla es una combinación de k y α; <b>más verde claro = menor error</b>. La mejor es k = 8, α = 0,5 (${n(b1b.WMAE_promedio,0)}); sin SVD o con α muy bajo el error sube. (centro) Prophet: barras más cortas son mejores; la diferencia entre las mejores es chica. (derecha) LightGBM: la mejor usa 255 hojas y 1.500 árboles.</small></figcaption></figure>
{tabla(gb1_t, 'Mejores 6 combinaciones de B1 (k = patrones conservados; α = cuánto se confía en el ajuste de nivel).', {'alpha': 2})}
{tabla(glg_t, 'Las 6 combinaciones de LightGBM probadas (ordenadas de mejor a peor).', {'num_leaves': 0, 'n_estimators': 0, 'min_child_samples': 0, 'learning_rate': 2, 'colsample_bytree': 1, 'subsample': 1, 'reg_lambda': 1})}''',
g_=f'''<p><b>Entrené tres modelos de dos familias</b> (series de tiempo: B1 y Prophet; árboles: LightGBM) y un ensamble. Elegí sus perillas por el WMAE promedio de los cortes A y B: B1 con <b>k = {b1b.k}, α = {n(b1b.alpha,2)}</b>; Prophet con <b>flexibilidad de tendencia (cps) = {n(b2b.changepoint_prior_scale,2)}</b> y patrón anual multiplicativo; LightGBM con <b>{n(int(lgb_.num_leaves),0)} hojas y {n(int(lgb_.n_estimators),0)} árboles</b>. El ensamble <b>0,3·LightGBM + 0,7·B1</b> es el mejor.</p>''',
h=f'''<p>Ningún modelo es perfecto en todo, así que <b>combinar modelos que se equivocan en lugares distintos</b> es más robusto que apostar a uno solo. Una advertencia honesta: solo probé 6 combinaciones de LightGBM, así que probablemente hay margen para mejorarlo; y el ensamble tiene más trabajo de mantención (dos modelos) que un solo naive.</p>'''))

# ---------------- 2.3 ----------------
P2.append(preg('p23', '2.3 WMAE (5 pts): ¿cómo decido quién se equivocó menos?',
a=f'''<p>Medir el error de los modelos con la métrica oficial (WMAE, con peso 5 en feriados), compararlos entre sí y contra la práctica actual.</p>''',
b=f'''<p>La métrica es la <b>regla del juego</b>: lo que se mide es lo que se optimiza. Si midiera con otra, quizá elegiría un modelo bueno en semanas normales y malo en feriados, justo donde el negocio más pierde.</p>''',
c=f'''<ol><li>Para cada modelo y cada corte (A y B), pronostico las 26 semanas escondidas.</li><li>Calculo el WMAE con la función de la sección <a href="#wmae">«La métrica oficial»</a>.</li><li>Promedio los dos cortes.</li><li>Calculo la mejora contra el promedio histórico: (error del promedio histórico − error del modelo) ÷ error del promedio histórico.</li><li>Separo el error en semanas feriado y normales para ver dónde falla cada modelo.</li></ol>''',
d=f'''<math display="block"><mrow><mtext>Mejora (%)</mtext><mo>=</mo><mn>100</mn><mo>⋅</mo><mfrac><mrow><msub><mtext>WMAE</mtext><mtext>histórico</mtext></msub><mo>−</mo><msub><mtext>WMAE</mtext><mtext>modelo</mtext></msub></mrow><msub><mtext>WMAE</mtext><mtext>histórico</mtext></msub></mfrac></mrow></math>
<p><b>Símbolos:</b> WMAE<sub>histórico</sub> = error de la práctica actual (promedio histórico); WMAE<sub>modelo</sub> = error del modelo que se evalúa.</p>
{ej_("el promedio histórico se equivoca $3.000 por fila y mi modelo $1.500. Mejora = 100·(3.000 − 1.500) ÷ 3.000 = <b>50%</b>.")}
<p>Con datos reales para el ensamble: 100·({n(mo("Ref. 0 · Promedio histórico"),2)} − {n(mo(E),2)}) ÷ {n(mo("Ref. 0 · Promedio histórico"),2)} = <b>{n(b_["Mejora vs promedio histórico (%)"],2)}%</b>.</p>''',
e=py(anotar(tramo("# Pronóstico vs real en la cadena, corte B", "guardar(fig, '07_real_vs_pred_corteB.png')") + "\nguardar(fig, '07_real_vs_pred_corteB.png')", {"guardar(fig, '07": "guarda el gráfico como imagen"}), "Código: real vs pronóstico, corte B (notebook)") + figa("fig_2_3_wmae", {"w = pd.read_csv": "tabla de WMAE por modelo, ordenada de mejor a peor", "ax[0].barh(y - .2, w.A": "barras: WMAE del corte A (azul) y del B (verde)", "ax[1].barh(y - .2, w['MAE feriados": "MAE solo de semanas feriado (naranja) vs normales (gris)"}),
f=f'''<figure class="nr-chart"><h3>WMAE por modelo y corte; error en feriados vs semanas normales</h3>{img("p_2_3_wmae.png", "WMAE por modelo", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) la <b>barra más corta es la mejor</b>: el ensamble gana en ambos cortes; el promedio histórico queda muy lejos. El corte B (verde) siempre tiene más error, porque contiene tres feriados de peso 5. (derecha) el error en <b>feriados (naranja, medido en el corte B) es mayor que en semanas normales (gris, promedio de A y B)</b> en todos los modelos, y por eso el peso 5 es tan exigente.</small></figcaption></figure>
<figure class="nr-chart"><h3>Corte B: venta total de la cadena, real vs pronóstico</h3>{img("07_real_vs_pred_corteB.png", "Real vs pronóstico, corte B", 1250)}
<figcaption><small><b>Fíjate en:</b> la línea roja (ensamble) sigue a la negra (real): sube en Thanksgiving y en la semana previa a Navidad. Los errores visibles son el error que se mide: el ensamble sobrestima algo el peak del 23/12 (≈80 contra ≈77 MM) y subestima las semanas posteriores a Navidad. La línea azul punteada (promedio histórico) es plana: por eso no sirve para pronosticar peaks.</small></figcaption></figure>
{tabla(wm_t, 'WMAE por modelo y corte (en $ por fila; menor es mejor). «Mejora» = reducción de error contra el promedio histórico. MAE feriados = error medio solo en semanas feriado, sin ponderar.')}''',
g_=f'''<p>El mejor modelo es el <b>ensamble 0,3·LightGBM + 0,7·B1</b>: WMAE promedio <b>${n(mo(E))}</b> (corte A ${n(b_["A"])} y corte B ${n(b_["B"])}). Lo sigue B1 solo (${n(mo("B1 · Naive estacional SVD + nivel"),0)}), luego LightGBM (${n(mo("A · LightGBM"),0)}) y Prophet (${n(mo("B2 · Prophet jerárquico"),0)}). El naive del año pasado tiene ${n(mo("Ref. 1 · Naive estacional (t-52)"),0)} y el promedio histórico actual ${n(mo("Ref. 0 · Promedio histórico"),0)}. El ensamble reduce el error un <b>{n(b_["Mejora vs promedio histórico (%)"])}%</b> contra la práctica actual.</p>''',
h=f'''<p><b>Recomendación: reemplazar el promedio histórico por el ensamble.</b> Con las filas de este archivo, el error por fila baja casi a la mitad. Dos cuidados: (1) el error en feriados sigue siendo el más alto (${n(mfB,0)} por fila en el corte B contra ≈${n(mnB,0)} en normales); (2) la nota es de validación, no del test real, así que conviene medir el error real mes a mes y reentrenar cada cierto tiempo.</p>'''))
partes.append(sec('parte-2', 'Parte 2 · Pronosticar y comprobar (20 puntos)', '<p class="muted">Tres preguntas: 2.1 vale 5 puntos, 2.2 vale 10 y 2.3 vale 5.</p>' + '\n'.join(P2)))

P3 = []
pm = perm['promedio']
dg = abl.loc['Sin Desempleo ni Precio_Combustible']; rz = abl.loc['Completo (semilla 7) → ruido']; ni = abl.loc['Sin ninguna exógena (ni Temp. ni IPC)']
cC = ablC.loc['Sin promociones']; cR = ablC.loc['Con promociones (semilla 7) → ruido']
efp = pvn['efecto_promos_%'].mean()
# ---------------- 3.1 ----------------
P3.append(preg('p31', '3.1 Combustible y desempleo (7 pts): ¿conviene usar alguno?',
a=f'''<p>Decidir, con evidencia, si las variables <b>Precio_Combustible</b> y <b>Desempleo</b> deberían usarse para pronosticar las ventas o dejarse fuera.</p>''',
b=f'''<p>Cada variable que entra al modelo hay que conseguirla y mantenerla para el futuro (¿cuál será el desempleo de octubre de 2012?). Si no mejora el pronóstico, es costo sin beneficio. Y peor: puede hacer que el modelo parezca bueno en el pasado sin serlo hacia adelante.</p>''',
c=f'''<ol><li><b>Importancia «gain» de LightGBM:</b> cuánto «usó» el modelo cada variable al armar sus árboles.</li>
<li><b>Permutación:</b> desordenar al azar los valores de una variable en la validación y ver cuánto sube el error. Si sube poco, el modelo no la necesitaba.</li>
<li><b>Ablación:</b> reentrenar el modelo <em>sin</em> esas variables y ver si el error empeora.</li>
<li><b>Calibrar el ruido:</b> repetir el modelo completo con otra semilla (7 en vez de 42). Una diferencia del tamaño de ese cambio es solo azar.</li></ol>''',
d=f'''{MATH_PERM}
<p><b>Símbolos:</b> <i>I<sub>G</sub></i> = importancia por permutación del grupo de variables <i>G</i>, en dólares de WMAE. <i>X</i> = la tabla de validación; <i>X<sub>G permutado,r</sub></i> = la misma tabla con las columnas de <i>G</i> desordenadas al azar en la repetición <i>r</i>. <i>R</i> = 3 repeticiones. Es el WMAE «con la variable estropeada» menos el WMAE original, promediado.</p>
{ej_("el modelo tiene WMAE 1.880 en validación. Desordeno la columna Desempleo y el WMAE pasa a 1.925: importancia = +45. Desordeno el Calendario y pasa a 3.360: importancia = +1.480. Conclusión: el modelo depende mucho más del calendario que del desempleo.")}
<p>Con datos reales (promedio de A y B): Identidad tienda-depto <b>+{n(pm["Identidad tienda-depto"],0)}</b>; Calendario/feriados <b>+{n(pm["Calendario/feriados"],0)}</b>; Temperatura +{n(pm["Temperatura"],0)}; IPC +{n(pm["IPC"],0)}; Desempleo <b>+{n(pm["Desempleo"],0)}</b>; Precio_Combustible <b>+{n(pm["Precio_Combustible"],0)}</b> (dólares de WMAE).</p>''',
e=py(anotar(tramo("ABLACIONES = {", "abl = pd.DataFrame(abl)"), {"'Completo (semilla 7)": "mismo modelo con otra semilla = medida del ruido", "'Sin Desempleo ni Precio_Combustible'": "ablación: se quitan estas dos variables", "p = predecir_lgb(entrenar_lgb(trn, LGB_PARAMS, feats, seed)": "reentrena sin las variables y pronostica el corte", "fila['WMAE_' + c] =": "WMAE del corte A o B"}), "Código: ablación (notebook)") + fna("perm_wmae", {"idx = rng.permutation(len(x))": "orden al azar de las filas", "x[col] = x[col].values[idx]": "desordena la columna: rompe su relación con la venta", "subidas.append": "cuánto sube el WMAE por haberla desordenado"}, "Código: importancia por permutación") + figa("fig_3_1_exogenas", {"a = pd.read_csv": "tabla de ablación", "d.plot.barh": "barras del cambio del WMAE al quitar variables", "ax[1].set_xscale('symlog'": "escala logarítmica para ver juntas importancias muy distintas"}),
f=f'''<figure class="nr-chart"><h3>Ablación y permutación: qué pasa cuando se quitan o se desordenan las variables</h3>{img("p_3_1_exogenas.png", "Ablación y permutación de variables exógenas", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) <b>una barra a la izquierda del cero significa que el error baja</b> al quitar las variables. Quitar Desempleo y Combustible no empeora nada (LightGBM solo mejora ${n(abs(dg["Δ vs completo"]),0)}; en el ensamble el cambio, {n(dg["Δ ensamble vs completo"],1)} dólares, es del tamaño del ruido de semilla, {n(rz["Δ ensamble vs completo"],1)} dólares). (derecha, escala logarítmica) la identidad tienda-departamento y el calendario dominan; Desempleo y Combustible casi no cuentan.</small></figcaption></figure>
<figure class="nr-chart"><h3>Importancia «gain» y por permutación</h3>{img("08_importancia_variables.png", "Importancia de variables", 1250)}
<figcaption><small><b>Fíjate en:</b> el «gain» del Desempleo ({n(imp.loc["Desempleo","gain_%"])}%) y del combustible ({n(imp.loc["Precio_Combustible","gain_%"])}%) parece alto, pero es engañoso: son casi constantes por tienda y época, así que el árbol las usa como una «etiqueta de tienda». Cuando se desordenan, no pasa nada. Por eso se contrastan las dos medidas.</small></figcaption></figure>
{tabla(perm_t, 'Alza del WMAE (en $) al desordenar cada grupo de variables, en validación.')}
{tabla(abl_t, 'Ablación: WMAE al reentrenar sin variables. Δ negativo = el modelo mejora al quitarlas.')}''',
g_=f'''<p><b>No conviene usarlas.</b> (1) Desordenarlas casi no mueve el error (+{n(pm["Desempleo"],0)} y +{n(pm["Precio_Combustible"],0)} dólares contra +{n(pm["Calendario/feriados"],0)} del calendario). (2) Quitarlas <b>no empeora</b> el modelo: LightGBM mejora {n(abs(dg["Δ vs completo"]),0)} y el ensamble cambia {n(dg["Δ ensamble vs completo"],1)}, dentro del ruido ({n(rz["Δ ensamble vs completo"],1)}). (3) Quitar las <b>cuatro</b> variables económicas y de clima (también temperatura e IPC) sí empeora algo (+{n(ni["Δ ensamble vs completo"],0)} en el ensamble), lo que sugiere que la temperatura o el IPC aportan un poco; esas conviene dejarlas.</p>''',
h=f'''<p>Dejo <b>Desempleo y Precio_Combustible fuera</b> del modelo final de decisión: menos datos que mantener y ningún costo en precisión. Importante: esto <em>no prueba que la economía no influya en las ventas</em>; dice que, <b>con estos datos y este horizonte</b> (semanas dentro de dos años), no ayudan a pronosticar. Para estudiar el efecto del desempleo habría que mirar varios años y regiones.</p>'''))

# ---------------- 3.2 ----------------
P3.append(preg('p32', '3.2 Promociones y Navidad (8 pts): ¿causaron el aumento?',
a=f'''<p>Decidir si las promociones explican el aumento de ventas de fin de año, o si es simplemente Navidad, y qué se haría con el presupuesto de promociones.</p>''',
b=f'''<p>Si cada promoción «sube» las ventas pero el aumento ocurre igual por calendario, el descuento regala margen: se vende lo mismo a menor precio. Entender cuánto aportan las promociones sirve para decidir <b>cuándo gastarlas</b>.</p>''',
c=f'''<ol><li><b>Elegir el corte correcto.</b> Los cortes A y B no ven promociones (empiezan en 2011-11-11), así que uso el <b>corte C</b> (origen 2012-02-03) donde sí hay.</li>
<li><b>Comparar dos modelos:</b> con promociones y sin promociones, y medir si el WMAE empeora (incluyendo el ruido de una segunda semilla).</li>
<li><b>Contrafactual:</b> con el mismo modelo, pronosticar cada semana de nov-2011 a ene-2012 dos veces: con las promociones reales y con las promociones puestas en 0. La diferencia es «lo que aportan las promociones».</li>
<li><b>Comparar</b> ese aporte con el aumento por calendario (venta de la semana menos una semana típica).</li></ol>''',
d=f'''{MATH_CF}
<p><b>Símbolos:</b> Δ<sub>promo</sub>(<i>t</i>) = aporte de las promociones en la semana <i>t</i>, en dólares de toda la cadena. <i>s</i>, <i>d</i> = tienda y departamento (se suma sobre todos). <i>f̂</i>(<i>x</i>) = el pronóstico del modelo con las variables reales; <i>f̂</i>(<i>x</i> | Promo = 0) = el pronóstico del mismo modelo con las promociones apagadas.</p>
{ej_("para la tienda 1, depto 3, el modelo pronostica $10.500 con las promociones reales y $10.200 con todas en 0. Aporte = 10.500 − 10.200 = $300. Se suman esos aportes de todas las filas de la semana: ese es Δ<sub>promo</sub>.")}
<p>Con datos reales: en la semana previa a Navidad (2011-12-23) la venta fue de ${n(pn.venta_real/1e6,1)} MM; el aumento sobre una semana típica fue <b>{n(pn.alza_vs_semana_tipica/1e6,1)} MM</b> y las promociones aportan <b>{n(pn.efecto_promos/1e6,2)} MM</b> ({n(pn["efecto_promos_%"],2)}% de la venta de esa semana).</p>''',
e=py(anotar(tramo("# Contrafactual:", "sem.to_csv("), {"ventana = trnC": "las semanas desde que hay promociones registradas", "p_real = predecir_lgb": "pronóstico con las promociones reales", "sin[PROMOS] = 0.0": "se ponen las promociones en 0 (y sus indicadores)", "ventana['efecto_promos']": "efecto = pronóstico real − pronóstico sin promociones", "base_normal = ": "venta de una semana típica (mediana de semanas sin eventos)", "sem['alza_vs_semana_tipica']": "aumento de calendario = venta − semana típica"}), "Código: contrafactual de promociones (notebook)") + figa("fig_3_2_promos", {"s = pd.read_csv": "aporte semanal de promociones vs alza de calendario", "(s[['alza_vs_semana_tipica'": "barras rojas = alza de calendario; amarillas = aporte de promociones", "c[['Δ LightGBM vs con promos'": "barras del cambio del WMAE al quitar promociones"}),
f=f'''<figure class="nr-chart"><h3>Aporte de promociones vs aumento por calendario, y qué pasa al quitarlas</h3>{img("p_3_2_promos.png", "Promociones vs calendario", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) las barras <b>rojas (calendario)</b> son enormes en Thanksgiving (11-25), en 12-09, 12-16 y sobre todo en 12-23; las <b>amarillas (promociones)</b> casi no se ven, y en algunas semanas son negativas. (derecha) quitar las promociones empeora el WMAE de LightGBM en +{n(cC["Δ LightGBM vs con promos"],0)} dólares, contra +{n(cR["Δ LightGBM vs con promos"],0)} de ruido de semilla: el efecto existe pero es pequeño.</small></figcaption></figure>
<figure class="nr-chart"><h3>Aporte de promociones vs calendario, semana a semana</h3>{img("09_promos_vs_navidad.png", "Promociones vs Navidad", 1250)}
<figcaption><small><b>Fíjate en:</b> cada par de barras es una semana (de izquierda a derecha, desde 2011-11-11). Las <b>rojas</b> son el aumento por calendario y tienen dos peaks enormes: Thanksgiving y la semana previa a Navidad. Las <b>amarillas</b> son el aporte estimado de las promociones: casi invisibles. Cuando una barra amarilla sale negativa, es el modelo siendo impreciso, no que la promoción reste ventas.</small></figcaption></figure>
{tabla(ablC, 'Corte C: con y sin promociones. Δ positivo = el modelo empeora sin promos. La fila «ruido» es el mismo modelo con otra semilla.')}
{tabla(pvn_t, 'Aporte estimado de las promociones vs aumento de calendario, por semana (MM = millones de $).', {'Aporte promos (%)': 2, 'Venta real (MM)': 2, 'Aporte promos (MM)': 2, 'Alza vs semana típica (MM)': 2})}
{tabla(ipromo, 'Importancia (gain %) de cada promoción en el modelo del corte C.', {'gain_% monto': 2, 'gain_% indicador activa': 2, 'gain_% total': 2})}''',
g_=f'''<p><b>Las promociones no explican el aumento de Navidad; el calendario sí.</b> Las promociones aportan en promedio ≈{n(efp)}% de la venta semanal, y en la semana previa a Navidad {n(pn.efecto_promos/1e6,2)} MM frente a un aumento total de {n(pn.alza_vs_semana_tipica/1e6,1)} MM. Sin promociones el WMAE de LightGBM empeora {n(cC["Δ LightGBM vs con promos"],0)} dólares (ruido: {n(cR["Δ LightGBM vs con promos"],0)}) y el del ensamble {n(cC["Δ ensamble vs con promos"],0)} (ruido: {n(cR["Δ ensamble vs con promos"],1)}): efecto real, pero chico.</p>''',
h=f'''<p><b>Qué haría:</b> no usar descuentos fuertes en diciembre (la gente compra igual), mover parte del presupuesto a semanas valle y <b>medir con tiendas control</b>: dejar algunas tiendas sin la promoción para comparar. <b>Límite:</b> hay una sola Navidad con datos de promociones, así que estas cifras son <em>asociaciones del modelo</em>, no una prueba de causalidad.</p>'''))

# ---------------- 3.3 ----------------
P3.append(preg('p33', '3.3 Super Bowl, tiendas B (10 pts): ¿dónde reviso disponibilidad primero?',
a=f'''<p>Para las <b>17 tiendas tipo B</b> y la semana del Super Bowl, decidir <b>en qué departamentos conviene reforzar el stock y la exhibición</b>, con un criterio explícito y números para cada uno.</p>''',
b=f'''<p>Reforzar todo es caro (capital inmovilizado, merma). Reforzar poco genera quiebres de stock justo en una semana de peso 5. Hay que priorizar: <b>dónde se vende más</b> y <b>dónde la demanda se dispara más</b>.</p>''',
c=f'''<ol><li><b>Medir el evento:</b> para cada departamento, venta de la semana Super Bowl (promedio de 2010, 2011 y 2012) contra las 4 semanas vecinas (2 antes y 2 después).</li>
<li><b>Dos criterios para priorizar:</b> (i) por <em>volumen</em>: los que más venden esa semana; (ii) por <em>alza</em>: los que más suben respecto de su semana normal, entre los que se repiten los tres años y no son diminutos.</li>
<li><b>Pronosticar el Super Bowl 2013</b> (2013-02-08) con el modelo final.</li>
<li><b>Dimensionar el stock</b> con un «colchón de seguridad» según cuánto se equivocó el modelo el año anterior.</li>
<li><b>Volver al nivel normal</b> la semana siguiente para no quedar con exceso.</li></ol>''',
d=f'''{MATH_SS}
<p><b>Símbolos:</b> <i>S<sub>d</sub></i> = stock objetivo del departamento <i>d</i> (en dólares de venta). <i>ŷ<sub>d,SB2013</sub></i> = pronóstico del departamento para el Super Bowl 2013. <b>1,645</b> = el número que corresponde a un 95% de nivel de servicio en una curva normal. <i>σ<sub>d</sub></i> = cuánto se equivocó el modelo en el Super Bowl 2012: raíz de la suma de los errores al cuadrado de las tiendas B de ese departamento. <i>B</i> = conjunto de tiendas tipo B.</p>
{ej_("pronóstico de un departamento = $100.000. El modelo se equivocó el año pasado en σ = $8.000. Colchón = 1,645·8.000 = $13.160. Stock objetivo = 100.000 + 13.160 = <b>$113.160</b>. Con ese stock, se cubre la demanda aproximadamente 19 de cada 20 veces, si el error de este año se parece al del anterior.")}
<p>Con datos reales, depto 72: pronóstico ${n(pl72.pronostico_SB2013,0)}; error 2012 ${n(pl72.error_modelo_SB2012,0)}; colchón 1,645·{n(pl72.error_modelo_SB2012,0)} = ${n(pl72["stock_seguridad_95%"],0)}; stock objetivo = <b>${n(pl72.stock_objetivo_semana_SB,0)}</b>.</p>''',
e=py(anotar(tramo("B = tr[tr.Tipo == 'B'].copy()", "print('Tiendas tipo B:'"), {"B = tr[tr.Tipo == 'B']": "solo tiendas tipo B", "sem = B[B.Fecha == f]": "venta de la semana Super Bowl, por departamento", "vec = vec.groupby": "promedio de las 4 semanas vecinas", "sb['alza_%']": "alza = venta del evento ÷ venta vecina − 1 (en %)", "top_vol = ": "los 10 departamentos con más venta en el evento", "top_alza = ": "los que más suben en $, con venta normal > 20 mil y 3 años de datos"}), "Código: alza del Super Bowl por departamento (notebook)") + py(anotar(tramo("plan = f13.groupby('ID_Depto')", "plan.to_csv("), {"plan['stock_seguridad_95%']": "colchón = 1,645 × error del modelo en el SB 2012", "plan['stock_objetivo_semana_SB']": "stock objetivo = pronóstico + colchón", "plan['stock_post_evento (sem +1)']": "nivel de la semana siguiente: la venta normal escalada por el crecimiento esperado", "plan['criterio']": "«volumen» si está entre los 6 que más venden, «alza» si no"}), "Código: plan de stock (notebook)") + figa("fig_3_3_stock", {"top = sb.sort_values": "los 10 departamentos con más venta en el Super Bowl", "ax[0].bar(x - .2, top.venta_vecinas_media": "barra gris: semanas vecinas; barra verde: semana Super Bowl", "ax[1].bar(x - .27, pl.pronostico_SB2013": "azul: pronóstico 2013; verde: stock objetivo; naranja: nivel post-evento"}),
f=f'''<figure class="nr-chart"><h3>Venta del Super Bowl por departamento (izquierda) y plan de stock 2013 (derecha)</h3>{img("p_3_3_stock.png", "Super Bowl tipo B y plan de stock", 1250)}
<figcaption><small><b>Fíjate en:</b> (izquierda) la diferencia entre la barra verde (Super Bowl) y la gris (semanas vecinas) es el alza; el depto 72 destaca por volumen. (derecha) <b>azul = pronóstico</b>, <b>verde = stock objetivo</b> (pronóstico + colchón) y <b>naranja = nivel al que volver la semana siguiente</b>; la naranja es más baja para evitar exceso.</small></figcaption></figure>
<figure class="nr-chart"><h3>Detalle del análisis del Super Bowl, tiendas B</h3>{img("10_superbowl_tipoB.png", "Super Bowl tipo B detalle", 1250)}</figure>
{tabla(sbv, 'Los 8 departamentos con mayor venta en la semana del Super Bowl (17 tiendas B, promedio 3 años). $ por semana, suma de las 17 tiendas.', {'venta_SB_media': 0, 'venta_vecinas_media': 0})}
{tabla(sba, 'Departamentos con mayor alza en dólares (presentes los 3 años y con venta normal > $20 mil).', {'venta_SB_media': 0, 'venta_vecinas_media': 0, 'alza_abs_media': 0})}
{tabla(plan_t, 'Plan de stock para el Super Bowl 2013 (suma de las 17 tiendas B, en $ de venta, no en unidades).', {c_: 0 for c_ in plan_t.columns})}''',
g_=f'''<p><b>Revisar primero los departamentos 72, 38, 40, 2, 95 y 92</b> (los que más venden en esa semana) y <b>vigilar especialmente el 72 (+30%), el 1 (+57%) y el 67 (+73%)</b>, que suben los tres años seguidos. Para el Super Bowl 2013 (2013-02-08), el depto 72 necesita un stock objetivo de ≈${n(pl72.stock_objetivo_semana_SB/1e6,2)} MM (pronóstico ${n(pl72.pronostico_SB2013/1e6,2)} MM + colchón ${n(pl72["stock_seguridad_95%"]/1e6,2)} MM), y volver a ≈${n(pl72["stock_post_evento (sem +1)"]/1e6,2)} MM la semana siguiente.</p>''',
h=f'''<p><b>Decisión:</b> reforzar stock y exhibición en esos departamentos, con la mercadería recibida la semana anterior y un plan para bajar el nivel la semana siguiente. <b>Cuidado:</b> (1) hay solo tres Super Bowl observados, así que el colchón es una estimación gruesa; (2) todo está en <b>dólares de venta</b>, no en unidades: antes de pedir hay que traducir a unidades y descontar el stock que ya hay; (3) para los departamentos 1 y 67, que suben 57% y 73%, la incertidumbre de una sola semana es alta.</p>'''))
partes.append(sec('parte-3', 'Parte 3 · Convertir el resultado en una decisión (25 puntos)', '<p class="muted">Tres preguntas: 3.1 vale 7 puntos, 3.2 vale 8 y 3.3 vale 10.</p>' + '\n'.join(P3)))

# ---------------- Bonus ----------------
partes.append(sec('parte-4', 'Parte 4 · Bonus: submission.csv', f'''
<div class="nr-q">
<h4>a) Qué pide el enunciado, en simple</h4><p>Entregar un archivo <code>submission.csv</code> con el pronóstico de cada fila del test: una columna <code>Id</code> con el formato <code>Tienda_Depto_Fecha</code> y otra <code>Ventas_Semanales</code>.</p>
<h4>b) Por qué importa para el negocio</h4><p>Es el producto final: lo que se usa para pedir mercadería. Un formato mal armado (ids repetidos, filas faltantes) lo vuelve inservible.</p>
<h4>c) Cómo lo resolví, paso a paso</h4><ol><li>Reentrenar B1 y LightGBM con <b>todo</b> train (origen 2012-04-27).</li><li>Pronosticar las {n(TOT["n_test"],0)} filas de test y combinar 0,3·LightGBM + 0,7·B1.</li><li>Armar el Id y redondear a 2 decimales.</li><li>Comprobar con <code>assert</code> que no falta ni sobra ninguna fila, que los Id son únicos y que no hay vacíos.</li></ol>
<h4>d) La fórmula, símbolo por símbolo, con un ejemplo a mano</h4>{MATH_ENS}<p>Es la misma fórmula del ensamble (ver 2.2).</p>{ej_("para una fila cualquiera (inventada), LightGBM pronostica $20.000 y B1 $22.000: venta final = 0,3·20.000 + 0,7·22.000 = <b>$21.400</b>.")}
<h4>e) El código Python (con comentarios en lo importante)</h4>{py(anotar(tramo("sub = pd.DataFrame({'Id'", "print('submission.csv:'"), {"sub = pd.DataFrame({'Id'": "Id = Tienda_Depto_Fecha", "orden = ": "el orden exacto del archivo test.csv", "sub = sub.set_index('Id').loc[orden]": "reordena para que coincida con test.csv", "assert list(sub.columns)": "revisiones: columnas correctas, mismo número de filas, ids únicos y sin vacíos", "sub.to_csv": "guarda el archivo"}), "Código: construcción y validación del formato (notebook)")}
<h4>f) El gráfico: qué mirar</h4><figure class="nr-chart"><h3>Venta histórica y pronóstico del test (cadena completa, por semana)</h3>{img("11_pronostico_test.png", "Pronóstico del test", 1250)}
<figcaption><small><b>Fíjate en:</b> la línea <b>azul</b> (a la derecha) es el pronóstico del test: oscila entre ≈43 y ≈49 MM por semana, en línea con las mismas semanas (mayo a octubre) de 2010 y 2011. No hay peaks grandes porque el test no incluye Thanksgiving ni Navidad. Que la curva no se «salga» de lo histórico es una prueba de sensatez, no de exactitud.</small></figcaption></figure>
<h4>g) La respuesta</h4><p>Archivo de <b>{n(len(sub),0)} filas</b> (las mismas del test), Ids únicos y 0 nulos, verificado con <code>assert</code>. Ejemplo: <code>{sub.Id.iloc[0]},{sub.Ventas_Semanales.iloc[0]}</code>.</p>
<h4>h) Qué significa y qué decisión tomar</h4><p>Es el pronóstico listo para usar. Esperar un error algo mayor al de la validación (WMAE ${n(b_["WMAE promedio"],0)}): la validación es levemente optimista, y como el test no trae las ventas reales no se puede calcular su error con estos archivos.</p>
</div>'''))

partes.append(sec('reproducir', 'Cómo reproducirlo', '''
<p>El notebook <code>Tarea2_NorthRetail.ipynb</code> y los CSV originales en <code>data/raw/</code> se ejecutan de punta a punta con Kernel → Restart &amp; Run All
(librerías: pandas, numpy, scikit-learn, lightgbm, prophet, matplotlib y seaborn; versiones en <code>requirements.txt</code>). La corrida completa demora ≈25 minutos en 8 núcleos.
Todas las cifras de esta página salen de esa ejecución (LightGBM 4.7, Prophet 1.5, pandas 3.1, semilla 42); excepto los «ejemplos inventados», que se marcan como tales.</p>'''))


ids = {p.split('id="')[1].split('"')[0]: p for p in partes}
orden = ['resumen', 'como-leer', 'glosario', 'wmae', 'parte-1', 'parte-2', 'parte-3', 'parte-4', 'reproducir']
partes = [ids[k] for k in orden]
GL_FULL = ''.join(f'<div id="g-{k}" class="gl-item"><dt>{t}</dt><dd>{d}</dd></div>' for k, _, t, d in GLOS)
partes = [re.sub(r'<dl class="nr-gl">.*?</dl>', '<dl class="nr-gl">' + GL_FULL + '</dl>', p, flags=re.S) if 'id="glosario"' in p else p for p in partes]

def _plano(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip()
SKIP = {'a', 'code', 'pre', 'math', 'h1', 'h2', 'h3', 'h4', 'script', 'style', 'dt', 'dd', 'output', 'label', 'button', 'caption', 'th'}
def enlazar(partes):
    hechos = set(); out = []
    pats = []
    for k, pat, t, d in GLOS:
        fl = re.I if re.search('[a-záéíóúñ]', pat) else 0
        pats.append((k, re.compile(r'(?<![\w-])(' + pat + r')(?![\w-])', fl), d))
    for p in partes:
        if 'id="glosario"' in p:
            out.append(p); continue
        toks = re.split(r'(<[^>]+>)', p); prof = 0; res = []; marc = []
        for tk in toks:
            if tk.startswith('<'):
                m = re.match(r'<(/?)([a-zA-Z0-9]+)', tk)
                if m and m.group(2).lower() in SKIP and not tk.endswith('/>'):
                    prof += -1 if m.group(1) else 1
                    prof = max(prof, 0)
                res.append(tk); continue
            if prof == 0 and tk.strip():
                for k, rx, d in pats:
                    if k in hechos: continue
                    m = rx.search(tk)
                    if m:
                        hechos.add(k)
                        marc.append((k, m.group(1), d))
                        tk = tk[:m.start()] + '\x00' + str(len(marc) - 1) + '\x01' + tk[m.end():]
                for ix, (k, txt, d) in enumerate(marc):
                    tip = html.escape(_plano(d)[:230], quote=True)
                    tk = tk.replace('\x00' + str(ix) + '\x01', f'<a class="gl" href="#g-{k}" title="{tip}">' + txt + '</a>')
                marc = []
            res.append(tk)
        out.append(''.join(res))
    return out, hechos
partes, GL_USADOS = enlazar(partes)
print('glosario: terminos', len(GLOS), 'enlazados', len(GL_USADOS), 'sin uso', [k for k, *_ in GLOS if k not in GL_USADOS])

nav = ''.join(f'<a href="#{a}">{b}</a>' for a, b in [('resumen', 'Resumen'), ('como-leer', 'Cómo leer'), ('glosario', 'Glosario'), ('wmae', 'WMAE'), ('parte-1', 'Parte 1 (15 pts)'), ('parte-2', 'Parte 2 (20 pts)'), ('parte-3', 'Parte 3 (25 pts)'), ('parte-4', 'Bonus'), ('nr-calcula', 'Calculadora')])
plantilla = open('base_head.html', encoding='utf-8').read()
out = plantilla.replace('/*PYG*/', CSS_PYG).replace('<!--NAV-->', nav) + '\n'.join(partes) + open('base_foot.html', encoding='utf-8').read()
open('northretail_tarea2.html', 'w', encoding='utf-8').write(out)
print('ok', len(out))
