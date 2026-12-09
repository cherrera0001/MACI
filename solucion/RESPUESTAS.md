# Tarea 2 · Analítica de Datos: NorthRetail (predicción de demanda y promociones)

Respuestas pregunta por pregunta. Todas las cifras salen de `Tarea2_NorthRetail.ipynb`, ejecutado completo de principio a fin.
Las tablas están en `outputs/tablas/` y los gráficos en `outputs/figuras/`.

**Datos:** train con 344.667 filas (2010-02-05 a 2012-04-27, 117 semanas, 45 tiendas, 81 departamentos, 3.313 series), test con 76.903 filas
(2012-05-04 a 2012-10-26, 26 semanas), exógenas con 8.190 filas (hasta 2013-07-26) y 45 tiendas (22 A, 17 B, 6 C). No hay claves duplicadas y
`Es_Feriado` coincide entre train y exógenas. En test hay 39 filas (18 series) que no existen en train.

---

## Parte 1 · Limpieza y EDA

### 1.1 Dataset maestro (2 pts)
Se apilan train y test (columna `Conjunto`) y se unen por la izquierda con las exógenas (`ID_Tienda`, `Fecha`) y con `info_tiendas` (`ID_Tienda`).
Resultado: **`data/processed/consolidated_dataset.csv`, con 421.570 filas y 30 columnas**. El único nulo que queda es `Ventas_Semanales` en las filas de test.
También se agregan variables de calendario (`Semana`, `Mes`, `Dias_a_Navidad`, `Semana_PreNavidad`, `Semana_PreThanksgiving`, `Evento`) e indicadores `Promo_k_activa`.

### 1.2 Distribución y atípicos (3 pts)
- La distribución es muy asimétrica (asimetría 3,37): media 16.011, mediana 7.639, p99 107.435 y máximo 693.099. Hay 1.017 ventas negativas (0,3%, devoluciones) y 62 ceros.
  Se conservan porque son reales y forman parte del target.
- El 60,5% del 0,1% de semanas más altas cae en noviembre-diciembre, sobre todo en los departamentos 92, 72 y 7. Son peaks de temporada, no errores.
- **Departamentos atípicos:**
  - El 99 tiene un peak ≈3.052 veces su mediana en Thanksgiving 2011, y el 77 también se dispara en Thanksgiving.
  - El 72 tiene su máximo en el Black Friday (CV 0,56).
  - El 7, el 59 y el 18 son de Navidad.
  - El 47 tiene venta media negativa (38,6% de sus semanas son negativas), y el 78 (14,5%) y el 77 (9,3%) tienen muchas devoluciones.
  - El 65 existe en 1 sola tienda, el 39 en 4 y el 43 en 5.
- **Tiendas atípicas:**
  - La 10 (tipo B) vende como una tipo A (1,93 MM/semana).
  - La 33 y la 36 son tipo A con tamaño de tipo C (~39.700).
  - La 35 cae −24,1% interanual (z = −3,5) y la 36 cae −17,1%.
- Figuras: `01_distribucion_ventas.png` y `02_atipicos.png`.

### 1.3 Nulos en Promo_1..Promo_5 (5 pts)
- **Estrategia:** nulo = no hubo campaña, así que se imputa **0 más el indicador `Promo_k_activa`**. No se usa media ni mediana, porque inventaría descuentos que no ocurrieron.
  Se conservan los pocos montos negativos (4, 25, 13, 0 y 2 según la promoción), porque son ajustes del negocio.
- **Hallazgo clave:** no hay **ningún** dato de promoción antes del **2011-11-11** en ninguna tienda, y desde esa fecha la cobertura es de 72% a 100%.
  Eso indica que antes no se registraban. El efecto de las promociones solo se puede aprender con ~6 meses (nov-2011 a abr-2012).
  Se tuvo en cuenta en la Parte 3 (corte C).
- `IPC` y `Desempleo` solo tienen nulos entre may y jul de 2013, fuera de train y test, así que no hubo que imputarlos.
- Figura: `03_cobertura_promos.png`.

### 1.4 Estacionalidad: feriado vs normal (5 pts)

| Evento | Fechas Es_Feriado | vs semana normal | vs ±2 semanas vecinas |
|---|---|---|---|
| Super Bowl | 2010-02-12, 2011-02-11, 2012-02-10 | +3,6% | +6,0% |
| Labor Day | 2010-09-10, 2011-09-09 (test: 2012-09-07) | −1,4% | +3,6% |
| Thanksgiving | 2010-11-26, 2011-11-25 | **+41,3%** | **+33,5%** |
| Navidad | 2010-12-31, 2011-12-30 | −7,7% | **−23,2%** |

