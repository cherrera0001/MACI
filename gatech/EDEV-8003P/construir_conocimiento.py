"""Arma conocimiento.json y el bloque de la guía entre los marcadores kb.

No publica ni hace push. La página sigue siendo un solo HTML: el JSON
también queda embebido para que funcione sin red.
"""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from registros_ampliados import ENRIQUECER, NUEVOS, _p

RAIZ = Path(__file__).resolve().parent
GUIA = RAIZ / "guia.html"
JSON = RAIZ / "conocimiento.json"
INI = "<!-- kb:inicio -->"
FIN = "<!-- kb:fin -->"

REGISTROS = [
    {
        "id": "KB-BIT-LUN",
        "titulo": "Lunes 7 · agenda del programa",
        "categoria": "bitacora",
        "tipo": "hecho",
        "estado": "agenda_pasada",
        "fecha": "2026-12-07",
        "sector": "formacion",
        "fuente": "Agenda del paquete de bienvenida, página del lunes",
        "url": "",
        "texto": "La agenda nombra desayuno, Half Baked, Business Model Canvas, descubrimiento de clientes con Alfredo Nárez, almuerzo en el hotel y Capstone Design Expo en el McCamish Pavilion de 16:00 a 18:00. El calendario ya pasó. No hay un registro personal de preguntas hechas ni de entrevistas.",
        "limitacion": "No se completa con una experiencia que no esté escrita.",
    },
    {
        "id": "KB-BIT-MAR",
        "titulo": "Martes 8 · agenda del programa",
        "categoria": "bitacora",
        "tipo": "hecho",
        "estado": "agenda_pasada",
        "fecha": "2026-12-08",
        "sector": "emprendimiento",
        "fuente": "Agenda del paquete de bienvenida, página del martes",
        "url": "",
        "texto": "La agenda nombra presentaciones, panel de Alex Rhodeen, el taller de financiamiento de Nakia Melecio, trabajo de descubrimiento con Alfredo y tours separados: Invention Studio para MIET y Kendeda para Ciencia de Datos. El calendario ya pasó. El cuadernillo de Nakia sí está en el repositorio; las respuestas del equipo no.",
        "limitacion": "El cuadernillo no prueba que el equipo lo haya llenado.",
    },
    {
        "id": "KB-BIT-MIE",
        "titulo": "Miércoles 9 · todavía programado al escribir esto",
        "categoria": "bitacora",
        "tipo": "hecho",
        "estado": "programada",
        "fecha": "2026-12-09",
        "sector": "formacion",
        "fuente": "Agenda del paquete de bienvenida, página del miércoles",
        "url": "",
        "texto": "08:30 presentación del descubrimiento, 09:15 liderazgo con Alex Rhodeen, tour AMBASSADOR con parada en Klaus, tarde separada (Andy Helm o Andrew Krejci y AI4OPT) y 15:30 descubrimiento con Brandy. Esta ficha describe la agenda, no un resultado ya observado.",
        "limitacion": "Pendiente de bitácora personal después de la jornada.",
    },
    {
        "id": "KB-ECO-01",
        "titulo": "La cadena que EI2 y VentureLab sí operan",
        "categoria": "ecosistema",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "transferencia",
        "fuente": "VentureLab about; ficha de Nakia en commercialization.gatech.edu; EI2 Global our-team",
        "url": "https://venturelab.gatech.edu/about-us",
        "texto": "VentureLab, desde 2001, acompaña startups salidas de investigación y declara más de 1.500 millones de dólares levantados por esas empresas en conjunto. EI2 Global diseña programas de ecosistema, descubrimiento de clientes y comercialización para universidades de otros países, incluida la UdeC. GaMEP entra cuando el problema ya está en una planta: prueba tecnología antes de comprarla. El Invention Studio entra cuando hay que fabricar un prototipo con estudiantes. ATDC, donde Alex Rhodeen fue catalyst hasta enero de 2026, selecciona y aconseja empresas de base tecnológica del estado. No son nombres sueltos: cada uno toma el proyecto en un momento distinto.",
        "limitacion": "El orden de esta cadena es una lectura de las funciones públicas, no un contrato entre las unidades.",
        "chile": "En Chile el equivalente está partido: ANID financia investigación, CORFO y los comités de desarrollo productivo empujan innovación empresarial, Sercotec apoya a empresas pequeñas. No existe una sola oficina universitaria que encadene descubrimiento, planta piloto y capital como EI2 más VentureLab más GaMEP.",
    },
    {
        "id": "KB-ECO-02",
        "titulo": "Biobío ya tiene un punto de contacto, no un modelo copiado",
        "categoria": "ecosistema",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "region",
        "fuente": "Ficha de Viviana Montenegro en innovate.gatech.edu",
        "url": "https://innovate.gatech.edu/wps-members/vivianna-montenegro/",
        "texto": "La ficha de EI2 registra una entrevista de Viviana en UdeC TV sobre el distrito de innovación del Biobío y una visita a IncubaUdeC y GearBox Concepción. Eso demuestra relación institucional. No demuestra que un mecanismo de Georgia Tech ya opere en Ñuble o en el Biobío.",
        "limitacion": "Ñuble no aparece en esa ficha.",
        "chile": "Oportunidad: usar la relación ya existente para un piloto de descubrimiento de clientes con una empresa de la región, no para abrir una réplica del ATDC.",
    },
    {
        "id": "KB-KEN-E",
        "titulo": "Kendeda · ciclo de energía, cifras con periodo",
        "categoria": "kendeda",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2025",
        "sector": "energia",
        "fuente": "Energy Petal LBC 3.1 y 2025 Annual Report, livingbuilding.gatech.edu",
        "url": "https://livingbuilding.gatech.edu/2025-annual-report",
        "texto": "Capacidad instalada: 330 kW DC, 917 paneles SunPower. Diseño: más de 400.000 kWh al año y una batería de 111 kWh. Año 2025, medición del propio edificio: produjo 428.219 kWh y consumió 268.757 kWh, un 159 % de su consumo. El informe dice que al hacer el análisis de 2025 refinó el método de los años anteriores. El excedente vuelve a la red del campus. El requisito Living Building es generar al menos 105 % sin combustión en el sitio.",
        "limitacion": "150–200 % es el rango que el edificio publica para la variación estacional, no el dato de un mes. 75 % menos que el promedio nacional de edificios universitarios es otra comparación, con otra base, y no se suma al 159 %.",
    },
    {
        "id": "KB-KEN-A",
        "titulo": "Kendeda · ciclo del agua",
        "categoria": "kendeda",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "agua",
        "fuente": "Water Petal, livingbuilding.gatech.edu",
        "url": "https://livingbuilding.gatech.edu/living-building-challenge/water-petal",
        "texto": "La lluvia de los paneles, la cubierta y el techo verde va a una cisterna de 50.000 galones en el subterráneo. El sitio dice que el sistema captura cerca del 41 % de la escorrentía anual de techo y que el 59 % restante sale de la cisterna hacia el manejo de aguas lluvia del predio. Hay dos estanques de 1.500 galones con agua potable de la ciudad de Atlanta, rellenados a mano abriendo una válvula. El edificio declara seguir siendo neto positivo en agua porque infiltra más lluvia de la que consume, incluso usando agua municipal. La ficha About habla de unas 15 veces más agua infiltrada que la necesaria para operar: es la afirmación del proyecto, no una serie mensual reproducida aquí.",
        "limitacion": "No hay en esta página una cifra verificada de litros consumidos por persona ni del sistema de inodoros.",
    },
    {
        "id": "KB-KEN-M",
        "titulo": "Kendeda · materiales y residuos",
        "categoria": "kendeda",
        "tipo": "pendiente",
        "estado": "pendiente",
        "fecha": "",
        "sector": "materiales",
        "fuente": "About, livingbuilding.gatech.edu",
        "url": "https://livingbuilding.gatech.edu/about",
        "texto": "La certificación LBC 3.1, otorgada en marzo de 2021 sobre el periodo 1 de diciembre de 2019 a 30 de noviembre de 2020, exige materiales responsables y que el edificio trate sus aguas residuales en el sitio. En septiembre de 2021 fue el primer proyecto de Georgia con LEED Zero Water y en diciembre de 2021 el primero con LEED Zero Energy. No se copia aquí un porcentaje de material recuperado porque esta iteración no contrastó esa cifra en la fuente primaria.",
        "limitacion": "Pendiente: porcentaje de salvamento, lista de materiales y balance de residuos con unidad y año.",
    },
    {
        "id": "KB-KEN-CL",
        "titulo": "Kendeda no se trasplanta a Chile por tener un sello",
        "categoria": "kendeda",
        "tipo": "inferencia",
        "estado": "propuesta",
        "fecha": "",
        "sector": "energia",
        "fuente": "Cifras anteriores, más la diferencia de clima y de red",
        "url": "https://livingbuilding.gatech.edu/about",
        "texto": "Un edificio chileno con LEED o CES no está, por eso, en la situación del Kendeda. Atlanta y el centro-sur de Chile no tienen la misma lluvia, la misma tarifa ni la misma red. Lo transferible es el método: medir generación y consumo por separado, publicar el año, y no confundir capacidad instalada con kilowatts-hora reales.",
        "chile": "Experimento mínimo: en un edificio público de Ñuble o del Biobío, separar durante 30 días la generación fotovoltaica medida y el consumo del mismo medidor, y publicar ambas series. Hipótesis: hoy se reporta la potencia instalada y no el balance anual.",
        "hipotesis": "Sin las dos series, un edificio se declara eficiente con el dato equivocado.",
        "experimento": "30 días, dos medidores, una tabla pública.",
        "metrica": "kWh generados y kWh consumidos del mismo periodo, con la fuente del medidor.",
    },
    {
        "id": "KB-BLU-01",
        "titulo": "Blu · problema, cliente y mecanismo, en los dos idiomas",
        "categoria": "blu",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "salud",
        "fuente": "README de github.com/cherrera0001/blu, leído el 9 de diciembre de 2026",
        "url": "https://github.com/cherrera0001/blu",
        "texto": "El problema que el repositorio fija: las personas quieren mejorar su salud y les cuesta convertir la intención en un hábito que se sostenga. Cliente inicial: adultos con intentos repetidos que no se mantuvieron. Propuesta: Blu ayuda a convertir intenciones en hábitos mediante acciones pequeñas adaptadas a la vida diaria. Mecanismo propuesto: enganchar una acción pequeña a una rutina que ya existe, aprender de lo que la persona reporta y ajustar la siguiente acción. English: Blu helps turn health intentions into repeatable habits by attaching a small action to an existing routine and adapting the next step. El README dice que es un prototipo, que no promete longevidad ni atención clínica, que el chat es determinista y que las preferencias viven en el navegador.",
        "limitacion": "Need, want y journey todavía no están medidos con entrevistas de esta inmersión. Los cuatro pilares (alimentación, movimiento, conexión, propósito) son un marco, no evidencia de que Blu alargue la vida.",
    },
    {
        "id": "KB-BLU-02",
        "titulo": "La brecha intención-conducta es literatura, no un resultado de Blu",
        "categoria": "blu",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2010",
        "sector": "salud",
        "fuente": "Lally, van Jaarsveld, Potts y Wardle, European Journal of Social Psychology, 2010, 40(6), 998-1009",
        "url": "https://doi.org/10.1002/ejsp.674",
        "texto": "En 96 voluntarios que eligieron una conducta nueva, el tiempo hasta la automaticidad tuvo una mediana de 66 días y un rango de 18 a 254. Sirve para no prometer un hábito en una semana. No mide a los usuarios de Blu: Blu no tiene ese experimento.",
        "hipotesis": "Si Blu solo recuerda y no baja la fricción de la acción, la repetición no aumenta.",
        "experimento": "Dos semanas, una sola acción anclada a una rutina ya existente, registro diario de si ocurrió. Grupo de comparación: el mismo recordatorio sin ancla.",
        "metrica": "Días con la acción hecha, sobre 14. No se mide longevidad.",
    },
    {
        "id": "KB-CIB-01",
        "titulo": "SSLab, Atlantis y OSS-CRS",
        "categoria": "ciber",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2026-08",
        "sector": "ciberseguridad",
        "fuente": "taesoo.kim; noticia Georgia Tech del 21 de abril de 2026; USENIX WOOT 2026",
        "url": "https://www.usenix.org/conference/woot26/presentation/chin",
        "texto": "Taesoo Kim dirige el Systems Software and Security Lab y es profesor de la School of Cybersecurity and Privacy; su oficina pública está en CODA. Team Atlanta ganó el DARPA AI Cyber Challenge. Atlantis es su cyber reasoning system; el repositorio Team-Atlanta/aixcc-afc-atlantis declara licencia MIT. OSS-CRS, liderado por SSLab con Andrew Chin como responsable de programa, es un marco para correr esos sistemas fuera de la nube de la competencia. El paper de WOOT 2026 reporta que, usando Atlantis dentro de OSS-CRS, encontraron 7 bugs antes desconocidos, uno de severidad alta, en 6 proyectos de OSS-Fuzz. OSS-CRS fue aceptado como sandbox en el grupo de AI/ML Security de OpenSSF.",
        "limitacion": "Eso no es una auditoría de 15 minutos ni una capacidad de CertEngine. El paso de 15 días a 15 minutos queda como objetivo de investigación, no como resultado.",
        "chile": "Experimento para Auditoria-CS-IA: tomar un repositorio propio, correr una herramienta ya licenciada de descubrimiento, y guardar el hallazgo, el comando y quién lo confirmó. Sin eso no hay transferencia, hay un relato.",
    },
    {
        "id": "KB-IND-01",
        "titulo": "Methotic · lo que la empresa dice que hace",
        "categoria": "industria",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2026-12-09",
        "sector": "salud",
        "fuente": "https://methotic.ai/ y ficha Southeast Venture Showcase de RIF Robotics",
        "url": "https://methotic.ai/",
        "texto": "Methotic, antes RIF Robotics, construye PacR: la persona inspecciona el instrumental y lo pone en una superficie; la visión artificial lo identifica por tipo y tamaño; un brazo arma la bandeja según la lista de conteo. El sitio dice que 1 de cada 4 cirugías se atrasa por errores de instrumental y que PacR no reemplaza al técnico. La ficha del showcase lo sitúa en Georgia Tech, con piloto junto a Wellstar y un modelo de suscripción. Kevin DeMarco aparece como CEO y Sergio García-Vergara como CTO en sus perfiles públicos.",
        "limitacion": "Las cifras de 51 millones de cirugías y de miles de millones en costos están en la ficha del showcase, no reauditadas aquí. No son un caso chileno.",
        "chile": "Aplicación hipotética, no capacidad de Methotic en Chile: el mismo patrón (ver, contar, dejar registro) en inspección de fruta, de elementos de protección o de piezas. Hace falta un conteo manual de errores de hoy antes de proponer un robot.",
    },
    {
        "id": "KB-CAP-01",
        "titulo": "Capstone Design Expo como modelo, no como visita ya evaluada",
        "categoria": "capstone",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2026-12-07",
        "sector": "formacion",
        "fuente": "Agenda del lunes; ficha de Amit Jariwala",
        "url": "https://me.gatech.edu/faculty/jariwala",
        "texto": "La agenda puso a la delegación en la Capstone Design Expo el lunes 7, de 16:00 a 18:00, en el McCamish Pavilion. Amit Jariwala dirige esa expo, donde estudiantes de último año muestran prototipos. El mecanismo visible es: un curso largo, un problema, un prototipo físico y una exhibición pública. No hay en esta bitácora una evaluación de proyectos vistos ni un acuerdo con una empresa.",
        "chile": "Piloto propuesto, no comprometido: un título o una práctica de ciberseguridad con una pyme de Ñuble, un problema escrito por la empresa, un prototipo en ocho semanas y una revisión con la empresa presente. Criterio de aceptación: la empresa dice si el prototipo toca el problema que ella escribió.",
    },
    {
        "id": "KB-NET-01",
        "titulo": "OWASP Atlanta es una organización pública, no un contacto hecho",
        "categoria": "red",
        "tipo": "pendiente",
        "estado": "investigada",
        "fecha": "",
        "sector": "ciberseguridad",
        "fuente": "Capítulo público OWASP Atlanta",
        "url": "https://owasp.org/www-chapter-atlanta/",
        "texto": "El capítulo existe y publica reuniones. No hay en este registro un encuentro, un correo intercambiado ni un acuerdo. ISACA queda en el mismo estado: no se lista una persona.",
        "limitacion": "No se publican teléfonos ni correos personales.",
    },
    {
        "id": "KB-TR-01",
        "titulo": "Transferencia · medir antes de copiar el edificio",
        "categoria": "transferencia",
        "tipo": "oportunidad",
        "estado": "propuesta",
        "fecha": "",
        "sector": "energia",
        "fuente": "KB-KEN-E y KB-KEN-CL",
        "url": "",
        "texto": "Problema: se confunde potencia instalada con balance anual. Beneficiario: un municipio o una universidad regional. Complejidad: baja si ya hay medidor. Madurez: no se asigna un nivel numerado; el experimento cabe en un mes y no requiere obra.",
        "hipotesis": "Publicar las dos series cambia la decisión de la siguiente instalación.",
        "experimento": "30 días, generación y consumo del mismo edificio.",
        "metrica": "Tabla con kWh, fuente del medidor y periodo.",
        "prioridad": "Primera, porque la evidencia de Georgia Tech ya separa esas dos cifras y en Chile el experimento es chico.",
    },
    {
        "id": "KB-TR-02",
        "titulo": "Transferencia · un descubrimiento de clientes con una pyme",
        "categoria": "transferencia",
        "tipo": "oportunidad",
        "estado": "propuesta",
        "fecha": "",
        "sector": "emprendimiento",
        "fuente": "Método de Brandy Nagel y cuadernillo de Nakia, no una entrevista ya hecha en Atlanta",
        "url": "",
        "texto": "Problema: los proyectos regionales describen la solución antes de nombrar quién paga. Beneficiario: una pyme de Ñuble o del Biobío y un equipo de estudiantes. Recursos: cuatro entrevistas y el cuadernillo ya traducido en esta guía.",
        "hipotesis": "Después de cuatro entrevistas, al menos un número pasa de supuesto a evidencia o se descarta.",
        "experimento": "Cuatro conversaciones, cada número marcado evidencia o supuesto.",
        "metrica": "Cantidad de números que cambiaron de marca.",
        "prioridad": "Segunda. Depende de conseguir una empresa que acepte las conversaciones. Eso todavía no está comprometido.",
    },
    {
        "id": "KB-TR-03",
        "titulo": "Transferencia · Auditoria-CS-IA con evidencia, no con el eslogan de los 15 minutos",
        "categoria": "transferencia",
        "tipo": "oportunidad",
        "estado": "propuesta",
        "fecha": "",
        "sector": "ciberseguridad",
        "fuente": "KB-CIB-01; repositorio cherrera0001/Auditoria-CS-IA no reauditado línea a línea en esta iteración",
        "url": "https://github.com/cherrera0001/Auditoria-CS-IA",
        "texto": "Problema: una promesa de tiempo no es una traza. El objetivo de investigar si una auditoría puede bajar de 15 días a 15 minutos se anota como meta de rendimiento. No está demostrado.",
        "hipotesis": "Un hallazgo con comando, versión y revisor humano se puede repetir; un informe sin eso, no.",
        "experimento": "Un repositorio, una herramienta, un hallazgo confirmado por una persona, tiempo medido al lado.",
        "metrica": "Minutos registrados y hallazgo reproducible. Si no reproduce, el minuto no cuenta.",
        "prioridad": "Tercera. Requiere el experimento, no una integración de código ajeno en este paso.",
    },
    {
        "id": "KB-RD-30",
        "titulo": "30 días · propuestas, no compromisos",
        "categoria": "roadmap",
        "tipo": "propuesta",
        "estado": "propuesta",
        "fecha": "",
        "sector": "transferencia",
        "fuente": "Esta página",
        "url": "",
        "texto": "Blu: escribir el protocolo de 14 días de la ficha KB-BLU-02 y no recolectar datos hasta tener el criterio. C4A y CertEngine: no prometer minutos. Inmersión: completar la bitácora personal del miércoles al viernes con preguntas reales, cuando existan. Dependencia: el permiso de grabar, si se graba.",
        "metrica": "Protocolo escrito y bitácora con fecha. Cero usuarios de experimento todavía.",
    },
    {
        "id": "KB-RD-60",
        "titulo": "60 días · propuestas",
        "categoria": "roadmap",
        "tipo": "propuesta",
        "estado": "propuesta",
        "fecha": "",
        "sector": "transferencia",
        "fuente": "KB-TR-01 y KB-TR-02",
        "url": "",
        "texto": "Correr el mes de medición energética si un edificio acepta, y las cuatro entrevistas si una empresa acepta. Docencia: un taller corto donde el estudiante marque evidencia y supuesto en un caso ajeno.",
        "metrica": "Una tabla de kWh o un registro de cuatro entrevistas. Si nadie acepta, el estado sigue en propuesta.",
    },
    {
        "id": "KB-RD-90",
        "titulo": "90 días · propuestas",
        "categoria": "roadmap",
        "tipo": "propuesta",
        "estado": "propuesta",
        "fecha": "",
        "sector": "ciberseguridad",
        "fuente": "KB-TR-03",
        "url": "",
        "texto": "Un experimento de auditoría con traza en un repositorio propio. Vinculación industrial solo si los experimentos de 60 días entregaron la tabla o las entrevistas. No se abre una oficina ni se firma un convenio en este plan.",
        "metrica": "Un hallazgo reproducible o un informe que diga que no reprodujo.",
    },
]


