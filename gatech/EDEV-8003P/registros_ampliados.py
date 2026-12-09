"""Fichas que cierran huecos de la inmersión. No pisa el horario ni inventa entrevistas."""

CONSULTA = "2026-12-09"


def _p(criterios):
    n = sum(bool(criterios.get(k)) for k in ("fuente_primaria", "experimento_90", "activo_existente"))
    return {3: "primera", 2: "segunda", 1: "tercera"}.get(n, "sin prioridad")


ENRIQUECER = {
    "KB-KEN-M": {
        "tipo": "hecho",
        "estado": "documentado",
        "titulo": "Kendeda · materiales recuperados y desvío de obra",
        "texto": (
            "Durante la obra, el equipo desvió 9.775.010 de 9.823.570 libras de material, un 99,5 %. "
            "Por categoría, la ficha oficial da: metal 75.360 lb (100 %), papel y cartón 39.540 lb (100 %), "
            "suelo y biomasa 6.896.310 lb (100 %), espuma rígida, alfombra y aislación 107.800 de 110.080 lb (97,9 %), "
            "y el resto 2.656.000 de 2.702.280 lb (98,3 %). El requisito mínimo de LBC era 99 %, 99 %, 100 %, 95 % y 90 %. "
            "Ejemplos de salvamento citados en la misma página: pizarra del techo de Alumni Association, "
            "25.000 pies lineales de 2x4 de sets de filmación en el entrepiso de madera clavada, "
            "granito del antiguo Georgia Archives, robles caídos en el campus, recortes del entrepiso para la escalera interior "
            "y huellas de escalera con vigas de pino corazón de Tech Tower, retiradas en 2016. "
            "Unos 443 toneladas de asfalto se reciclaron. El requisito de LBC es al menos un material salvado por cada 500 m². "
            "Estas cifras son de la construcción, no del funcionamiento anual del edificio."
        ),
        "fuente": "Materials Petal, livingbuilding.gatech.edu, consultado el 9 de diciembre de 2026",
        "url": "https://livingbuilding.gatech.edu/living-building-challenge/materials-petal",
        "limitacion": "La tabla no trae el año calendario de la obra en la misma celda. No se convierte a kilogramos para no inventar un redondeo.",
        "confianza": "Alta: la tabla está en la ficha oficial del pétalo.",
        "evidencia": "Tabla Percent Diversion de la ficha Materials Petal.",
    },
    "KB-TR-01": {
        "criterios": {"fuente_primaria": True, "experimento_90": True, "activo_existente": False},
        "recursos": "Un edificio con medidor de generación y otro de consumo, y 30 días.",
        "complejidad": "Baja si los medidores ya existen. Alta si hay que instalarlos.",
        "madurez": "medición posible: el método está publicado; el edificio chileno no está elegido.",
        "riesgo": "Que el edificio no tenga los dos medidores, o que se publique solo la potencia instalada.",
        "impacto_esperado": "Una tabla que separe kWh generados y consumidos. No se promete un ahorro.",
        "proxima": "Elegir el edificio y pedir la serie del medidor. Todavía no hay un sí.",
        "prioridad": "Segunda por la regla: hay fuente y el experimento cabe en 90 días, y todavía no hay un edificio elegido.",
        "relaciones": ["KB-KEN-E", "KB-KEN-CL"],
    },
    "KB-TR-02": {
        "criterios": {"fuente_primaria": True, "experimento_90": True, "activo_existente": False},
        "recursos": "Cuatro conversaciones y el cuadernillo ya resumido en esta guía.",
        "complejidad": "La dificultad no es el método. Es conseguir a quien paga.",
        "madurez": "lectura aplicada: el método es público y no hay entrevistas de esta semana anotadas.",
        "riesgo": "Llenar el cuadernillo con supuestos y presentarlos como evidencia.",
        "impacto_esperado": "Al menos un número cambia de supuesto a evidencia, o se descarta.",
        "proxima": "Nombrar la empresa. No está nombrada.",
        "relaciones": ["KB-NAK-02", "KB-BIT-MAR"],
    },
    "KB-TR-03": {
        "criterios": {"fuente_primaria": True, "experimento_90": True, "activo_existente": True},
        "recursos": "Un repositorio propio, una herramienta ya licenciada y una persona que confirme el hallazgo.",
        "complejidad": "Media: hay que medir el tiempo y guardar el comando, no integrar Atlantis.",
        "madurez": "prototipo propio en Auditoria-CS-IA, sin esta corrida repetida aquí.",
        "riesgo": "Publicar el minuto y no el hallazgo reproducible.",
        "impacto_esperado": "Una traza repetible. El minuto es un dato al lado, no el éxito.",
        "proxima": "Elegir el repositorio y la herramienta. No copiar crs-codex a este sitio.",
        "prioridad": "Primera por la regla: hay fuente, cabe en 90 días y ya existe el repositorio. Eso no demuestra el minuto de auditoría.",
        "relaciones": ["KB-CIB-01", "KB-CIB-02", "KB-CIB-04"],
    },
}