- La semana marcada como "Navidad" es la **posterior** a Navidad. El verdadero peak está en la semana previa (2010-12-24: **+72,7%**; 2011-12-23: **+64,3%**), que **no** viene marcada.
  Por eso se crearon `Semana_PreNavidad` y `Dias_a_Navidad`.
- A nivel fila, las semanas feriado promedian 17.118 contra 15.918 en las normales.
- Figuras: `04_estacionalidad.png` y `05_feriados_vs_normal.png`.

---

## Parte 2 · Modelado

### 2.1 Validación temporal (5 pts)
Se usa un origen fijo y un horizonte de 26 semanas, igual que el test, sin usar ninguna venta posterior al origen:
- **Corte A:** entrena hasta 2011-04-29 y valida 2011-05-06 a 2011-10-28. Es la misma época que el test e incluye Labor Day.
- **Corte B:** entrena hasta 2011-10-28 y valida 2011-11-04 a 2012-04-27. Incluye Thanksgiving, Navidad y Super Bowl.

Los hiperparámetros se eligen por el WMAE promedio de los dos cortes.

### 2.2 Modelos e hiperparámetros (10 pts)
- **Modelo B1, naive estacional suavizado por SVD con ajuste de nivel (serie de tiempo):** grilla k ∈ {sin SVD, 4, 8, 12, 20} × α ∈ {0; 0,25; 0,5; 0,75; 1}. Mejor: **k=8, α=0,5**.
- **Modelo B2, Prophet jerárquico** (un Prophet por tienda con feriados y desagregación por participación del departamento): grilla de `changepoint_prior_scale` {0,01; 0,05} ×
  `seasonality_mode` {aditivo, multiplicativo} × mezcla de participaciones {0,5; 0,75; 1}. Mejor: **0,01, multiplicativo, 0,75**.
- **Modelo A, LightGBM:** target normalizado por la escala de la serie, pérdida L1 y pesos 5 en feriados, para optimizar el WMAE directamente. Búsqueda aleatoria de 6 combinaciones.
  Mejor: num_leaves=255, learning_rate=0,08, n_estimators=1500, min_child_samples=20, colsample=0,8, subsample=0,7, reg_lambda=1.
- **Ensamble:** 0,3·LightGBM + 0,7·B1. El peso se eligió con una grilla de 0 a 1.

### 2.3 Tabla WMAE (5 pts)

| Modelo | WMAE corte A | WMAE corte B | **Promedio** | Mejora vs promedio histórico |
|---|---|---|---|---|
| **Ensamble A + B1** | **1.465,4** | **1.795,9** | **1.630,7** | **49,3%** |
| B1 · Naive estacional SVD + nivel | 1.486,5 | 1.904,8 | 1.695,7 | 47,3% |
| A · LightGBM | 1.756,5 | 2.008,6 | 1.882,6 | 41,5% |
| B2 · Prophet jerárquico | 1.680,9 | 2.086,2 | 1.883,5 | 41,4% |
| Ref. 1 · Naive estacional (t−52) | 1.759,0 | 2.102,0 | 1.930,5 | 40,0% |
| Ref. 0 · Promedio histórico (práctica actual) | 2.553,1 | 3.878,9 | 3.216,0 | — |

El mejor modelo es el **ensamble**: gana en ambos cortes. El peso y los hiperparámetros se eligieron con estos mismos cortes, así que el WMAE de validación es levemente optimista.

---

## Parte 3 · Innovación y decisiones

### 3.1 ¿Impactan el Desempleo y el Precio_Combustible? (7 pts)
**No de forma útil: el modelo se guía por la estacionalidad y por la identidad tienda-departamento.**
- **Gain:** Desempleo tiene 8,4% y Combustible 7,7%, pero ese gain es engañoso. Son casi constantes dentro de cada tienda y el árbol las usa como un código de tienda y época.
- **Permutación** (alza del WMAE en validación): Desempleo +45, Combustible +3, Calendario +1.481 e Identidad tienda-depto +18.384.
- **Ablación** (reentrenando):
  - **Sin Desempleo ni Combustible**, el WMAE del LightGBM **mejora** −86,4 (1.882,6 → 1.796,1).
  - En el ensamble cambia −14,6, del mismo orden que cambiar solo la semilla (−12,4 a −14,7).
  - Quitar *todas* las exógenas (también Temperatura e IPC) empeora un poco (+38,6 en LightGBM, +31,6 en el ensamble), porque esas dos funcionan como marcadores de región y época.