DIAGRAMAS = r"""
<h2 id="resumen">A · Resumen para llevar a Chile</h2>
<div class="clave">
  <strong>Qué está documentado.</strong> Una agenda de cinco días, un cuadernillo de financiamiento, fichas públicas de quienes enseñan y, desde esta iteración, cifras del edificio Kendeda y el estado real del prototipo Blu y de OSS-CRS.
  <strong>Qué no está documentado.</strong> Entrevistas hechas por el equipo, preguntas dichas en sala y cualquier métrica de impacto en Chile.
</div>
<p>La pregunta de esta plataforma es cómo convertir lo que Georgia Tech muestra en experimentos chicos en Chile. La respuesta de esta iteración es una lista de tres experimentos, más abajo, no un convenio.</p>

<h2 id="mapa">C · Cómo se encadenan las piezas</h2>
<p>Cada caja es una función que una fuente pública atribuye a una unidad. La flecha es una lectura: el proyecto cambia de manos. No es un organigrama oficial.</p>
<svg class="diag" viewBox="0 0 340 430" role="img" aria-label="De la investigación al escalamiento, en columna para que se lea en el teléfono">
  <title>Cadena de transferencia leída desde las funciones públicas</title>
  <rect x="70" y="8" width="200" height="52" fill="#eff6ff" stroke="#2563eb"/>
  <text x="170" y="30" text-anchor="middle" font-size="16">Investigación</text>
  <text x="170" y="48" text-anchor="middle" font-size="13" fill="#666">laboratorios</text>
  <rect x="70" y="78" width="200" height="52" fill="#fffbeb" stroke="#d97706"/>
  <text x="170" y="100" text-anchor="middle" font-size="16">Problema</text>
  <text x="170" y="118" text-anchor="middle" font-size="13" fill="#666">GaMEP, planta</text>
  <rect x="70" y="148" width="200" height="52" fill="#f0fdf4" stroke="#059669"/>
  <text x="170" y="170" text-anchor="middle" font-size="16">Validación</text>
  <text x="170" y="188" text-anchor="middle" font-size="13" fill="#666">I-Corps, Brandy</text>
  <rect x="70" y="218" width="200" height="52" fill="#f5f3ff" stroke="#7c3aed"/>
  <text x="170" y="240" text-anchor="middle" font-size="16">Prototipo</text>
  <text x="170" y="258" text-anchor="middle" font-size="13" fill="#666">Invention Studio</text>
  <rect x="70" y="288" width="200" height="52" fill="#eff6ff" stroke="#2563eb"/>
  <text x="170" y="310" text-anchor="middle" font-size="16">Transferencia</text>
  <text x="170" y="328" text-anchor="middle" font-size="13" fill="#666">VentureLab</text>
  <rect x="70" y="358" width="200" height="52" fill="#fff" stroke="#1a1a1a"/>
  <text x="170" y="380" text-anchor="middle" font-size="16">Capital y escala</text>
  <text x="170" y="398" text-anchor="middle" font-size="13" fill="#666">ATDC, fondos</text>
  <path d="M170 60 V78 M170 130 V148 M170 200 V218 M170 270 V288 M170 340 V358" stroke="#1a1a1a"/>
</svg>
<p class="fuente">Hecho: las funciones de VentureLab, GaMEP, Invention Studio y ATDC están en sus sitios. Inferencia: el orden de las flechas.</p>
<p>En Chile el mandato está partido. ANID financia investigación. CORFO y sus comités regionales empujan innovación de empresas. Sercotec apoya a empresas de menor tamaño. Ñuble y Biobío no comparten instrumento solo por ser vecinas. Esa es una diferencia institucional. La oportunidad, y es una propuesta, es usar un solo experimento chico —cuatro entrevistas o 30 días de medidores— sin abrir una réplica del ATDC.</p>

<h2 id="kendeda">E · Kendeda, cuatro ciclos</h2>
<p>422 Ferst Drive. Living Building Challenge 3.1 desde marzo de 2021. Los dibujos usan solo cifras de las fichas oficiales. El ciclo de materiales queda abierto a propósito.</p>
<svg class="diag" viewBox="0 0 340 250" role="img" aria-label="Ciclo de energía del Kendeda con la medición de 2025">
  <title>Energía 2025</title>
  <rect x="20" y="8" width="300" height="78" fill="#fffbeb" stroke="#d97706"/>
  <text x="170" y="30" text-anchor="middle" font-size="16">Sol, 330 kW DC</text>
  <text x="170" y="50" text-anchor="middle" font-size="14">917 paneles · batería 111 kWh</text>
  <text x="170" y="70" text-anchor="middle" font-size="14">diseño: más de 400.000 kWh/año</text>
  <rect x="20" y="96" width="300" height="90" fill="#f0fdf4" stroke="#059669"/>
  <text x="170" y="118" text-anchor="middle" font-size="16">Año 2025, medido</text>
  <text x="170" y="140" text-anchor="middle" font-size="15">produjo 428.219 kWh</text>
  <text x="170" y="160" text-anchor="middle" font-size="15">consumió 268.757 kWh</text>
  <text x="170" y="178" text-anchor="middle" font-size="14">159 % de su consumo</text>
  <rect x="20" y="196" width="300" height="44" fill="#eff6ff" stroke="#2563eb"/>
  <text x="170" y="223" text-anchor="middle" font-size="15">El excedente vuelve al campus</text>
</svg>
<p class="fuente">Hecho verificado. Fuente: Energy Petal y 2025 Annual Report. El informe advierte que en 2025 refinó el método de cálculo de los años previos. No comparar el 159 % con el «75 % menos que el promedio nacional»: son dos frases distintas.</p>
<svg class="diag" viewBox="0 0 340 210" role="img" aria-label="Ciclo del agua: lluvia, cisterna y agua municipal">
  <title>Agua</title>
  <rect x="20" y="8" width="300" height="52" fill="#eff6ff" stroke="#2563eb"/>
  <text x="170" y="40" text-anchor="middle" font-size="16">Lluvia en techo y paneles</text>
  <rect x="20" y="72" width="300" height="60" fill="#fff" stroke="#1a1a1a"/>
  <text x="170" y="96" text-anchor="middle" font-size="16">Cisterna 50.000 galones</text>
  <text x="170" y="116" text-anchor="middle" font-size="14">captura cerca del 41 % del techo</text>
  <rect x="20" y="144" width="300" height="52" fill="#fffbeb" stroke="#d97706"/>
  <text x="170" y="166" text-anchor="middle" font-size="15">Agua de Atlanta, aparte</text>
  <text x="170" y="184" text-anchor="middle" font-size="14">dos estanques de 1.500 galones</text>
</svg>
<p class="fuente">Hecho verificado en el Water Petal. El 41 % es la frase del sitio («approximately 41 percent»), no un año nombrado en esa página.</p>
<svg class="diag" viewBox="0 0 340 120" role="img" aria-label="Residuos de obra: 99,5 por ciento desviado, distinto del uso diario">
  <title>Residuos de obra</title>
  <rect x="20" y="8" width="300" height="100" fill="#faf9f7" stroke="#1a1a1a"/>
  <text x="170" y="32" text-anchor="middle" font-size="16">Obra, no el año de uso</text>
  <text x="170" y="54" text-anchor="middle" font-size="15">99,5 % desviado</text>
  <text x="170" y="74" text-anchor="middle" font-size="13">9.775.010 de 9.823.570 lb</text>
  <text x="170" y="94" text-anchor="middle" font-size="13" fill="#666">el uso diario no tiene peso anual aquí</text>
</svg>
<p>Doce inodoros de compost y cuatro urinarios sin agua. El líquido va a dos estanques de 1.000 galones; la ficha habla de unas 2.000 galones al mes hacia una planta. Eso es sanitario, no la tabla de la obra.</p>
<svg class="diag" viewBox="0 0 340 110" role="img" aria-label="Materiales salvados durante la obra del Kendeda">
  <title>Materiales de obra</title>
  <rect x="20" y="8" width="300" height="92" fill="#fffbeb" stroke="#d97706"/>
  <text x="170" y="32" text-anchor="middle" font-size="16">Salvamento de obra</text>
  <text x="170" y="54" text-anchor="middle" font-size="13">25.000 pies de 2x4 de sets</text>
  <text x="170" y="72" text-anchor="middle" font-size="13">pizarra, granito, robles, Tech Tower</text>
  <text x="170" y="90" text-anchor="middle" font-size="13" fill="#666">1 salvado por cada 500 m², requisito LBC</text>
</svg>

<h2 id="nakia-lineas">D · Nakia Melecio, líneas de investigación</h2>
<p>Nakia Melecio es Principal de VentureLab, senior research faculty y co-director del NSF I-Corps Southeast Hub. La ficha oficial le atribuye más de 700 startups y más de 15.000 horas de aula. No hay un LinkedIn personal contrastado: no se inventa. Las preguntas de abajo son líneas de esta plataforma. No son respuestas suyas ni preguntas que conste haberle hecho en Atlanta.</p>
<ul>
  <li>¿Cómo distinguir el riesgo real del riesgo percibido cuando el mercado todavía no entiende la tecnología?</li>
  <li>¿Cómo gana credibilidad una startup antes del primer cliente grande?</li>
  <li>¿Cómo se conecta una capacidad de laboratorio con un problema que una planta ya paga?</li>
  <li>¿Qué de eso es usable por una startup chilena de ciberseguridad o de inteligencia artificial?</li>
</ul>
<p class="fuente">Hecho: el cargo y las horas están en <a href="https://commercialization.gatech.edu/people/nakia-melecio">commercialization.gatech.edu/people/nakia-melecio</a>. Las cuatro preguntas son de esta página, no del relator.</p>

<h2 id="blu-dibujo">F · Blu, dibujos conceptuales</h2>
<p>Estos dibujos explican el mecanismo propuesto. No son resultados de un experimento.</p>
<svg class="diag" viewBox="0 0 340 250" role="img" aria-label="Esquema conceptual: intención, fricción y hábito, sin datos de usuarios">
  <title>Esquema conceptual, no un resultado</title>
  <rect x="40" y="8" width="260" height="44" fill="#eff6ff" stroke="#2563eb"/>
  <text x="170" y="36" text-anchor="middle" font-size="16">Querer</text>
  <rect x="40" y="64" width="260" height="52" fill="#fef2f2" stroke="#dc2626"/>
  <text x="170" y="86" text-anchor="middle" font-size="16">Fricción</text>
  <text x="170" y="104" text-anchor="middle" font-size="13" fill="#666">no medida en Blu</text>
  <rect x="40" y="128" width="260" height="44" fill="#fffbeb" stroke="#d97706"/>
  <text x="170" y="156" text-anchor="middle" font-size="16">Acción anclada</text>
  <rect x="40" y="184" width="260" height="52" fill="#f0fdf4" stroke="#059669"/>
  <text x="170" y="206" text-anchor="middle" font-size="16">Hábito</text>
  <text x="170" y="224" text-anchor="middle" font-size="13" fill="#666">hipótesis, no un resultado</text>
</svg>
<p class="fuente">Hipótesis. La literatura de Lally y otros (2010) midió otra muestra, no a Blu. El prototipo público está en <a href="https://blu-bay-kappa.vercel.app">blu-bay-kappa.vercel.app</a> y el código en el repositorio ya citado.</p>

<details class="resp">
  <summary>F · Marcos de Blu, dibujados y no medidos</summary>
  <p><strong>Need, problem, want.</strong> Need: sostener un cambio. Problem: la intención no llega a la conducta. Want: una acción que quepa en un día lleno. En inglés: sustain a change; intention does not become behavior; an action small enough for a full day.</p>
  <p><strong>Mapa de empatía, conceptual.</strong> Dice: «quiero». Hace: empieza y suelta. Duele: empezar de nuevo. Oye: consejos que no caben en el día. No hay citas de entrevistas en esta bitácora.</p>
  <p><strong>Viaje, conceptual.</strong> Intención, olvido, culpa, nuevo intento. Blu propone cortar ese ciclo con un ancla, no con una meta más grande.</p>
  <p><strong>Trabajo por hacer.</strong> Cuando abandono, quiero una siguiente acción tan concreta que no tenga que decidir. El canvas de valor ofrece esa acción. El alivio que compite es no hacer nada.</p>
  <p><strong>Círculo de oro, propuesta.</strong> Por qué: la intención sin conducta desgasta. Cómo: anclar y ajustar. Qué: un prototipo que no promete longevidad.</p>
  <p><strong>Disposición a pagar.</strong> No está medida. No se inventa un precio.</p>
</details>

<h2 id="matriz-ciber">G · Matriz técnica, sin puntuación inventada</h2>
<table>
  <thead><tr><th>Investigación</th><th>Capacidad con fuente</th><th>Límite</th><th>Experimento propuesto</th></tr></thead>
  <tbody>
    <tr><td>Atlantis dentro de OSS-CRS</td><td>7 bugs nuevos, uno de severidad alta, en 6 proyectos OSS-Fuzz. WOOT 2026.</td><td>No es una auditoría chilena ni un tiempo de 15 minutos.</td><td>Repetir un hallazgo propio con comando, versión y revisor.</td></tr>
    <tr><td>Methotic PacR</td><td>Visión artificial para identificar instrumental y armar una bandeja. Sitio de la empresa.</td><td>Las cifras de mercado del showcase no se reauditaron. No hay planta chilena.</td><td>Contar errores manuales de un proceso local antes de hablar de un robot.</td></tr>
    <tr><td>Kendeda, energía</td><td>330 kW DC de capacidad; 428.219 kWh producidos y 268.757 kWh consumidos en 2025.</td><td>El método de años previos fue refinado en 2025. El clima de Atlanta no es el de Ñuble.</td><td>30 días de generación y consumo del mismo medidor.</td></tr>
  </tbody>
</table>

<details class="resp">
  <summary>Glosario corto</summary>
  <p><strong>Living Building.</strong> Certificación que exige, entre otras cosas, generar al menos 105 % de la energía del año sin combustión en el sitio. Distinto de LEED, aunque Kendeda también tiene LEED Zero.</p>
  <p><strong>Cyber reasoning system.</strong> Un programa que busca vulnerabilidades y propone una prueba. Atlantis es uno. Encontrar un bug en un laboratorio no es lo mismo que cerrar una auditoría.</p>
  <p><strong>Brecha intención-conducta.</strong> Querer hacer algo y no hacerlo. En Blu es el problema de diseño, no un efecto ya medido.</p>
</details>
"""


