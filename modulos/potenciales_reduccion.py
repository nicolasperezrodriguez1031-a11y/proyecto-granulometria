import streamlit as st
import pandas as pd


# ============================================================
# DATOS DE POTENCIALES ESTÁNDAR DE REDUCCIÓN
# ============================================================

# Valores aproximados a 25 °C, referidos al electrodo
# estándar de hidrógeno (ESH).
#
# Todas las semirreacciones se expresan como reducciones.

POTENCIALES = [
    {
        "par": "Li⁺/Li",
        "reaccion": "Li⁺ + e⁻ → Li(s)",
        "potencial": -3.04
    },
    {
        "par": "K⁺/K",
        "reaccion": "K⁺ + e⁻ → K(s)",
        "potencial": -2.93
    },
    {
        "par": "Ca²⁺/Ca",
        "reaccion": "Ca²⁺ + 2e⁻ → Ca(s)",
        "potencial": -2.87
    },
    {
        "par": "Na⁺/Na",
        "reaccion": "Na⁺ + e⁻ → Na(s)",
        "potencial": -2.71
    },
    {
        "par": "Mg²⁺/Mg",
        "reaccion": "Mg²⁺ + 2e⁻ → Mg(s)",
        "potencial": -2.37
    },
    {
        "par": "Al³⁺/Al",
        "reaccion": "Al³⁺ + 3e⁻ → Al(s)",
        "potencial": -1.66
    },
    {
        "par": "Zn²⁺/Zn",
        "reaccion": "Zn²⁺ + 2e⁻ → Zn(s)",
        "potencial": -0.76
    },
    {
        "par": "Cr³⁺/Cr",
        "reaccion": "Cr³⁺ + 3e⁻ → Cr(s)",
        "potencial": -0.74
    },
    {
        "par": "Fe²⁺/Fe",
        "reaccion": "Fe²⁺ + 2e⁻ → Fe(s)",
        "potencial": -0.44
    },
    {
        "par": "Ni²⁺/Ni",
        "reaccion": "Ni²⁺ + 2e⁻ → Ni(s)",
        "potencial": -0.25
    },
    {
        "par": "Sn²⁺/Sn",
        "reaccion": "Sn²⁺ + 2e⁻ → Sn(s)",
        "potencial": -0.14
    },
    {
        "par": "Pb²⁺/Pb",
        "reaccion": "Pb²⁺ + 2e⁻ → Pb(s)",
        "potencial": -0.13
    },
    {
        "par": "H⁺/H₂",
        "reaccion": "2H⁺ + 2e⁻ → H₂(g)",
        "potencial": 0.00
    },
    {
        "par": "Cu²⁺/Cu⁺",
        "reaccion": "Cu²⁺ + e⁻ → Cu⁺",
        "potencial": 0.16
    },
    {
        "par": "Cu²⁺/Cu",
        "reaccion": "Cu²⁺ + 2e⁻ → Cu(s)",
        "potencial": 0.34
    },
    {
        "par": "Cu⁺/Cu",
        "reaccion": "Cu⁺ + e⁻ → Cu(s)",
        "potencial": 0.52
    },
    {
        "par": "I₂/I⁻",
        "reaccion": "I₂ + 2e⁻ → 2I⁻",
        "potencial": 0.54
    },
    {
        "par": "Fe³⁺/Fe²⁺",
        "reaccion": "Fe³⁺ + e⁻ → Fe²⁺",
        "potencial": 0.77
    },
    {
        "par": "Ag⁺/Ag",
        "reaccion": "Ag⁺ + e⁻ → Ag(s)",
        "potencial": 0.80
    },
    {
        "par": "Br₂/Br⁻",
        "reaccion": "Br₂ + 2e⁻ → 2Br⁻",
        "potencial": 1.09
    },
    {
        "par": "O₂/H₂O",
        "reaccion": "O₂ + 4H⁺ + 4e⁻ → 2H₂O",
        "potencial": 1.23
    },
    {
        "par": "Cl₂/Cl⁻",
        "reaccion": "Cl₂ + 2e⁻ → 2Cl⁻",
        "potencial": 1.36
    },
    {
        "par": "Au³⁺/Au",
        "reaccion": "Au³⁺ + 3e⁻ → Au(s)",
        "potencial": 1.50
    }
]


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def formatear_potencial(valor):
    """
    Formatea el potencial con signo y coma decimal.
    """

    numero = f"{valor:+.2f}"
    return "0,00" if numero in ("+0.00", "-0.00") else numero.replace(".", ",")