NUEVOS = [
    {
        "id": "KB-KEN-R",
        "titulo": "Kendeda · residuos de obra y residuos de uso",
        "categoria": "kendeda",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "materiales",
        "fuente": "Materials Petal y Materials Management Work Plan",
        "url": "https://livingbuilding.gatech.edu/building-manual/materials-management",
        "texto": (
            "Hay dos ciclos distintos. El de la obra es el 99,5 % de desvío ya citado en KB-KEN-M: una sola campaña de construcción. "
            "El de uso, según el plan de manejo, separa compost, reciclaje y basura. El compost de restos de comida, envases compostables "
            "y toallas de papel lo retira un proveedor local y, dice el plan, vuelve a huertos comunitarios. "
            "Eso no es una tonelada anual publicada en esta ficha."
        ),
        "limitacion": "No se encontró en esta pasada un peso anual de residuos de operación.",
        "confianza": "Alta para la distinción obra/uso. El destino a huertos es la frase del plan, no una guía de despacho revisada.",
        "evidencia": "Sección Resource Recovery del plan de manejo.",
        "relaciones": ["KB-KEN-M", "KB-KEN-SAN"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-KEN-SAN",
        "titulo": "Kendeda · inodoros de compost y lixiviado",
        "categoria": "kendeda",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "agua",
        "fuente": "Ficha ESOL Composting Toilets y Water Petal",
        "url": "https://livingbuilding.gatech.edu/node/389",
        "texto": (
            "El edificio no manda las aguas negras al alcantarillado. Tiene 12 inodoros de compost y 4 urinarios sin agua. "
            "El inodoro usa alrededor de una cucharadita de agua para una espuma biodegradable. Los sólidos van a uno de seis bins "
            "en el subterráneo, con viruta. El líquido, llamado lixiviado o té de compost, cae a dos estanques de 1.000 galones. "
            "La ficha dice que unas 2.000 galones al mes se llevan a una planta de tratamiento para recuperar nutrientes. "
            "El Water Petal agrega que el sólido compostado se transforma en enmienda. "
            "Se eligió compost y no aguas negras convencionales porque estas pedían más agua, más cisterna y más permiso."
        ),
        "limitacion": "2.000 galones al mes es la frase de la ficha («about once a month, 2,000 gallons»), no una serie de doce meses.",
        "confianza": "Alta: dos páginas oficiales coinciden en 12 inodoros y 4 urinarios.",
        "evidencia": "livingbuilding.gatech.edu/node/389 y el Water Petal.",
        "relaciones": ["KB-KEN-A", "KB-KEN-R"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-CL-INST",
        "titulo": "Chile · tres oficinas distintas, no un EI2",
        "categoria": "ecosistema",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "region",
        "fuente": "Sitios institucionales de CORFO, ANID y Sercotec",
        "url": "https://www.corfo.cl/",
        "texto": (
            "CORFO fomenta la producción y la innovación empresarial. ANID financia investigación y desarrollo. "
            "Sercotec apoya a empresas de menor tamaño. En las regiones, CORFO opera por comités de desarrollo productivo. "
            "Ñuble y Biobío son regiones distintas desde 2018: un instrumento del Biobío no es, por eso, un instrumento de Ñuble. "
            "La UdeC y GearBox aparecen en la ficha de EI2 como visita, no como una réplica de VentureLab."
        ),
        "limitacion": "Esta ficha no lista convocatorias abiertas ni montos. Eso cambia por llamado.",
        "confianza": "Alta en la separación de mandatos. Baja si se usa para decir que un fondo específico está abierto.",
        "chile": "Diferencia institucional: en Georgia Tech, VentureLab, GaMEP y el Invention Studio se pueden nombrar dentro de la misma universidad. En Chile el mandato está partido entre ANID, CORFO y Sercotec.",
        "relaciones": ["KB-ECO-01", "KB-ECO-02"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-NAK-01",
        "titulo": "Nakia Melecio · lo que la ficha oficial sostiene",
        "categoria": "ecosistema",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "emprendimiento",
        "fuente": "commercialization.gatech.edu y venturelab.gatech.edu/about-us",
        "url": "https://commercialization.gatech.edu/people/nakia-melecio",
        "texto": (
            "La ficha lo nombra Principal de VentureLab, senior research faculty y co-director del NSF I-Corps Southeast Hub. "
            "Le atribuye más de 700 startups acompañadas y más de 15.000 horas de aula, en Estados Unidos, Australia, Reino Unido, "
            "Canadá, Nigeria y Ghana. VentureLab, desde 2001, dice en su propia página que las startups que pasó han levantado "
            "en conjunto más de 1.500 millones de dólares y que un estudio la ubicó segunda entre programas universitarios de startups. "
            "Esa frase de ranking es una afirmación de VentureLab, no una auditoría de esta página. No hay un LinkedIn personal contrastado."
        ),
        "limitacion": "No se le atribuyen respuestas a las preguntas de la sección D.",
        "confianza": "Alta para el cargo. El ranking queda como frase del propio programa.",
        "relaciones": ["KB-NAK-02"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-NAK-02",
        "titulo": "I-Corps · el método público, no una cita de Nakia",
        "categoria": "ecosistema",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "emprendimiento",
        "fuente": "NSF I-Corps, descripción pública del programa que el hub co-dirige",
        "url": "https://www.nsf.gov/funding/initiatives/i-corps",
        "texto": (
            "I-Corps entrena a equipos de investigación a salir a entrevistar a quien podría pagar, y a tratar el canvas como hipótesis. "
            "Eso es el método publicado del programa. No es una transcripción de lo que Nakia dijo el martes. "
            "Las preguntas abiertas de esta inmersión siguen abiertas: riesgo real contra riesgo percibido, credibilidad antes del primer cliente grande, "
            "y cómo una capacidad de laboratorio encuentra un problema que una planta ya paga."
        ),
        "limitacion": "No se copia aquí el temario de un cohort ni se afirma que el equipo de la UdeC haya hecho las entrevistas.",
        "confianza": "Alta para la existencia del método. Nula para atribución de frases al relator.",
        "relaciones": ["KB-NAK-01", "KB-TR-02"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-BLU-03",
        "titulo": "Blu · el guardián prohíbe prometer longevidad",
        "categoria": "blu",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2026-11-04",
        "sector": "salud",
        "fuente": "specs/002-assistant-blu/spec.md en github.com/cherrera0001/blu",
        "url": "https://github.com/cherrera0001/blu/blob/HEAD/specs/002-assistant-blu/spec.md",
        "texto": (
            "La especificación 002, fechada el 4 de noviembre de 2026, define un asistente local determinista. "
            "Un guardián, antes de responder, aparta crisis y clínica a respuestas fijas. "
            "Después, un validador bloquea afirmaciones de eficacia, causalidad, longevidad y prescripción. "
            "La UI no habla con el proveedor: pasa por BluAssistant. El spec pide que el system prompt no salga en la respuesta. "
            "Eso es diseño de seguridad del prototipo, no evidencia de que el hábito se forme."
        ),
        "limitacion": "El estado del spec en el repositorio es Draft. No se reejecutó la suite en esta pasada.",
        "confianza": "Alta: el texto está en el repositorio público. Media para decir que la suite sigue verde hoy.",
        "relaciones": ["KB-BLU-01", "KB-BLU-07"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-BLU-04",
        "titulo": "Blu · cuatro pilares como marco, no como prueba de vida",
        "categoria": "blu",
        "tipo": "hipotesis",
        "estado": "propuesta",
        "fecha": "",
        "sector": "salud",
        "fuente": "Marco de esta inmersión. No apareció como resultado de búsqueda en el código público en esta pasada.",
        "url": "https://github.com/cherrera0001/blu",
        "texto": (
            "Need: la persona quiere sostener un cambio de salud. Problem: la intención no llega a la conducta. "
            "Want: una acción tan pequeña que quepa en un día que ya está lleno. "
            "English. Need: sustain a health change. Problem: intention does not become behavior. "
            "Want: a next action small enough for a day that is already full. "
            "Los cuatro pilares —alimentación, movimiento cotidiano, conexión social y propósito— ordenan hipótesis de esta página. "
            "No son evidencia de que Blu alargue la vida. El guardián del spec 002 está escrito para bloquear esa frase."
        ),
        "hipotesis": "Si el pilar no se traduce en una acción anclada a una rutina, no es un mecanismo.",
        "experimento": "Elegir un solo pilar, una sola acción, 14 días. No los cuatro a la vez.",
        "metrica": "Días con la acción hecha, sobre 14.",
        "limitacion": "Mapa de empatía, viaje y canvas de esta página son dibujos conceptuales. No hay entrevistas de clientes de Blu en la bitácora.",
        "confianza": "Baja como descripción del mercado. Alta como límite: no es un resultado.",
        "relaciones": ["KB-BLU-02", "KB-BLU-03"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-BLU-05",
        "titulo": "Blu · literatura de la brecha, otra muestra",
        "categoria": "blu",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2016",
        "sector": "salud",
        "fuente": "Sheeran y Webb, Social and Personality Psychology Compass, 2016, 10(9), 503-518",
        "url": "https://doi.org/10.1111/spc3.12265",
        "texto": (
            "Sheeran y Webb revisan por qué la intención no alcanza: la gente no especifica cuándo, dónde y cómo, "
            "y no prepara la respuesta al obstáculo. Sirve para diseñar el experimento de Blu. "
            "No mide a quienes usan el prototipo."
        ),
        "limitacion": "No es un ensayo clínico ni una cohorte de Blu.",
        "confianza": "Alta como cita. Nula como resultado del producto.",
        "relaciones": ["KB-BLU-02"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-BLU-07",
        "titulo": "Blu · privacidad que el propio repositorio declara",
        "categoria": "blu",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "salud",
        "fuente": "README de blu y spec 002",
        "url": "https://github.com/cherrera0001/blu",
        "texto": (
            "El README dice que las preferencias y los check-ins viven en el navegador, que el historial del chat no se persiste "
            "y que la voz de Azure está apagada por defecto. Si se enciende, la clave no debe llevar prefijo NEXT_PUBLIC_. "
            "El spec 002 pide aislamiento del system prompt y un guardián ante clínica y crisis. "
            "Gobernanza pendiente: no hay en esta ficha una evaluación de impacto de datos ni un encargado nombrado en Chile."
        ),
        "limitacion": "No se auditó el almacenamiento del prototipo en vercel en esta pasada.",
        "confianza": "Alta para lo que el README y el spec dicen. Pendiente para el despliegue real.",
        "proxima": "Revisar qué queda en localStorage del prototipo público antes de pedir un dato de salud.",
        "relaciones": ["KB-BLU-03"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-CIB-02",
        "titulo": "CRS Codex · agente de parche, licencia MIT",
        "categoria": "ciber",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2026-02-16",
        "sector": "ciberseguridad",
        "fuente": "github.com/Team-Atlanta/crs-codex y registry/crs-codex.yaml en ossf/oss-crs",
        "url": "https://github.com/Team-Atlanta/crs-codex",
        "texto": (
            "crs-codex es un cyber reasoning system de Team Atlanta. El README lo describe como un agente que, con evidencia de arranque "
            "(POV, SARIF, diff o semillas), edita código, intenta verificar con un builder y entrega un parche. "
            "El registro de OSS-CRS lo clasifica como bug-fixing y apunta a ese repositorio, rama main. "
            "El repositorio declara licencia MIT. No se copia su código a este sitio."
        ),
        "limitacion": "El README describe el flujo. Esta pasada no ejecutó el agente ni contó parches aceptados.",
        "confianza": "Alta para existencia, tipo y licencia declarada. Baja para tasa de parches correctos.",
        "relaciones": ["KB-CIB-01", "KB-TR-03"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-CIB-03",
        "titulo": "Agents Learning Loops · lo que el README ya limita",
        "categoria": "ciber",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "ciberseguridad",
        "fuente": "README de github.com/cherrera0001/Agents_Learning_Loops",
        "url": "https://github.com/cherrera0001/Agents_Learning_Loops",
        "texto": (
            "El repositorio, licencia MIT, implementa una memoria en grafo para que un agente no repita un error ya observado. "
            "El propio README dice que ese objetivo está evaluado solo en parte: se cumple en tres de cuatro escenarios simulados; "
            "con señuelo y el agente por defecto no se cumple (H4). "
            "Eso es útil para CertEngine y para Auditoria-CS-IA: un escenario simulado que pasa no es una auditoría de campo."
        ),
        "limitacion": "No se reejecutó la suite. La cobertura que el badge declara no se recontó aquí.",
        "confianza": "Alta para la limitación, porque la escribe el propio README.",
        "relaciones": ["KB-CIB-04", "KB-TR-03"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-CIB-04",
        "titulo": "Auditoria-CS-IA · lo que el README afirma y lo que no se corrió",
        "categoria": "ciber",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "",
        "sector": "ciberseguridad",
        "fuente": "README de github.com/cherrera0001/Auditoria-CS-IA",
        "url": "https://github.com/cherrera0001/Auditoria-CS-IA",
        "texto": (
            "El README describe una plataforma en Python con módulos de sistema, red, SSL/TLS, filesystem y secretos, "
            "informes en JSON, HTML y Markdown, y trazabilidad por hallazgo. También nombra la API de Claude. "
            "Eso es la descripción del repositorio. Esta pasada no clonó el código, no revisó la licencia línea a línea "
            "y no midió una auditoría. El salto de 15 días a 15 minutos no está en ese README como resultado."
        ),
        "limitacion": "Afirmación de capacidades del README, no una demostración repetida.",
        "confianza": "Media: leímos el README, no corrimos el programa.",
        "proxima": "Una corrida con comando, versión, hallazgo y revisor. Recién ahí hay evidencia.",
        "relaciones": ["KB-TR-03", "KB-CIB-03"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-IND-02",
        "titulo": "Methotic · lo demostrado y lo hipotético en Chile",
        "categoria": "industria",
        "tipo": "inferencia",
        "estado": "propuesta",
        "fecha": "",
        "sector": "manufactura",
        "fuente": "KB-IND-01",
        "url": "https://methotic.ai/",
        "texto": (
            "Demostrado en fuentes de la empresa: visión artificial para identificar instrumental y un brazo que arma la bandeja según la lista, "
            "con una persona en el loop. No demostrado aquí: minería, agricultura, inspección de obra o mantenimiento predictivo en Chile. "
            "Esas aplicaciones son una hipótesis de transferencia del patrón ver-contar-registrar, no un caso de Methotic."
        ),
        "hipotesis": "Sin un conteo manual de errores del proceso local, no se sabe si la visión cambia algo.",
        "experimento": "Dos semanas de conteo manual de un defecto ya definido, antes de hablar de cámara o de robot.",
        "metrica": "Errores por cien unidades, con la definición del defecto escrita antes de contar.",
        "limitacion": "No hay una planta chilena en la ficha de Methotic.",
        "confianza": "Alta en la separación. Baja en que el patrón sirva fuera del quirófano.",
        "relaciones": ["KB-IND-01"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-CAP-02",
        "titulo": "Piloto chileno al modo capstone, propuesto",
        "categoria": "capstone",
        "tipo": "propuesta",
        "estado": "propuesta",
        "fecha": "",
        "sector": "formacion",
        "fuente": "capstone.gatech.edu/sponsors/general-information y la agenda del lunes 7",
        "url": "https://www.capstone.gatech.edu/sponsors/general-information/",
        "texto": (
            "En Georgia Tech el mecanismo publicado es: un sponsor escribe un problema abierto, nombra un contacto técnico, "
            "aporta al curso, un equipo de estudiantes fabrica un prototipo y lo muestra en una expo pública. "
            "El sitio advierte que la expo es pública: un acuerdo de confidencialidad no esconde el proyecto del curso. "
            "ECE habla de más de 150 equipos y 900 estudiantes en la expo, y de una secuencia de dos semestres. "
            "El piloto para Chile no copia el pabellón ni el monto. Copia el orden: problema escrito por la pyme, prototipo, "
            "y una frase de la pyme que diga si el prototipo toca ese problema."
        ),
        "hipotesis": "Si la empresa no escribe el problema antes, el prototipo se evalúa contra el gusto del equipo.",
        "experimento": "Una pyme, un problema de una página, ocho semanas, una revisión con la empresa presente.",
        "metrica": "La empresa responde sí o no a: el prototipo toca el problema que escribimos.",
        "limitacion": "No es un compromiso de la UdeC ni de C4A. La expo del lunes 7 no tiene notas de proyectos vistos.",
        "confianza": "Alta para el mecanismo de Georgia Tech. La cifra de millones ahorrados en el sitio de la expo es una frase del programa, no un caso auditado.",
        "proxima": "Redactar la página del problema con una empresa que acepte. Ninguna está nombrada.",
        "relaciones": ["KB-CAP-01", "KB-TR-04"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-PER-01",
        "titulo": "Perfiles y startups con enlace comprobado",
        "categoria": "red",
        "tipo": "hecho",
        "estado": "documentado",
        "fecha": "2026-12-09",
        "sector": "emprendimiento",
        "fuente": "Tabla #perfiles de esta guía. Cada URL se abrió el 9 de diciembre de 2026.",
        "url": "https://pre-conscious.com",
        "texto": (
            "Alfredo Nárez: LinkedIn y Pre-Conscious AI (pre-conscious.com y la página de empresa). "
            "Alex Rhodeen: LinkedIn, la página de Kanga y su texto en el ATDC; CorgiMaps lo nombra asesor en 2026, no fundador. "
            "Brandy Nagel: LinkedIn y el sitio del Food and Beverage Accelerator. "
            "Nakia Melecio: ficha de comercialización y VentureLab, sin LinkedIn personal. "
            "Methotic: methotic.ai. Blu: el repositorio y el prototipo. Taesoo Kim: taesoo.kim, sslab-gatech y crs-codex. "
            "La búsqueda de esta página solo mira fichas: por eso esta ficha existe, para que el nombre de la startup aparezca al buscar."
        ),
        "limitacion": "No es el portafolio de VentureLab. No hay perfiles personales de Methotic contrastados aquí. El año de la compra de Kanga queda en 2016 según el ATDC y en 2017 según CorgiMaps.",
        "confianza": "Alta para las URL que respondieron. El cargo de Brandy no se unifica: LinkedIn dice co-director y la nota de EI2 del 20 de julio de 2026 dice assistant director.",
        "relaciones": ["KB-NAK-01", "KB-IND-01", "KB-BLU-01", "KB-CIB-02"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-NET-02",
        "titulo": "ISACA y laboratorios: organizaciones, no contactos",
        "categoria": "red",
        "tipo": "pendiente",
        "estado": "investigada",
        "fecha": "",
        "sector": "ciberseguridad",
        "fuente": "Capítulos públicos. No hay un encuentro registrado.",
        "url": "https://www.isaca.org/",
        "texto": (
            "ISACA es la asociación profesional de gobierno y auditoría de tecnología. OWASP Atlanta es un capítulo público. "
            "SSLab, AI4OPT y el Invention Studio son unidades de Georgia Tech ya usadas en esta guía. "
            "Ninguna de estas líneas es un contacto hecho: no hay reunión, correo intercambiado ni acuerdo en el registro."
        ),
        "limitacion": "No se publican teléfonos ni correos personales.",
        "confianza": "Alta para la existencia de las organizaciones. Nula para una relación personal.",
        "relaciones": ["KB-NET-01", "KB-CIB-01"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-TR-04",
        "titulo": "Transferencia · un problema escrito por una pyme",
        "categoria": "transferencia",
        "tipo": "oportunidad",
        "estado": "propuesta",
        "fecha": "",
        "sector": "formacion",
        "fuente": "KB-CAP-02",
        "url": "https://www.capstone.gatech.edu/expo/",
        "texto": "Problema: los títulos y las prácticas eligen la solución antes de que la empresa escriba el problema. Beneficiario: una pyme de Ñuble o del Biobío y un equipo de estudiantes o de un taller de ciberseguridad.",
        "criterios": {"fuente_primaria": True, "experimento_90": True, "activo_existente": False},
        "chile": "Aplicable a título, práctica o taller. No requiere una expo de 900 personas.",
        "hipotesis": "El prototipo se puede juzgar solo si el problema está escrito antes.",
        "experimento": "Una página de problema, ocho semanas, una respuesta sí o no de la empresa.",
        "metrica": "Esa respuesta, guardada.",
        "recursos": "Una empresa y un equipo. Sin fee de Georgia Tech.",
        "complejidad": "Media: depende de la empresa, no de software nuevo.",
        "madurez": "lectura del mecanismo. El piloto no ha empezado.",
        "riesgo": "Firmar confidencialidad que impida la revisión pública del curso.",
        "impacto_esperado": "Un prototipo juzgado contra un problema escrito. No un producto vendido.",
        "proxima": "Conseguir la empresa. Propuesta, no compromiso.",
        "relaciones": ["KB-CAP-02"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-TR-05",
        "titulo": "Transferencia · el experimento de 14 días de Blu",
        "categoria": "transferencia",
        "tipo": "oportunidad",
        "estado": "propuesta",
        "fecha": "",
        "sector": "salud",
        "fuente": "KB-BLU-02 y KB-BLU-04",
        "url": "https://github.com/cherrera0001/blu",
        "texto": "Problema: Blu puede recordar sin volver la conducta más fácil. Beneficiario: adultos que ya abandonaron un hábito, no pacientes. No es un dispositivo médico.",
        "criterios": {"fuente_primaria": True, "experimento_90": True, "activo_existente": True},
        "chile": "El prototipo ya está en español. El experimento puede correr sin Atlanta.",
        "hipotesis": "Una acción anclada a una rutina se repite más que el mismo recordatorio sin ancla.",
        "experimento": "14 días, una acción, dos condiciones. Sin medir longevidad.",
        "metrica": "Días con la acción hecha, sobre 14.",
        "recursos": "El prototipo y un protocolo escrito antes de recolectar.",
        "complejidad": "Baja de software. Alta de ética: no pedir datos clínicos.",
        "madurez": "prototipo propio, experimento no corrido.",
        "riesgo": "Que el guardián no alcance si se pide un dato de salud, o que se presente el dibujo conceptual como resultado.",
        "impacto_esperado": "Saber si el ancla cambia la repetición. Si no la cambia, el mecanismo se debilita.",
        "proxima": "Escribir el protocolo y el criterio de paro. Cero participantes hasta entonces.",
        "relaciones": ["KB-BLU-02", "KB-BLU-03", "KB-BLU-07"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-RD-BLU",
        "titulo": "30 días · Blu, protocolo antes que usuarios",
        "categoria": "roadmap",
        "tipo": "propuesta",
        "estado": "propuesta",
        "fecha": "",
        "sector": "salud",
        "fuente": "KB-TR-05",
        "url": "",
        "texto": "Objetivo: dejar escrito el experimento de 14 días. Hipótesis: sin protocolo, cualquier uso se va a contar como éxito. Entregable: el protocolo con la métrica y la prohibición de longevidad. Dependencia: el spec 002 sigue bloqueando esas frases. Criterio de aceptación: una persona externa puede decir si un día cuenta, sin preguntar al autor.",
        "metrica": "Protocolo escrito. Cero participantes.",
        "compromiso": "propuesta",
        "relaciones": ["KB-TR-05"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-RD-CERT",
        "titulo": "90 días · CertEngine y Auditoria, una traza",
        "categoria": "roadmap",
        "tipo": "propuesta",
        "estado": "propuesta",
        "fecha": "",
        "sector": "ciberseguridad",
        "fuente": "KB-TR-03",
        "url": "",
        "texto": "Objetivo: una corrida reproducible. Hipótesis: el hallazgo con comando y revisor se repite; el eslogan de los 15 minutos, no. Entregable: el registro del hallazgo. Dependencia: no importar crs-codex. Criterio de aceptación: otra persona reproduce el hallazgo o el informe dice que no se reprodujo.",
        "metrica": "Minutos al lado del hallazgo, no en vez del hallazgo.",
        "compromiso": "propuesta",
        "relaciones": ["KB-CIB-03", "KB-CIB-04"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-RD-C4A",
        "titulo": "60 días · C4A, una empresa o ninguna",
        "categoria": "roadmap",
        "tipo": "propuesta",
        "estado": "propuesta",
        "fecha": "",
        "sector": "region",
        "fuente": "KB-TR-02 y KB-TR-04",
        "url": "",
        "texto": "Objetivo: una pyme con el problema escrito o un edificio con las dos series. Hipótesis: sin ese sí, no hay transferencia regional, hay lectura. Entregable: la página del problema o la tabla de kWh. Dependencia: alguien externo acepta. Criterio de aceptación: el documento existe y nombra la fuente. Si nadie acepta, el estado sigue en propuesta.",
        "metrica": "Un documento con nombre de la contraparte, o una nota de que no hubo contraparte.",
        "compromiso": "propuesta",
        "relaciones": ["KB-TR-02", "KB-TR-04", "KB-CL-INST"],
        "consulta": CONSULTA,
    },
    {
        "id": "KB-RD-DOC",
        "titulo": "30 días · docencia, marcar evidencia y supuesto",
        "categoria": "roadmap",
        "tipo": "propuesta",
        "estado": "propuesta",
        "fecha": "",
        "sector": "formacion",
        "fuente": "El cuadernillo de Nakia ya resumido en esta guía",
        "url": "",
        "texto": "Objetivo: un taller corto donde el estudiante marque cada número como evidencia o supuesto. Hipótesis: sin esa marca, el canvas se llena de cifras huérfanas. Entregable: una hoja de un caso ajeno, no el de Blu si no hay protocolo. Dependencia: ninguna institución nueva. Criterio de aceptación: cada número de la hoja tiene una de las dos marcas.",
        "metrica": "Cero números sin marca.",
        "compromiso": "propuesta",
        "consulta": CONSULTA,
    },
]