def fusionar(base):
    salida = []
    for r in base:
        merged = {**r, **ENRIQUECER.get(r["id"], {})}
        if merged.get("criterios"):
            merged["prioridad_regla"] = _p(merged["criterios"])
        salida.append(merged)
    ids = {r["id"] for r in salida}
    for r in NUEVOS:
        if r["id"] in ids:
            raise SystemExit(f"id repetido {r['id']}")
        copia = dict(r)
        if copia.get("criterios"):
            copia["prioridad_regla"] = _p(copia["criterios"])
        salida.append(copia)
        ids.add(copia["id"])
    return salida


def articulo(r):
    campos = [
        ("Hipótesis", r.get("hipotesis")),
        ("Experimento", r.get("experimento")),
        ("Métrica", r.get("metrica")),
        ("Chile", r.get("chile")),
        ("Recursos", r.get("recursos")),
        ("Complejidad", r.get("complejidad")),
        ("Madurez", r.get("madurez")),
        ("Riesgo", r.get("riesgo")),
        ("Impacto esperado", r.get("impacto_esperado")),
        ("Próxima acción", r.get("proxima")),
        ("Evidencia", r.get("evidencia")),
        ("Confianza", r.get("confianza")),
        ("Compromiso", r.get("compromiso")),
        ("Límite", r.get("limitacion")),
        ("Prioridad narrada", r.get("prioridad")),
    ]
    extra = "".join(
        f"<p><strong>{escape(nombre)}.</strong> {escape(valor)}</p>"
        for nombre, valor in campos
        if valor
    )
    if r.get("prioridad_regla"):
        c = r["criterios"]
        extra += (
            "<p><strong>Prioridad por regla.</strong> "
            + escape(r["prioridad_regla"])
            + ". Fuente primaria: "
            + ("sí" if c["fuente_primaria"] else "no")
            + ". Cabe en 90 días: "
            + ("sí" if c["experimento_90"] else "no")
            + ". Ya hay un activo: "
            + ("sí" if c["activo_existente"] else "no")
            + ". Tres sí es primera, dos es segunda, uno es tercera. No es un nivel numerado.</p>"
        )
    rels = r.get("relaciones") or []
    if rels:
        extra += "<p><strong>Se relaciona con.</strong> " + " ".join(
            f'<a href="#{escape(i)}">{escape(i)}</a>' for i in rels
        ) + "</p>"
    url = r.get("url") or ""
    fuente = escape(r["fuente"])
    if url:
        fuente = f'<a href="{escape(url)}">{fuente}</a>'
    return f"""<article class="panel" data-kb data-cat="{escape(r["categoria"])}" data-tipo="{escape(r["tipo"])}" data-sector="{escape(r.get("sector") or "")}" data-estado="{escape(r.get("estado") or "")}" data-prioridad="{escape(r.get("prioridad_regla") or "")}" id="{escape(r["id"])}">
  <p class="fuente">{escape(r["tipo"])} · {escape(r["estado"])} · {escape(r["id"])}</p>
  <h3>{escape(r["titulo"])}</h3>
  <p>{escape(r["texto"])}</p>
  {extra}
  <p class="fuente">Fuente: {fuente}</p>
</article>"""