def obtener_potencial(nombre_par):
    """
    Busca el potencial estándar de un par redox.
    """

    for elemento in POTENCIALES:

        if elemento["par"] == nombre_par:
            return elemento["potencial"]

    return None


# ============================================================
# FUNCIONES EXCLUSIVAS DEL ASISTENTE DE IA
# ============================================================

def construir_pregunta_potenciales(
    par_catodo,
    par_anodo,
    potencial_catodo,
    potencial_anodo,
    diferencia_potencial
):
    """
    Construye las instrucciones específicas para la IA.

    Esta función no modifica los cálculos ni los resultados
    de la calculadora.
    """

    reaccion_catodo = next(
        elemento["reaccion"]
        for elemento in POTENCIALES
        if elemento["par"] == par_catodo
    )

    reaccion_anodo_reduccion = next(
        elemento["reaccion"]
        for elemento in POTENCIALES
        if elemento["par"] == par_anodo
    )

    # Invertir la semirreacción tabulada del ánodo
    # exclusivamente para informar a la IA.

    reactivos_anodo, productos_anodo = (
        reaccion_anodo_reduccion.split("→", 1)
    )

    reaccion_anodo_oxidacion = (
        f"{productos_anodo.strip()} → "
        f"{reactivos_anodo.strip()}"
    )

    # --------------------------------------------------------
    # CONTEXTO SEGÚN EL SIGNO DEL POTENCIAL
    # --------------------------------------------------------

    if diferencia_potencial < 0:

        tension_reversible = (
            f"{abs(diferencia_potencial):.2f}"
            .replace(".", ",")
        )

        contexto_signo = f"""
La reacción global seleccionada no es espontánea
en condiciones estándar.

Para impulsar la reacción en el sentido seleccionado
mediante electrólisis se requiere aporte externo
de energía eléctrica.

La magnitud de la tensión reversible mínima teórica
en condiciones estándar es {tension_reversible} V.

Este valor representa el límite termodinámico reversible,
no la tensión real necesaria para mantener una corriente
de operación.

En condiciones reales, la tensión requerida depende
del potencial reversible correspondiente a la composición
real, los sobrepotenciales y las pérdidas óhmicas.

No presentes el signo negativo como una anomalía,
discrepancia, error o fallo operativo.

La reacción inversa es termodinámicamente favorable
en condiciones estándar.
"""

    elif diferencia_potencial > 0:

        contexto_signo = """
La reacción global seleccionada es termodinámicamente
espontánea en condiciones estándar.

La configuración corresponde a una reacción favorable
en sentido galvánico bajo dichas condiciones.

No afirmes que necesariamente se producirá una reacción
rápida, completa o selectiva.

No presentes el potencial positivo como una tensión
externa mínima requerida para electrólisis.

El potencial estándar positivo no garantiza que exista
corriente efectiva sin un circuito adecuado ni demuestra
el funcionamiento experimental de una celda.
"""

    else:

        contexto_signo = """
El potencial estándar de celda es 0,00 V.

No existe fuerza electromotriz estándar neta para
la combinación seleccionada.

Este resultado es válido y no constituye una anomalía.

No implica ausencia de corriente bajo cualquier
condición real ni demuestra equilibrio experimental.

Una fuente externa puede impulsar procesos
electrolíticos aun cuando el potencial estándar
de celda sea cero.

No confundas este resultado con el potencial
convencional de referencia del electrodo estándar
de hidrógeno.
"""

    # --------------------------------------------------------
    # CONTEXTO PARA PARES REDOX IDÉNTICOS
    # --------------------------------------------------------

    if par_catodo == par_anodo:

        contexto_pares = """
Se ha seleccionado el mismo par redox para ambos
electrodos.

Las semirreacciones catódica y anódica son inversas.

En condiciones estándar, al sumarlas y cancelar
las especies idénticas, no existe una transformación
química global neta.

Si corresponde a un par ion metálico/metal,
puede existir transferencia de metal desde un ánodo
soluble hacia el cátodo cuando se aplica corriente.

La electrorefinación puede utilizar esta configuración,
pero no afirmes que existe refinación efectiva sin
información sobre la composición y las impurezas.

Una diferencia de actividad entre compartimentos
puede generar una celda de concentración.

Los cambios de actividad modifican el potencial E,
no el potencial estándar E° a temperatura fija.
"""

    else:

        contexto_pares = """
Los pares redox seleccionados son diferentes.

Construye la reacción global sumando la reducción
catódica y la oxidación anódica.

Iguala previamente la cantidad de electrones mediante
coeficientes estequiométricos cuando sea necesario.

Cancela los electrones y las especies comunes
que correspondan.

Comprueba la conservación de átomos y carga eléctrica.

Nunca multipliques los potenciales estándar por los
coeficientes estequiométricos de las semirreacciones.
"""

    # --------------------------------------------------------
    # CONTEXTO SEGÚN LA REACCIÓN ANÓDICA
    # --------------------------------------------------------

    if par_anodo == "O₂/H₂O":

        contexto_anodo = """
La reacción anódica seleccionada es la oxidación
del agua:

2H₂O → O₂ + 4H⁺ + 4e⁻

Esta reacción produce oxígeno y protones.

En electroobtención convencional con un ánodo
adecuado e insoluble, la evolución de oxígeno
es una reacción anódica esperada.

No la clasifiques automáticamente como una
reacción parásita.

La selección del par O₂/H₂O no demuestra por sí
sola el material ni la estabilidad del ánodo real.

Si explicas el efecto de Nernst, a pH fijo una
disminución de la presión parcial de O₂ disminuye
el potencial de reducción del par O₂/H₂O.

En esta configuración, al disminuir el potencial
de reducción anódico, aumenta E de celda,
manteniendo constante el potencial catódico.

Si E de celda es negativo, este cambio reduce
la magnitud de la tensión reversible requerida
mientras se mantenga dicho signo.

No propongas modificar la presión de oxígeno
como recomendación rutinaria de operación.
"""

    elif reaccion_anodo_reduccion.split("→", 1)[1].strip().endswith("(s)"):

        contexto_anodo = """
La semirreacción anódica seleccionada corresponde
a la oxidación de un metal sólido.

El metal se transforma en su especie oxidada
según la semirreacción indicada.

Interpreta esta configuración como disolución
anódica del metal y comportamiento de ánodo
soluble en el modelo seleccionado.

No confundas esta reacción con la oxidación
del agua en un ánodo insoluble.

No introduzcas evolución de oxígeno, presión
parcial de oxígeno ni recomendaciones sobre gases
como si correspondieran a la reacción anódica
seleccionada.

No afirmes que se trata necesariamente de
electroobtención convencional o electrorefinación.
"""

    else:

        contexto_anodo = """
Explica exclusivamente la oxidación correspondiente
al par redox seleccionado para el ánodo.

No clasifiques el ánodo como soluble o insoluble
sin que la semirreacción y los datos lo permitan.

Distingue la especie que se oxida del material
físico del electrodo.

No sustituyas la reacción anódica seleccionada
por la oxidación del agua u otra reacción.
"""

    # --------------------------------------------------------
    # CONTEXTO SEGÚN LA REACCIÓN CATÓDICA
    # --------------------------------------------------------

    if reaccion_catodo.split("→", 1)[1].strip().endswith("(s)"):

        contexto_catodo = """
La semirreacción catódica seleccionada corresponde
a la reducción de una especie metálica para formar
metal sólido.

Explica que representa la reacción teórica
de deposición del metal seleccionado.

No garantices que el metal pueda depositarse
desde cualquier electrolito acuoso.

Para metales muy activos, la reducción del agua
o la evolución de hidrógeno pueden impedir
o competir con la deposición metálica en medios
acuosos, según las condiciones.

No presupongas que el electrolito es acuoso
si su composición no fue proporcionada.

La viabilidad termodinámica estándar no garantiza
viabilidad experimental, selectividad ni calidad
del depósito.
"""

    else:

        contexto_catodo = """
Explica la reducción correspondiente al par
catódico seleccionado.

No describas formación de un depósito metálico
si la semirreacción no produce metal sólido.

No sustituyas la reacción seleccionada por otra.
"""

    # --------------------------------------------------------
    # INSTRUCCIONES ESPECÍFICAS PARA LA IA
    # --------------------------------------------------------

    pregunta_ia = f"""
Actúa como especialista en electroquímica y
metalurgia extractiva.

Interpreta exclusivamente el cálculo de potencial
estándar de celda realizado por la calculadora.

Los resultados proporcionados son valores teóricos
de referencia, no mediciones experimentales.

============================================================
DATOS DE LA CALCULADORA
============================================================

Temperatura de referencia: 25 °C.

Referencia: electrodo estándar de hidrógeno (ESH).

Par redox seleccionado para el cátodo:
{par_catodo}

Semirreacción catódica de reducción:
{reaccion_catodo}

Potencial estándar de reducción del cátodo:
{formatear_potencial(potencial_catodo)} V

Par redox seleccionado para el ánodo:
{par_anodo}

Semirreacción anódica tabulada como reducción:
{reaccion_anodo_reduccion}

Potencial estándar del ánodo expresado como reducción:
{formatear_potencial(potencial_anodo)} V

Semirreacción anódica en sentido de oxidación:
{reaccion_anodo_oxidacion}

Potencial estándar de celda calculado:
{formatear_potencial(diferencia_potencial)} V

============================================================
INTERPRETACIÓN TERMODINÁMICA ESPECÍFICA
============================================================

{contexto_signo}

============================================================
RELACIÓN ENTRE LOS PARES REDOX
============================================================

{contexto_pares}

============================================================
INTERPRETACIÓN DE LA REACCIÓN ANÓDICA
============================================================

{contexto_anodo}

============================================================
INTERPRETACIÓN DE LA REACCIÓN CATÓDICA
============================================================

{contexto_catodo}

============================================================
REGLAS ELECTROQUÍMICAS OBLIGATORIAS
============================================================

1. POTENCIALES ESTÁNDAR

Ambos potenciales tabulados corresponden a
semirreacciones escritas como reducciones.

El potencial estándar de celda se obtiene
restando el potencial estándar de reducción
del ánodo al potencial estándar de reducción
del cátodo.

No cambies el signo del potencial anódico y
después vuelvas a restarlo.

La semirreacción del ánodo debe escribirse
en sentido de oxidación al construir la
reacción global.

Nunca describas una reacción global como
la suma de dos reducciones.

Conserva los resultados numéricos entregados
por la calculadora.

No multipliques los potenciales por coeficientes
estequiométricos.

El potencial se expresa en voltios (V).
No debe confundirse con potencia eléctrica.

2. ESPONTANEIDAD Y TENSIÓN DE OPERACIÓN

Un potencial estándar positivo indica una
reacción termodinámicamente favorable en
el sentido seleccionado.

Un potencial estándar negativo indica una
reacción no espontánea en el sentido seleccionado.

Un potencial estándar nulo indica ausencia
de fuerza electromotriz estándar neta.

Ninguno de estos signos constituye por sí
mismo una anomalía o un error de cálculo.

Si el potencial estándar es negativo, explica
explícitamente la necesidad de aporte externo
de energía eléctrica para impulsar la reacción
en condiciones estándar.

Informa la tensión reversible mínima estándar
proporcionada en el contexto correspondiente.

Diferencia esa magnitud teórica de la tensión
real necesaria para operar una celda.

La tensión real depende de las condiciones
del electrolito, los sobrepotenciales y
las pérdidas óhmicas.

No inventes una tensión operativa real.

3. CONDICIONES ESTÁNDAR Y ECUACIÓN DE NERNST

Distingue rigurosamente entre:

- Potencial estándar de reducción E°.
- Potencial estándar de celda E° de celda.
- Potencial de reducción E en condiciones
  no estándar.
- Potencial reversible E de celda.
- Tensión real de operación.

A temperatura fija, las variaciones de actividad,
concentración, pH y presión de gases modifican
el potencial E, no el potencial estándar E°.

No escribas que una variación de concentración
modifica E° de celda.

Los estados estándar se definen mediante
actividades y fugacidades de referencia.

No identifiques automáticamente actividad
unitaria con concentración de 1 mol/L.

La actividad es una magnitud adimensional.

Para un par ion metálico/metal sólido puro,
a temperatura fija, aumentar la actividad
del ion metálico aumenta su potencial de
reducción E.

Si ese par corresponde al cátodo, aumenta
E de celda manteniendo las demás condiciones.

Si corresponde al ánodo, disminuye E de celda
manteniendo las demás condiciones.

Para otros pares redox, determina el sentido
del cambio mediante la semirreacción de
reducción y su cociente de reacción.

No generalices la relación anterior a todos
los pares sin revisar su estequiometría.

La dependencia de Nernst es logarítmica
respecto a las actividades correspondientes,
no directamente proporcional a la actividad.

El pH puede modificar directamente el potencial
cuando intervienen protones en la semirreacción.

También puede influir indirectamente mediante
especiación, complejación o precipitación.

No atribuyas a la temperatura un efecto
de signo universal.

No realices cálculos de Nernst sin disponer
de las actividades y demás condiciones
necesarias.

4. ALCANCE METALÚRGICO

Analiza únicamente los pares seleccionados.

No introduzcas otros metales, reacciones
anódicas o configuraciones industriales
que no aporten a la interpretación.

Distingue una reacción teórica seleccionada
de una reacción experimentalmente observada.

No confundas electroobtención, electrorefinación,
electrodeposición y funcionamiento galvánico.

No presupongas la composición del electrolito,
el material del electrodo ni las condiciones
de operación cuando no fueron proporcionados.

No atribuyas al potencial estándar información
sobre velocidad de reacción, eficiencia de
corriente, selectividad, calidad del depósito,
consumo energético real o corriente efectiva.

La espontaneidad termodinámica no garantiza
una reacción rápida ni completa.

5. COHERENCIA Y VALIDACIÓN

La comprobación de la resta de potenciales
solo demuestra coherencia aritmética.

No constituye una validación experimental.

No afirmes que existen anomalías operativas,
corrosión, pasivación, precipitación, arrastre,
impurezas o reacciones secundarias sin evidencia.

Si mencionas posibles fenómenos, identifícalos
claramente como posibilidades condicionadas
a las características del sistema.

No presentes hipótesis como diagnósticos
confirmados.

No clasifiques causas por probabilidad
sin información que lo justifique.

6. RECOMENDACIONES TÉCNICAS

Formula únicamente recomendaciones pertinentes
a los pares redox seleccionados.

Prioriza, cuando corresponda:

- Medición del potencial de los electrodos
  frente a un electrodo de referencia adecuado.
- Registro de la temperatura y composición
  del electrolito.
- Medición de pH cuando resulte pertinente.
- Determinación de las concentraciones
  analíticas de las especies relevantes.
- Registro de la tensión y corriente si
  existe una celda experimental en operación.

Los potenciales medidos frente a otro electrodo
de referencia deben convertirse a la escala
del ESH antes de compararlos directamente
con valores tabulados en dicha escala.

Distingue concentración analítica total,
concentración de especie libre y actividad.

No afirmes que AAS o ICP determinan directamente
la actividad iónica o la especiación.

No recomiendes medir presión parcial de oxígeno
si no es pertinente para las reacciones
seleccionadas.

No recomiendes modificar condiciones de
operación sin datos experimentales.

No confundas corriente de corrosión con
corriente de electrólisis.

No afirmes que la polarización lineal por sí
sola permite separar pérdidas óhmicas y
sobrepotenciales cinéticos.

No inventes tolerancias, porcentajes, rangos,
mediciones, fuentes ni condiciones operativas.

No propongas ensayos experimentales extensos
o innecesarios.

Si se incluye una comprobación experimental,
debe ser breve, opcional y directamente
relacionada con los pares seleccionados.

7. REDACCIÓN Y PRESENTACIÓN

Redacta íntegramente en español técnico,
profesional, claro y conciso.

Utiliza correctamente los términos:

- Potencial estándar de reducción.
- Potencial estándar de celda.
- Potencial reversible.
- Tensión eléctrica.
- Reducción catódica.
- Oxidación anódica.
- Ánodo soluble.
- Ánodo insoluble.
- Sobrepotencial.
- Pérdidas óhmicas.
- Actividad iónica.
- Electrodo estándar de hidrógeno.

Utiliza dos decimales y coma decimal para
todos los resultados numéricos de potencial.

Conserva el signo positivo o negativo
cuando corresponda.

Representa el potencial nulo como 0,00 V,
nunca como -0,00 V.

Utiliza símbolos químicos Unicode legibles,
por ejemplo:

Cu²⁺
Zn²⁺
Ag⁺
Fe³⁺
H⁺
H₂
O₂
H₂O
e⁻
E°

Escribe las semirreacciones y reacciones
químicas en líneas independientes mediante
símbolos Unicode y flechas químicas.

No utilices comandos LaTeX, delimitadores
matemáticos, barras invertidas, llaves,
subíndices escritos con guion bajo ni
nombres de variables de programación.

No muestres instrucciones internas de la IA.

No escribas frases como:

- Según las instrucciones proporcionadas.
- No he recalculado los resultados.
- No debo inventar datos.
- No se me permite realizar el cálculo.

Aplica las instrucciones sin mencionarlas
en la respuesta visible.

============================================================
ESTRUCTURA OBLIGATORIA DE LA RESPUESTA
============================================================

Utiliza exclusivamente las siguientes
cuatro secciones principales.

## 1. Resultados

Presenta de forma breve:

- Par redox del cátodo.
- Par redox del ánodo.
- Potencial estándar de reducción del cátodo.
- Potencial estándar de reducción del ánodo.
- Potencial estándar de celda.
- Interpretación termodinámica del signo.

Si el potencial estándar es negativo,
incluye la tensión reversible mínima
estándar y aclara que no es la tensión
real de operación.

## 2. Explicación metalúrgica

Presenta:

- Semirreacción catódica de reducción.
- Semirreacción anódica de oxidación.
- Reacción global balanceada.

Escribe cada reacción en una línea
independiente y con nomenclatura
química correcta.

Si los pares son idénticos, explica
la cancelación de las semirreacciones
y la ausencia de transformación química
global neta en el modelo estándar.

Explica brevemente el significado
metalúrgico de la configuración.

No introduzcas reacciones ajenas
a los pares seleccionados.

## 3. Análisis técnico

Explica la coherencia del cálculo
y su interpretación termodinámica.

Distingue potencial estándar, potencial
en condiciones no estándar y tensión
real de operación.

Menciona únicamente las limitaciones
y variables relevantes para los pares
seleccionados.

No presentes resultados negativos
o nulos como anomalías.

No afirmes que la coherencia matemática
demuestra un comportamiento experimental.

## 4. Recomendaciones

Incluye entre una y tres recomendaciones
breves, específicas y técnicamente
justificadas.

No repitas la explicación metalúrgica
ni el análisis técnico.

No añadas ensayos experimentales
obligatorios, diseños factoriales ni
listas de variables innecesarias.

Finaliza con una conclusión breve
que resuma el resultado y su principal
limitación.

La extensión total debe ser moderada.
Prioriza la precisión electroquímica
sobre la cantidad de contenido.
"""

    return pregunta_ia