- La correlación interanual por tienda es débil y de signo variable: media −0,12 con desempleo y −0,17 con combustible, rango de −0,7 a +0,8.
- **Conclusión:** sin esas dos variables el resultado **no empeora**. Para pronosticar no hace falta proyectar variables macro.
- Figura: `08_importancia_variables.png`.

### 3.2 ¿Las promociones mueven la demanda frente a la Navidad? (8 pts)
Los cortes A y B no ven promociones registradas, así que se usó un **corte C**: entrena hasta 2012-02-03 y valida 2012-02-10 a 2012-04-27.
- **Ablación:** sin promociones, el WMAE empeora +52,4 en LightGBM (ruido de semilla 8,1) y +16,2 en el ensamble (ruido 0,2). Hay un efecto **real pero pequeño**.
- **Importancia:** las promociones suman 8,5% del gain. Promo_3 tiene 2,2%, Promo_2 2,0%, Promo_5 1,5%, Promo_1 1,5% y Promo_4 1,4%. Lo que pesa es el monto; el indicador "activa" casi no aporta.
- **Contrafactual** (mismas semanas sin promos): las promociones aportan en promedio ≈0,6% de la venta semanal (entre −2,4% y +2,1%).
- **Frente a Navidad:**
  - En la semana del 2011-12-23 la venta supera a una semana típica en **30,9 MM**, y las promociones aportan **0,63 MM (0,8%)**, unas 50 veces menos.
  - En Thanksgiving: alza de 20,5 MM contra 0,67 MM de promociones.
  - Dentro de la misma semana, el monto de promociones y la venta por m² no se correlacionan (r = −0,07).
- **Conclusión:** son marginales frente a la Navidad.
- **Recomendaciones:**
  - No descontar fuerte en diciembre.
  - Mover presupuesto a semanas valle (en enero de 2012 el efecto estimado fue ≈+1,5% a +2%).
  - Medir el retorno con tiendas control.
- Figura: `09_promos_vs_navidad.png`.

### 3.3 Super Bowl en tiendas tipo B: departamentos y stock (10 pts)
Tiendas B: 3, 5, 7, 9, 10, 12, 15, 16, 17, 18, 21, 22, 23, 25, 29, 35 y 45. Las cifras son la suma de las 17 tiendas, promedio de 2010 a 2012.
- **Mayor demanda en la semana SB:**
  - Depto 72: 1,27 MM (+30,5% vs semanas vecinas)
  - Depto 38: 1,03 MM (+10,8%)
  - Depto 40: 0,76 MM (+11,7%)
  - Depto 2: 0,72 MM (+12,8%)
  - Depto 95: 0,66 MM (+12,1%)
  - Depto 92: 0,56 MM (+11,8%)
- **Mayor alza propia del evento:** 72 (+292 mil $), 1 (+56,6%), 67 (+72,7%) y 18 (+111,5%, volátil).
- **Plan de stock para el SB 2013 (2013-02-08)**, con pronóstico del modelo final + 1,645 × error del modelo en el SB 2012 (servicio ≈95%):

| Depto | Pronóstico SB2013 | Stock seguridad | **Stock objetivo** | Stock post-evento |
|---|---|---|---|---|
| 72 | 1.276.725 | 67.142 | **1.343.867** | 983.188 |
| 38 | 1.067.244 | 54.591 | **1.121.835** | 977.602 |
| 40 | 790.449 | 17.916 | **808.365** | 714.153 |
| 2 | 757.193 | 26.160 | **783.353** | 678.393 |
| 95 | 699.951 | 18.093 | **718.044** | 634.217 |
| 92 | 683.843 | 49.715 | **733.559** | 620.069 |
| 1 (alza) | 394.071 | 14.440 | **408.511** | 263.198 |
| 67 (alza) | 177.982 | 9.909 | **187.891** | 106.579 |

- **Estrategia:**
  - Recibir la mercadería la semana anterior.
  - En los deptos de alza (1, 67, 72), subir el stock en el porcentaje histórico y reforzar la exhibición.
  - Volver al nivel base la semana siguiente para evitar sobrestock.
  - Recalibrar el colchón con la venta real.
- Figura: `10_superbowl_tipoB.png`.

---

## Parte 4 · Bonus: submission.csv
- Se reentrenan B1 y LightGBM con todo train (origen 2012-04-27) y se combinan 0,3·LightGBM + 0,7·B1.
- **`submission.csv`: 76.903 filas, columnas `Id,Ventas_Semanales`**, con Id = `Tienda_Depto_Fecha` (ej. `1_1_2012-05-04`), en el mismo orden de test.
  Ids únicos y sin nulos, verificado con assert en el notebook.
- Figura: `11_pronostico_test.png`.