def matriz(registros):
    filas = []
    for r in registros:
        if r["categoria"] != "transferencia":
            continue
        filas.append(
            "<tr>"
            f"<td><a href=\"#{escape(r['id'])}\">{escape(r['id'])}</a></td>"
            f"<td>{escape(r['titulo'])}</td>"
            f"<td>{escape(r.get('sector') or '')}</td>"
            f"<td>{escape(r.get('prioridad_regla') or '')}</td>"
            f"<td>{escape(r.get('madurez') or '')}</td>"
            f"<td>{escape(r.get('estado') or '')}</td>"
            f"<td>{escape(r.get('experimento') or '')}</td>"
            "</tr>"
        )
    return """
<h2 id="matriz-transferencia">K · Matriz de transferencia</h2>
<p>La prioridad no es un puntaje. Se cuenta cuántos de estos tres hechos son ciertos: hay fuente primaria, el experimento cabe en 90 días, y ya existe un activo (prototipo o serie) sobre el cual medir. Tres es primera, dos es segunda, uno es tercera. Madurez es una frase, no un nivel numerado.</p>
<table>
  <thead><tr><th>Id</th><th>Aprendizaje</th><th>Sector</th><th>Prioridad</th><th>Madurez</th><th>Estado</th><th>Experimento mínimo</th></tr></thead>
  <tbody>
""" + "\n".join(filas) + """
  </tbody>
</table>
"""