# ============================================================
# PÁGINA PRINCIPAL
# ============================================================

def mostrar_potenciales_reduccion():

    st.title("🔋 Potenciales Estándar de Reducción")

    st.write(
        "Consulta los potenciales estándar de reducción "
        "de distintas especies químicas y calcula "
        "la diferencia de potencial entre dos pares redox."
    )

    st.markdown("---")

    # ========================================================
    # 1. TABLA DE POTENCIALES ESTÁNDAR
    # ========================================================

    st.header("1. Tabla de Potenciales Estándar")

    st.write(
        "La siguiente tabla presenta valores de referencia "
        "de potenciales estándar de reducción a 25 °C. "
        "Los valores pueden variar ligeramente según "
        "la fuente y las convenciones utilizadas."
    )

    datos_tabla = []

    for elemento in POTENCIALES:

        datos_tabla.append(
            {
                "Par redox": elemento["par"],
                "Semirreacción de reducción":
                    elemento["reaccion"],
                "E° (V)": elemento["potencial"]
            }
        )

    tabla = pd.DataFrame(datos_tabla)

    st.dataframe(
        tabla,
        use_container_width=True,
        hide_index=True,
        column_config={
            "E° (V)": st.column_config.NumberColumn(
                "E° (V)",
                format="%.2f"
            )
        }
    )

    st.caption(
        "Los valores corresponden a semirreacciones "
        "escritas en sentido de reducción."
    )

    st.markdown("---")

    # ========================================================
    # 2. CALCULADORA INTERACTIVA
    # ========================================================

    st.header(
        "2. Calculadora de Potencial Estándar de Celda"
    )

    st.write(
        "Selecciona dos pares redox para calcular "
        "la diferencia de potencial estándar "
        "de una celda electroquímica."
    )

    nombres_pares = [
        elemento["par"]
        for elemento in POTENCIALES
    ]

    columna_catodo, columna_anodo = st.columns(2)

    # --------------------------------------------------------
    # SELECCIÓN DEL CÁTODO
    # --------------------------------------------------------

    with columna_catodo:

        par_catodo = st.selectbox(
            "Par redox del cátodo (reducción)",
            options=nombres_pares,
            index=None,
            placeholder="Selecciona el par redox del cátodo",
            key="potencial_par_catodo"
        )

    # --------------------------------------------------------
    # SELECCIÓN DEL ÁNODO
    # --------------------------------------------------------

    with columna_anodo:

        par_anodo = st.selectbox(
            "Par redox del ánodo (oxidación)",
            options=nombres_pares,
            index=None,
            placeholder="Selecciona el par redox del ánodo",
            key="potencial_par_anodo"
        )

    # --------------------------------------------------------
    # CÁLCULO DE POTENCIALES
    # --------------------------------------------------------

    # Los resultados permanecen en 0,00 V
    # mientras no se seleccionen ambos pares redox.

    calculo_completo = (
        par_catodo is not None
        and par_anodo is not None
    )

    potencial_catodo = 0.0
    potencial_anodo = 0.0
    diferencia_potencial = 0.0

    if calculo_completo:

        potencial_catodo = obtener_potencial(par_catodo)

        potencial_anodo = obtener_potencial(par_anodo)

        diferencia_potencial = (
            potencial_catodo - potencial_anodo
        )

    # --------------------------------------------------------
    # RESULTADOS
    # --------------------------------------------------------

    st.markdown("### 📊 Resultados del Cálculo")

    st.write(
        "Se muestran el potencial estándar de reducción "
        "del cátodo, el potencial estándar del ánodo "
        "expresado como reducción y el potencial "
        "estándar resultante de la celda."
    )

    r1, r2, r3 = st.columns(3)

    with r1:

        st.metric(
            "E° del cátodo",
            (
                f"{formatear_potencial(potencial_catodo)} V"
                if calculo_completo
                else "0,00 V"
            )
        )

    with r2:

        st.metric(
            "E° del ánodo (como reducción)",
            (
                f"{formatear_potencial(potencial_anodo)} V"
                if calculo_completo
                else "0,00 V"
            )
        )

    with r3:

        st.metric(
            "E° de celda",
            (
                f"{formatear_potencial(diferencia_potencial)} V"
                if calculo_completo
                else "0,00 V"
            )
        )

    if not calculo_completo:

        st.info(
            "Selecciona el par redox del cátodo y "
            "el par redox del ánodo para obtener "
            "los potenciales estándar y calcular "
            "el potencial de celda. "
            "Los valores 0,00 V son iniciales "
            "y no representan un cálculo realizado."
        )

    # --------------------------------------------------------
    # FÓRMULA
    # --------------------------------------------------------

    st.markdown("### Fórmula del Potencial de Celda")

    st.latex(
        r"E^\circ_{celda}="
        r"E^\circ_{catodo}-E^\circ_{anodo}"
    )

    # --------------------------------------------------------
    # INTERPRETACIÓN DEL RESULTADO
    # --------------------------------------------------------

    st.markdown("### Interpretación del Resultado")

    if not calculo_completo:

        st.info(
            "La interpretación estará disponible "
            "cuando se seleccionen ambos pares redox "
            "y se calcule el potencial estándar "
            "de la celda."
        )

    elif par_catodo == par_anodo:

        st.info(
            "Seleccionaste el mismo par redox "
            "para ambos electrodos. "
            "Con los mismos estados estándar, "
            "la diferencia de potencial es cero."
        )

    elif diferencia_potencial > 0:

        st.success(
            "E° de celda positivo: la reacción "
            "global, con las semirreacciones "
            "seleccionadas, es espontánea "
            "en condiciones estándar."
        )

    elif diferencia_potencial < 0:

        st.warning(
            "E° de celda negativo: la reacción "
            "global escrita no es espontánea "
            "en condiciones estándar. "
            "La reacción inversa presenta "
            "un potencial positivo."
        )

    else:

        st.info(
            "E° de celda igual a cero: "
            "no existe una fuerza electromotriz "
            "estándar neta para la combinación "
            "seleccionada."
        )

    st.caption(
        "El potencial del ánodo se introduce "
        "como potencial de reducción, aunque "
        "la semirreacción anódica ocurre "
        "en sentido de oxidación."
    )

    # ========================================================
    # 3. EXPLICACIÓN DEL RESULTADO CON IA
    # ========================================================

    st.markdown("---")
    st.header("3. 🤖 Explicación del resultado con IA")

    st.write(
        "Solicita al asistente metalúrgico una interpretación "
        "del potencial estándar de celda calculado."
    )

    # La versión permite invalidar respuestas anteriores
    # almacenadas en la sesión tras actualizar la IA.

    firma_ia = (
        "potenciales_ia_v2",
        par_catodo,
        par_anodo
    )

    if st.session_state.get("potenciales_ia_firma") != firma_ia:

        st.session_state.pop(
            "potenciales_ia_respuesta",
            None
        )

        st.session_state.pop(
            "potenciales_ia_modelo",
            None
        )

        st.session_state["potenciales_ia_firma"] = firma_ia

    if st.button(
        "🤖 Explicar resultado con IA",
        key="potenciales_explicar_resultado_ia",
        use_container_width=True,
        disabled=not calculo_completo
    ):

        from modulos.asistente import (
            obtener_api_key,
            generar_respuesta,
            interpretar_error
        )

        api_key = obtener_api_key()

        if not api_key:

            st.error(
                "No se encontró una clave API de OpenAI o Gemini."
            )

            st.info(
                "Configura OPENAI_API_KEY o GEMINI_API_KEY en "
                ".streamlit/secrets.toml para activar la explicación."
            )

        else:

            indicador_ia = st.empty()

            try:

                pregunta_ia = construir_pregunta_potenciales(
                    par_catodo=par_catodo,
                    par_anodo=par_anodo,
                    potencial_catodo=potencial_catodo,
                    potencial_anodo=potencial_anodo,
                    diferencia_potencial=diferencia_potencial
                )

                respuesta_ia, modelo_ia = generar_respuesta(
                    api_key=api_key,
                    mensajes=[],
                    pregunta=pregunta_ia,
                    indicador=indicador_ia,
                    tipo_asistente="calculadora",
                    calculadora="potenciales"
                )

                st.session_state[
                    "potenciales_ia_respuesta"
                ] = respuesta_ia

                st.session_state[
                    "potenciales_ia_modelo"
                ] = modelo_ia

            except Exception as error:

                st.error(interpretar_error(error))

            finally:

                indicador_ia.empty()

    if not calculo_completo:

        st.info(
            "Selecciona los pares redox del cátodo y del ánodo "
            "para habilitar la explicación con IA."
        )

    elif st.session_state.get("potenciales_ia_respuesta"):

        st.markdown("### 🤖 Interpretación del asistente")

        st.markdown(
            st.session_state["potenciales_ia_respuesta"]
        )

        if st.session_state.get("potenciales_ia_modelo"):

            st.caption(
                f"Modelo utilizado: "
                f"{st.session_state['potenciales_ia_modelo']}"
            )