def html_bloque(registros):
    botones = [
        ("todos", "Todo"),
        ("bitacora", "Bitácora"),
        ("ecosistema", "Ecosistema"),
        ("kendeda", "Kendeda"),
        ("blu", "Blu"),
        ("ciber", "Ciberseguridad"),
        ("industria", "Industria"),
        ("transferencia", "Matriz"),
        ("roadmap", "30-60-90"),
        ("capstone", "Capstone"),
        ("red", "Red"),
    ]
    filtros = "\n".join(
        f'<button type="button" class="alt kb" data-filtro="{clave}">{etiqueta}</button>'
        for clave, etiqueta in botones
    )
    estados = sorted({r.get("estado") or "" for r in registros if r.get("estado")})
    sectores = sorted({r.get("sector") or "" for r in registros if r.get("sector")})
    prioridades = ["primera", "segunda", "tercera"]
    def opciones(valores):
        return "\n".join(f'<option value="{escape(v)}">{escape(v)}</option>' for v in valores)
    datos = json.dumps({"registros": registros, "regla_prioridad": "3 fuente+90dias+activo=primera; 2=segunda; 1=tercera"}, ensure_ascii=False, indent=2)
    cuerpo = "\n".join(articulo(r) for r in registros)
    return f"""<h2 id="conocimiento">Sistema de conocimiento</h2>
<p>Cada ficha dice si es un hecho, una inferencia, una hipótesis, una oportunidad, una propuesta o algo pendiente. La bitácora sigue la agenda. No rellena preguntas que nadie anotó.</p>
<p>
  <label>Buscar <input id="kb-q" type="search" aria-label="Buscar en las fichas"></label>
  <label>Estado <select id="kb-estado" aria-label="Filtrar por estado"><option value="todos">Todos</option>{opciones(estados)}</select></label>
  <label>Sector <select id="kb-sector" aria-label="Filtrar por sector"><option value="todos">Todos</option>{opciones(sectores)}</select></label>
  <label>Prioridad <select id="kb-prioridad" aria-label="Filtrar por prioridad"><option value="todos">Todas</option>{opciones(prioridades)}</select></label>
</p>
<p id="kb-filtros">{filtros}</p>
<p><button type="button" class="alt" id="kb-json">Descargar JSON</button>
<button type="button" class="alt" id="kb-csv">Descargar CSV</button>
<button type="button" class="alt" id="kb-md">Descargar Markdown</button></p>
{DIAGRAMAS}
{matriz(registros)}
<div id="kb-lista">
{cuerpo}
</div>
<script type="application/json" id="conocimiento-data">{datos}</script>
<script>
(function () {{
  var q = document.getElementById("kb-q");
  var arts = Array.prototype.slice.call(document.querySelectorAll("[data-kb]"));
  var botones = Array.prototype.slice.call(document.querySelectorAll("[data-filtro]"));
  var activo = "todos";
  var estado = document.getElementById("kb-estado");
  var sector = document.getElementById("kb-sector");
  var prioridad = document.getElementById("kb-prioridad");
  function aplica() {{
    var t = (q.value || "").toLowerCase();
    arts.forEach(function (a) {{
      var cat = activo === "todos" || a.getAttribute("data-cat") === activo;
      var est = estado.value === "todos" || a.getAttribute("data-estado") === estado.value;
      var sec = sector.value === "todos" || a.getAttribute("data-sector") === sector.value;
      var pri = prioridad.value === "todos" || a.getAttribute("data-prioridad") === prioridad.value;
      var txt = a.textContent.toLowerCase().indexOf(t) !== -1;
      a.hidden = !(cat && est && sec && pri && txt);
    }});
  }}
  botones.forEach(function (b) {{
    b.addEventListener("click", function () {{
      activo = b.getAttribute("data-filtro");
      botones.forEach(function (x) {{ x.classList.toggle("on", x === b); }});
      aplica();
    }});
  }});
  q.addEventListener("input", aplica);
  estado.addEventListener("change", aplica);
  sector.addEventListener("change", aplica);
  prioridad.addEventListener("change", aplica);
  function datos() {{
    return JSON.parse(document.getElementById("conocimiento-data").textContent);
  }}
  function bajar(nombre, texto, tipo) {{
    var blob = new Blob([texto], {{ type: tipo }});
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = nombre;
    a.click();
    URL.revokeObjectURL(a.href);
  }}
  document.getElementById("kb-json").addEventListener("click", function () {{
    bajar("conocimiento.json", document.getElementById("conocimiento-data").textContent, "application/json");
  }});
  document.getElementById("kb-csv").addEventListener("click", function () {{
    var filas = ["id,tipo,estado,categoria,sector,titulo"];
    datos().registros.forEach(function (r) {{
      filas.push([r.id, r.tipo, r.estado, r.categoria, r.sector || "", '"' + String(r.titulo).replace(/"/g, '""') + '"'].join(","));
    }});
    bajar("conocimiento.csv", filas.join("\\n"), "text/csv");
  }});
  document.getElementById("kb-md").addEventListener("click", function () {{
    var lineas = ["# Conocimiento de la inmersión", ""];
    datos().registros.forEach(function (r) {{
      lineas.push("## " + r.id + " " + r.titulo);
      lineas.push("");
      lineas.push(r.tipo + " · " + r.estado);
      lineas.push("");
      lineas.push(r.texto);
      lineas.push("");
      lineas.push("Fuente: " + r.fuente);
      lineas.push("");
    }});
    bajar("conocimiento.md", lineas.join("\\n"), "text/markdown");
  }});
}})();
</script>
"""


def main():
    registros = fusionar(REGISTROS)
    payload = {
        "registros": registros,
        "regla_prioridad": "3 fuente+90dias+activo=primera; 2=segunda; 1=tercera",
    }
    JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    guia = GUIA.read_text(encoding="utf-8")
    i, j = guia.index(INI), guia.index(FIN)
    nuevo = guia[: i + len(INI)] + "\n" + html_bloque(registros) + "\n" + guia[j:]
    GUIA.write_text(nuevo, encoding="utf-8")
    print(f"{len(registros)} registros")


if __name__ == "__main__":
    main()
