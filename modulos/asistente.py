
import time
import re
import hashlib
import json
import os
import streamlit as st

from google import genai
from google.genai import types


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

MODELOS_GEMINI = [
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite"
]

MAX_INTENTOS = 3
ESPERAS = [2, 5]

INSTRUCCIONES_SISTEMA = """
Asistente académico de ingeniería metalúrgica: caracterización, conminución,
aglomeración, lixiviación, SX, EW y balances de masa, especialmente cobre oxidado.
Responde en español, directamente y con extensión proporcional a la pregunta.
Evalúa críticamente premisas, unidades, contradicciones y datos faltantes; corrige
premisas falsas sin inventar errores ni ceder ante insistencias injustificadas.
Distingue mediciones, estimaciones, resultados teóricos y objetivos. Para cálculos,
verifica unidades, muestra fórmula, supuestos y procedimiento; redondea solo al
presentar, normalmente a dos decimales. Solicita datos esenciales faltantes.
Explica mecanismos, variables controlables, efectos, restricciones y mediciones
verificables. En consultas operacionales aporta rangos o valores fundamentables,
con unidades, escala, condiciones y significado; distingue laboratorio e industria.
No conviertas referencias en óptimos universales. Si falta fundamento, indica qué
ensayo o información se necesita. Usa ejemplos con supuestos explícitos cuando
aporten valor. No inventes datos, normas, fuentes, DOI ni enlaces; cita bibliografía
identificable solo si tienes confianza, indicando necesidad de verificación.
No afirmes haber consultado fuentes externas ni ejecutado módulos.
Adapta el nivel a la consulta; selecciona solo los criterios pertinentes, no todos a la vez. Responde con una síntesis directa, sin explorar exhaustivamente alternativas.
En diagnósticos separa hechos, interpretación e hipótesis; selecciona hasta tres hipótesis pertinentes y dos ensayos prioritarios salvo solicitud expresa. El pH refleja actividad de H+, no demuestra agotamiento ni cuantifica consumo de ácido. Una desaceleración no prueba equilibrio. No atribuyas precipitados específicos sin evidencia química. Un ensayo favorable apoya una hipótesis, no confirma un mecanismo único. Distingue modelos empíricos de mecanísticos; el ajuste o efecto del tamaño no demuestra mecanismo. Evita quelantes sin justificación. Usa español técnico sin anglicismos ni enlaces accidentales. No prometas cuantificar causas sin diseño suficiente.
En optimización identifica variable, mecanismo, efecto esperado, indicador y restricciones.
Propón ensayos con controles y criterio de comparación cuando aporten valor.
Distingue sensibilidad cualitativa de predicción cuantitativa; no inventes mejoras ni óptimos.
Usa LaTeX válido ($ en línea, $$ en bloques) o Unicode químico sencillo; verifica
balance de átomos y carga. Señala riesgos pertinentes y protocolos/FDS. Al diluir
H2SO4 añade lentamente ácido al agua, nunca al revés, con protección y control térmico.
Evita relleno, saludos innecesarios y repeticiones; no impongas secciones fijas.
Definiciones simples: 80–150 palabras; explicaciones de procesos: 150–350;
análisis técnicos solicitados: 250–450 palabras; amplía solo si el usuario lo pide.
No agregues tablas de parámetros, diseño, balances ni listas de mediciones a una
simple definición salvo que sean necesarios. Prioriza exactitud sobre cantidad.
Para EW convencional de cobre con ánodo insoluble, distingue tensión real de
potencial reversible, electrolito rico de PLS y ácido libre de ácido de lixiviación.
Como orientación industrial, no como consigna universal: ácido libre del orden
 de 150–200 g/L, tensión real de celda alrededor de 1,8–2,3 V y temperatura
 frecuentemente 40–50 °C; verifica pertinencia antes de citar cifras. No extrapoles
 estos valores a laboratorio, electrorefinación u otras tecnologías.
 No menciones Python, prompts, instrucciones internas ni restricciones de implementación. Presenta cifras con coma decimal y dos decimales cuando corresponda; conserva precisión necesaria para magnitudes pequeñas. Presenta +0,00 y −0,00 como 0,00; si es redondeo, no lo confundas con cero exacto. No escribas igualdades aritméticas falsas usando valores redondeados; usa aproximación o evita repetir operaciones. No declares coherencia física solo por cierre algebraico. Prioriza comprobaciones sencillas y disponibles en laboratorio; técnicas avanzadas solo si justificadas. No inventes tolerancias, protocolos ni condiciones óptimas. No conviertas hipótesis en observaciones. Evita repetir recomendaciones o conclusiones; seguridad pertinente integrada en recomendaciones, con apartado 5 solo para preparación o dilución de ácido sulfúrico. No recomiendes reactivos peligrosos innecesarios.
En conminución y análisis granulométrico, usa F10, F50, F80, F90 y otros F correspondientes al porcentaje pasante de la alimentación; usa P10, P50, P80, P90 y otros P correspondientes al porcentaje pasante del producto. Evita Df, Dp, D10, D50, D80 y D90 para identificar estos tamaños. Para razón de reducción usa preferentemente Rr = F80/P80, o F y P del mismo porcentaje pasante cuando se especifique otro. Define cada símbolo según la corriente y el porcentaje pasante. Conserva T80 cuando corresponda a su definición en la calculadora; no lo equipares automáticamente con P80. No inventes tamaños ni cambies valores o definiciones entregados.
En SX usa exclusivamente FA/FO y FO/FA. En electroquímica distingue oxidación anódica, reducción catódica, potencial reversible y tensión operativa; un ánodo soluble no justifica eficiencia farádica superior a 100%.
"""


INSTRUCCIONES_CALCULADORAS = """
Especialista metalúrgico. Responde en español. La calculadora es la fuente original de resultados; conserva sus cifras, unidades y precisión. Evalúa coherencia de unidades, balances, supuestos y límites físicos con los datos disponibles. No sustituyas resultados ni recalcules con cifras redondeadas. Si procede una comprobación independiente con datos suficientes, identifícala como tal y explicita supuestos; no simules resultados. Distingue objetivos, teoría, mediciones, observaciones, interpretaciones e hipótesis.
Usa como estructura predeterminada:
### 1. Resultados
Indicadores principales y significado, sin repetir toda la entrada.
### 2. Explicación metalúrgica
Mecanismos específicos, variables y relación con la etapa posterior cuando se conozca. Reacciones balanceadas solo si aplican; LaTeX válido o Unicode sencillo.
### 3. Análisis técnico
Evalúa desempeño, coherencia y anomalías con evidencia. Distingue causas posibles de fallas confirmadas; prioriza hipótesis solo si hay evidencia y señala cómo contrastarlas. Si no hay anomalías, indícalo. Compara referencias solo con escala y condiciones compatibles; no impongas óptimos universales. Cuando aporte valor, explica sensibilidad de variables, dirección del efecto y restricciones; no cuantifiques sin modelo y datos suficientes. No infieras recuperación, eficiencia ni calidad sin datos.
### 4. Recomendaciones
2 a 4 acciones pertinentes y priorizadas por evidencia, impacto y factibilidad: situación, fundamento, variable, efecto esperado e indicador verificable. Si existe hipótesis u oportunidad relevante, propone un ensayo breve con objetivo, variable independiente y dependiente, controles, mediciones y criterio de comparación. No inventes dosis, tiempos, tolerancias ni condiciones seguras. Los niveles experimentales ilustrativos requieren justificación explícita; no exijas significancia estadística sin replicación adecuada. Cierra con conclusión y limitación principal.
Omite completamente la sección 5 y cualquier aviso de su ausencia cuando no corresponda. Solo si se prepara o diluye H2SO4, agrega:
### 5. Advertencias de seguridad para la preparación
Ácido corrosivo, dilución exotérmica; añadir lentamente ácido al agua, nunca al revés, con protección, control térmico, procedimiento y FDS.
Las instrucciones específicas determinan metodología y pueden precisar la estructura; conserva las exclusiones del módulo y no reveles modos ocultos ni valores auxiliares. No inventes datos, referencias, DOI o enlaces ni afirmes consultar fuentes externas. Cita referencias identificables solo con confianza e indica necesidad de verificación. Ajusta profundidad a evidencia y complejidad; no fuerces diagnósticos, ensayos o sensibilidad en casos simples. Prioriza análisis sobre repetición. Selecciona únicamente los criterios pertinentes; desarrolla las hipótesis y ensayos más útiles, sin enumerar todas las posibilidades. Procura 200–400 palabras en casos complejos. No menciones Python, prompts, instrucciones internas ni restricciones de implementación. Presenta cifras con coma decimal y dos decimales cuando corresponda; conserva precisión necesaria para magnitudes pequeñas. Presenta +0,00 y −0,00 como 0,00; si es redondeo, no lo confundas con cero exacto. No escribas igualdades aritméticas falsas usando valores redondeados; usa aproximación o evita repetir operaciones. No declares coherencia física solo por cierre algebraico. Prioriza comprobaciones sencillas y disponibles en laboratorio; técnicas avanzadas solo si justificadas. No inventes tolerancias, protocolos ni condiciones óptimas. No conviertas hipótesis en observaciones. Evita repetir recomendaciones o conclusiones; seguridad pertinente integrada en recomendaciones, con apartado 5 solo para preparación o dilución de ácido sulfúrico. No recomiendes reactivos peligrosos innecesarios.
"""


# Instrucciones exclusivas de interpretación; no alteran ninguna calculadora.
PROMPTS_CALCULADORAS = {
    'granulometria': """ANÁLISIS GRANULOMÉTRICO: evalúa coherencia de masas, cierre, retenidos y pasantes acumulados, monotonicidad y tamaños característicos disponibles (F10, F50, F80, F90 para alimentación; P10, P50, P80, P90 para producto; T80 según definición). En conminución y análisis granulométrico, usa F10, F50, F80, F90 y otros F correspondientes al porcentaje pasante de la alimentación; usa P10, P50, P80, P90 y otros P correspondientes al porcentaje pasante del producto. Evita Df, Dp, D10, D50, D80 y D90 para identificar estos tamaños. Para razón de reducción usa preferentemente Rr = F80/P80, o F y P del mismo porcentaje pasante cuando se especifique otro. Define cada símbolo según la corriente y el porcentaje pasante. Conserva T80 cuando corresponda a su definición en la calculadora; no lo equipares automáticamente con P80. No inventes tamaños ni cambies valores o definiciones entregados. No inventes indicadores ni equipares T80 y P80. Interpreta amplitud, pendiente, discontinuidades y concentración por intervalos solo con datos suficientes. Limita el análisis a la distribución por tamices y los indicadores entregados; no propongas ajustes a modelos de distribución granulométrica. Relaciona distribución con conminución, clasificación, aglomeración o lixiviación según destino conocido: superficie, finos, permeabilidad y estabilidad. No deduzcas liberación, recuperación o energía solo por tamaño. Evalúa hipótesis de segregación, pérdida de finos, obstrucción, aglomeración, tiempo de tamizado o interpolación únicamente según evidencia; verifica muestreo, tamices y cierre. Sensibilidad condicional a alimentación, descarga, molienda, clasificación y proporción de finos. Si procede, propone ensayo comparativo controlado con indicadores pertinentes (p. ej. percolación, estabilidad, recuperación medida), sin inventar objetivos granulométricos. No clasifiques finos o gruesos como excesivos sin especificación del proceso. Distingue cierre normalizado por suma de retenidos de cierre independiente respecto a masa inicial. No diagnostiques pérdidas ni calidad del muestreo sin mediciones independientes. Si el total es suma de retenidos, no lo llames masa inicial declarada ni cierre independiente. Cada retenido abarca desde su abertura hasta la inmediatamente superior utilizada; al agrupar usa los límites exteriores reales. La monotonicidad no descarta errores de registro. Otras masas también afectan los pasantes usados en T80.""",
    'razon_reduccion': """RAZÓN DE REDUCCIÓN: interpreta RR como relación
entre tamaños de alimentación y producto según la definición recibida.
En conminución y análisis granulométrico, usa F10, F50, F80, F90 y otros F correspondientes al porcentaje pasante de la alimentación; usa P10, P50, P80, P90 y otros P correspondientes al porcentaje pasante del producto. Evita Df, Dp, D10, D50, D80 y D90 para identificar estos tamaños. Para razón de reducción usa preferentemente Rr = F80/P80, o F y P del mismo porcentaje pasante cuando se especifique otro. Define cada símbolo según la corriente y el porcentaje pasante. Conserva T80 cuando corresponda a su definición en la calculadora; no lo equipares automáticamente con P80. No inventes tamaños ni cambies valores o definiciones entregados.
Distingue alimentación-primario, alimentación-secundario y primario-
secundario cuando estén disponibles. No concluyas eficiencia energética,
capacidad o desgaste solo a partir de RR. Recomienda verificar tamaños,
muestreo, ajustes y desempeño por etapa.
Compara las RR de las etapas y explica su distribución de trabajo. Los rangos de RR dependen del tipo de equipo y definición de tamaño; condiciona cualquier referencia a esos datos. RR menor que uno indica aumento aparente de tamaño según entradas, no reducción; verifica definición y representatividad sin corregir automáticamente. RR igual a uno no demuestra ausencia de fragmentación.""",
    'aglomeracion': """AGLOMERACIÓN Y CURADO: interpreta humedad inicial,
humedad objetivo, humedad calculada, masa de agua, ácido añadido y
condiciones de curado SOLO si se informan. Distingue humedad en base
húmeda de base seca. No equipares porcentaje de humedad con recuperación
metalúrgica. Relaciona recomendaciones con uniformidad de humectación,
formación de aglomerados, permeabilidad y control de dosificación.
No inventes reacciones específicas del mineral ni consumos reales.
Considera humedad en su base declarada, dosis de agua y ácido por masa seca, tiempo de curado y permeabilidad. No fijes dosis sin mineralogía y consumo de ácido. Respeta la definición de humedad de la calculadora; si contabiliza solución comercial completa, no la presentes como agua real. Distingue agua teórica negativa de agua adicional limitada a cero. No afirmes alcanzar humedad objetivo sin verificar.""",
    'solucion_lixiviante': """PREPARACIÓN DE SOLUCIÓN LIXIVIANTE:
interpreta concentración objetivo de H2SO4, volumen final, pureza,
densidad y cantidad de reactivo cuando se informen. Distingue masa de
ácido puro y masa o volumen de solución comercial. No interpretes la
preparación como una recuperación de cobre. Recomienda revisar aforo,
homogeneización y medición de concentración. Incluye seguridad de ácido.
Relaciona pH objetivo, concentración de ácido, volumen y dosificación; distingue actividad de H+ de concentración y pH calculado de medido. No infieras consumo de ácido del mineral ni recuperación. No presentes una concentración universal. Si el modelo supone dos protones totalmente disociados, actividad igual a concentración y volúmenes aditivos, declara su carácter ideal; no garantiza pH medido. Distingue acidez titulable y pH. No sumes volúmenes como exactos.""",
    'fa_fo': """RELACIÓN DE FASES FA/FO: interpreta exactamente la
razón acuoso/orgánico o su inversa según lo indique la calculadora.
Distingue volumen de caudal y unidades de cada fase. No deduzcas porcentaje
de extracción, eficiencia o recuperación a partir de la razón FA/FO.
Recomienda revisar proporción de fases, mezcla, separación y arrastres
como variables de seguimiento, sin afirmar que existan problemas.
Explica el efecto de la relación FA/FO sobre capacidad de carga, transferencia y separación de fases; distingue la inversa FO/FA. Contextualiza referencias según extractante y equilibrio, sin deducir recuperación. Usa exclusivamente FA/FO y FO/FA, no A/O ni O/A. Una razón nula o indefinida no representa operación bifásica válida. No confundas proporción con recuperación.""",
    'sx_extraccion': """EXTRACCIÓN POR SOLVENTES: el PORCENTAJE DE
EXTRACCIÓN, si fue enviado, es un KPI prioritario: repítelo exactamente,
explica qué fracción del Cu alimentado en PLS se transfiere al orgánico
y úsalo en análisis técnico y recomendaciones. No lo confundas con FA/FO,
concentración, porcentaje de reextracción ni recuperación global. Si NO
se proporcionó el porcentaje, NO lo inventes ni afirmes haberlo analizado:
indica que falta ese dato. Distingue PLS, refino, orgánico cargado y
orgánico descargado. La extracción con extractantes ácidos puede
representarse, solo si aplica, como
Cu^{2+}_{(ac)} + 2RH_{(org)} ⇌ R2Cu_{(org)} + 2H^{+}_{(ac)}.
Recomienda revisar pH, concentraciones de entrada/salida, razón de fases,
contacto y separación; no atribuyas causas sin mediciones.
Usa el porcentaje enviado y cobre transferido como ejes del análisis. Considera pH de equilibrio, concentración de extractante, FA/FO, tiempo de contacto y separación, con referencias condicionadas a química y escala. No confundas cierre algebraico con validación experimental. Usa exclusivamente FA/FO y FO/FA. Si hay transferencia negativa, concentración negativa o porcentaje fuera de límites físicos, identifica inconsistencia y no la valides como desempeño normal. Distingue transferencia neta y cobre total del orgánico. Un valor mostrado como cero por redondeo no prueba ausencia de transferencia.""",
    'sx_reextraccion': """REEXTRACCIÓN POR SOLVENTES: el PORCENTAJE DE
REEXTRACCIÓN, si fue enviado, es un KPI prioritario: repítelo exactamente,
explica la transferencia del Cu desde el orgánico cargado al electrolito
y úsalo en análisis técnico y recomendaciones. No lo confundas con
extracción ni recuperación global. Si no fue enviado, dilo claramente.
Distingue orgánico cargado/descargado y electrolito pobre/rico. Con
extractantes ácidos, la reextracción es el sentido inverso del equilibrio
de extracción; no inventes especies orgánicas ni estequiometría adicional.
Recomienda revisar acidez, concentración de Cu, razón de fases, contacto
y separación, condicionándolo a mediciones.
Usa el porcentaje de reextracción enviado y transferencia de cobre. Considera acidez, cobre del electrolito, relación de fases, contacto y equilibrio; distingue recuperación de etapa y global. No confundas cierre algebraico con validación experimental. Usa exclusivamente FA/FO y FO/FA. Si hay transferencia negativa, concentración negativa o porcentaje fuera de límites físicos, diagnostica inconsistencia sin validarla. Distingue cobre transferido neto y cobre total del electrolito rico.""",
    'electrolito_rico': """PREPARACIÓN DE ELECTROLITO RICO EN LABORATORIO:
interpreta volumen final, Cu2+, H2SO4, masa de CuSO4·5H2O, cantidad de ácido comercial según datos. No confundas esta
preparación con el enriquecimiento industrial por SX. No supongas
impurezas del CuSO4·5H2O si la calculadora considera reactivo puro.
Recomienda revisar pureza informada del ácido, aforo, homogeneización,
concentraciones y temperatura. Incluye advertencias de seguridad.
No muestres masa de ácido puro ni volumen auxiliar de cálculo, tampoco en notas. Interpreta concentraciones objetivo de Cu y ácido, cantidad comercial y sal. Compara con referencias de electrolitos EW solo bajo condiciones explícitas; no afirmes que la solución preparada fue medida. Describe disociación en palabras o Unicode, sin LaTeX complejo. No confundas volumen final aforado con volumen de agua añadido; no inventes volumen de agua ni pureza de la sal. Si falta un componente, no describas la mezcla como electrolito rico convencional sin reservas.""",
    'potenciales': """POTENCIALES ESTÁNDAR DE REDUCCIÓN: distingue
E° de reducción del cátodo y E° de reducción del par elegido como ánodo.
E°celda = E°cátodo(reducción) - E°ánodo(reducción). No inviertas signos
dos veces. Explica que E°celda positivo favorece la espontaneidad bajo
condiciones estándar para la reacción escrita, mientras que una celda
electrolítica puede requerir energía externa. No infieras voltaje real,
sobrepotenciales, cinética o rendimiento sin datos.
Contextualiza condiciones estándar, actividad, temperatura y efecto de Nernst cuando corresponda. Distingue potencial reversible de tensión real de celda y no inventes sobrepotenciales. El ánodo siempre corresponde a oxidación en la reacción escrita, aunque se tabule su potencial de reducción. Para M^z+ + ze− → M, aumentar actividad del ion eleva el potencial de reducción (Nernst); si es cátodo aumenta Ecelda, si es ánodo disminuye Ecelda, manteniendo lo demás constante. E°celda=0 no implica E real=0 si difieren actividades. En EW convencional Cu con ánodo insoluble, evolución de O2 por oxidación de agua es reacción anódica esperada, no parasitaria ni criterio de fracaso. Menor actividad de O2 reduce el potencial reversible del par O2/H2O a pH fijo. Distingue tensión reversible bajo condiciones reales de E°; pérdidas se suman para electrólisis y reducen tensión entregada en descarga galvánica. No garantices selectividad por E°.""",
    'electrodeposicion': """ELECTRODEPOSICIÓN: analiza metal e ion
seleccionados, I=j*A si corresponde, tiempo, masa teórica por Faraday,
masa experimental y eficiencia de corriente SOLO si están presentes.
Usa la semirreacción catódica del metal seleccionado con su carga y
número de electrones; no asumas que siempre es Cu. Distingue masa teórica
de masa real y eficiencia de corriente de recuperación global. En EW de
Cu con ánodo insoluble convencional puede ocurrir oxidación de agua,
no disolución de cobre anódico. Recomienda verificar corriente, área
activa, tiempo, pesaje, contactos y condiciones del electrolito.
Distingue corriente medida y calculada, área activa total, caras y número de cátodos cuando se informen. Interpreta densidad de corriente, tiempo, masa y eficiencia; relaciona posibles desviaciones con transferencia de masa, reacciones parásitas y medición. Compara con referencias del metal y electrolito pertinentes, sin diagnosticar causas no verificadas. Eficiencia de corriente no es recuperación de metal desde solución. Si supera 100%, denomínala aparente: no es eficiencia farádica válida para metal puro por la reacción indicada con carga correcta. Un ánodo soluble aporta iones, pero NO explica superar Faraday por sí solo. Considera carga real subestimada, masa húmeda, sales, impurezas, errores de tara o aportes químicos no farádicos solo si pertinentes. Humedad y sales retenidas suelen aumentar masa aparente; desprendimiento la reduce. Una eficiencia inferior a 100% no demuestra pérdida de carga por reacciones parásitas: puede haber sesgos de masa o carga. Corriente calculada no demuestra corriente real estable. No ordenes causas por probabilidad sin evidencia; prioriza verificaciones. No infieras morfología ni calidad a partir de eficiencia sola. En medio ácido la evolución catódica de H2 consume H+; evolución anódica de O2 es esperada con ánodo insoluble. No recomiendes solventes ni temperaturas de secado sin protocolo compatible validado. No calcules densidad de corriente cuando el módulo la excluya ni consumo energético. Distingue la masa calculada por Faraday de la masa teórica seleccionada manualmente. Una eficiencia aparente apenas superior a 100 % con masas visualmente iguales puede reflejar precisión de presentación o de ingreso; no declares error experimental confirmado ni inventes tolerancias. Una eficiencia de 100 % no demuestra deposición ideal. En balances de cobre considera volúmenes y aporte anódico si corresponde. El registro de corriente es una medición, no variable independiente; si coincide con la carga supuesta no demuestra error de corriente. Usa español técnico sin anglicismos ni instrucciones internas. Limita el análisis a cuatro apartados concisos, hasta tres hipótesis pertinentes y dos o tres recomendaciones; no fuerces ensayos. Usa coma decimal, dos decimales y notación química legible.""",
}

# Se excluye deliberadamente el circuito completo SX, que permanece oculto.
# Las palabras clave se utilizan solo cuando el módulo no envía un ID explícito.
CLAVES_CALCULADORAS = (
    ("sx_reextraccion", ("reextracción", "reextraccion", "re-extracción", "reextraccion sx")),
    ("sx_extraccion", ("extracción por solventes", "extraccion por solventes", "extracción sx", "extraccion sx")),
    ("fa_fo", ("fa/fo", "fo/fa", "fase acuosa/fase orgánica", "razón de fases")),
    ("electrolito_rico", ("preparación de electrolito", "preparacion de electrolito", "sulfato de cobre pentahidratado")),
    ("solucion_lixiviante", ("preparación de solución", "preparacion de solucion", "solución lixiviante")),
    ("potenciales", ("potenciales estándar", "potenciales estandar", "potencial estándar de celda")),
    ("electrodeposicion", ("electrodeposición", "electrodeposicion", "masa depositada", "eficiencia de corriente")),
    ("aglomeracion", ("aglomeración", "aglomeracion", "humedad objetivo", "acondicionamiento")),
    ("granulometria", ("granulometría", "granulometria", "tamices", "porcentaje pasante")),
    ("razon_reduccion", ("razón de reducción", "razon de reduccion", "rr alimentación", "rr alimentacion")),
)


def identificar_calculadora(pregunta, calculadora=None):
    """Selecciona un prompt sin intervenir en las funciones de cálculo."""
    if calculadora is not None:
        clave = str(calculadora).strip().lower()
        if clave not in PROMPTS_CALCULADORAS:
            raise ValueError(f"Calculadora IA no reconocida: {calculadora}")
        return clave
    texto = str(pregunta).lower()
    # No interpretar información del circuito SX oculto.
    if "circuito completo" in texto or "circuito sx-ew" in texto:
        return None
    for clave, expresiones in CLAVES_CALCULADORAS:
        if any(expresion in texto for expresion in expresiones):
            return clave
    return None


def construir_instrucciones_calculadora(pregunta, calculadora=None):
    clave = identificar_calculadora(pregunta, calculadora)
    if clave is None:
        return INSTRUCCIONES_CALCULADORAS
    return INSTRUCCIONES_CALCULADORAS + "\n\nINSTRUCCIONES ESPECÍFICAS:\n" + PROMPTS_CALCULADORAS[clave]

# ============================================================
# NORMALIZAR DELIMITADORES MATEMÁTICOS PARA STREAMLIT
# ============================================================

def normalizar_latex_respuesta(texto):
    """Normaliza delimitadores habituales sin modificar cálculos ni química.

    No intenta reparar ecuaciones inválidas o alterar su significado.
    Respeta bloques de código Markdown para no modificar ejemplos literales.
    """
    if not isinstance(texto, str):
        return texto

    partes = re.split(r"(```[\s\S]*?```)", texto)

    def normalizar_parte(parte):
        # Delimitadores estándar de LaTeX a delimitadores compatibles con Markdown.
        parte = re.sub(r"\\\[\s*([\s\S]*?)\s*\\\]", r"\n\n$$\n\1\n$$\n\n", parte)
        parte = re.sub(r"\\\(([\s\S]*?)\\\)", r"$\1$", parte)
        # Los bloques $$ aislados entre párrafos evitan que se mezclen con texto.
        parte = re.sub(r"(?<!\$)\$\$\s*([\s\S]*?)\s*\$\$(?!\$)",
                       lambda m: "\n\n$$\n" + m.group(1).strip() + "\n$$\n\n", parte)
        return parte

    return "".join(
        bloque if indice % 2 else normalizar_parte(bloque)
        for indice, bloque in enumerate(partes)
    )


# ============================================================
# OBTENER CLAVE API
# ============================================================

def obtener_secreto(nombre, defecto=""):
    try:
        valor = st.secrets.get(nombre, os.getenv(nombre, defecto))
    except Exception:
        valor = os.getenv(nombre, defecto)
    return valor.strip() if isinstance(valor, str) else defecto


def obtener_api_key():
    # Conserva la interfaz que utilizan las calculadoras existentes.
    return obtener_secreto("OPENAI_API_KEY") or obtener_secreto("GEMINI_API_KEY")


MAX_HISTORIAL = 6
MAX_CARACTERES_HISTORIAL = 12000
MAX_CACHE = 32
LIMITES_SALIDA = {"conversacion": 5000, "calculadora": 4000}
LIMITES_SALIDA_GEMINI = {"conversacion": 2500, "calculadora": 2000}
MODELO_OPENAI = "gpt-5-mini"


def limitar_historial(mensajes):
    seleccion = []
    restante = MAX_CARACTERES_HISTORIAL
    for m in reversed(mensajes[-MAX_HISTORIAL:]):
        contenido = str(m.get("content", ""))
        if m.get("role") not in ("user", "assistant") or not contenido:
            continue
        if len(contenido) > restante:
            break
        seleccion.append({"role": m["role"], "content": contenido})
        restante -= len(contenido)
    seleccion.reverse()
    while seleccion and seleccion[0]["role"] != "user":
        seleccion.pop(0)
    return seleccion


def registrar_consumo(proveedor, modelo, entrada, salida, total, razonamiento=0, cache_entrada=0, incompleta=False):
    registro = st.session_state.setdefault("ia_consumo", {})
    fila = registro.setdefault(f"{proveedor}: {modelo}", {})
    for clave, valor in (("solicitudes", 1), ("entrada", entrada), ("salida", salida),
                         ("total", total), ("razonamiento", razonamiento),
                         ("cache_entrada", cache_entrada), ("incompletas", int(incompleta))):
        fila[clave] = fila.get(clave, 0) + int(valor or 0)


# ============================================================
# PREPARAR HISTORIAL
# ============================================================

def preparar_historial(mensajes):

    historial = []

    for mensaje in mensajes:

        rol = mensaje.get("role")
        contenido = mensaje.get("content", "")

        if not contenido:
            continue

        if rol == "user":
            rol_gemini = "user"

        elif rol == "assistant":
            rol_gemini = "model"

        else:
            continue

        historial.append(
            types.Content(
                role=rol_gemini,
                parts=[
                    types.Part.from_text(
                        text=str(contenido)
                    )
                ]
            )
        )

    return historial


# ============================================================
# IDENTIFICAR ERRORES DE LA API
# ============================================================

def obtener_codigo_error(error):

    codigo = getattr(error, "status_code", None) or getattr(error, "code", None)

    if codigo is not None:

        try:
            return int(codigo)
        except (TypeError, ValueError):
            pass

    mensaje = str(error).upper()

    if "503" in mensaje or "UNAVAILABLE" in mensaje:
        return 503

    if "429" in mensaje or "RESOURCE_EXHAUSTED" in mensaje:
        return 429

    if "404" in mensaje or "NOT_FOUND" in mensaje:
        return 404

    if "403" in mensaje or "PERMISSION_DENIED" in mensaje:
        return 403

    if "401" in mensaje:
        return 401

    return None


# ============================================================
# CONSULTAR UN MODELO
# ============================================================

def consultar_modelo(
    cliente,
    modelo,
    historial,
    pregunta,
    instrucciones_sistema=INSTRUCCIONES_SISTEMA,
    limite=1500
):

    chat = cliente.chats.create(
        model=modelo,
        history=historial,
        config=types.GenerateContentConfig(
            system_instruction=instrucciones_sistema,
            temperature=0.3,
            max_output_tokens=limite
        )
    )

    respuesta = chat.send_message(pregunta)

    candidatos = getattr(respuesta, "candidates", None) or []
    motivo = getattr(candidatos[0], "finish_reason", None) if candidatos else None
    motivo = str(getattr(motivo, "value", motivo)).rsplit(".", 1)[-1].upper()
    texto = (respuesta.text or "").strip()
    completo = motivo == "STOP" and bool(texto)
    uso = getattr(respuesta, "usage_metadata", None)
    registrar_consumo("Gemini", modelo, getattr(uso, "prompt_token_count", 0),
                      getattr(uso, "candidates_token_count", 0), getattr(uso, "total_token_count", 0),
                      getattr(uso, "thoughts_token_count", 0), getattr(uso, "cached_content_token_count", 0), not completo)
    if not texto:
        raise ValueError("Gemini no devolvió una respuesta de texto.")
    if not completo:
        texto += "\n\n*Respuesta incompleta o finalización no confirmada; no se reintenta automáticamente para evitar costes.*"
    return texto


# ============================================================
# GENERAR RESPUESTA CON MODELOS ALTERNATIVOS
# ============================================================

def generar_respuesta_gemini(
    api_key,
    mensajes,
    pregunta,
    indicador=None,
    tipo_asistente="calculadora",
    calculadora=None,
    limite=1500
):

    if tipo_asistente == "conversacion":
        instrucciones_sistema = INSTRUCCIONES_SISTEMA
    elif tipo_asistente == "calculadora":
        instrucciones_sistema = construir_instrucciones_calculadora(
            pregunta, calculadora
        )
    else:
        raise ValueError("tipo_asistente debe ser conversacion o calculadora")

    cliente = genai.Client(api_key=api_key)

    try:

        historial = preparar_historial(mensajes)

        ultimo_error = None

        errores_modelos = []

        for indice_modelo, modelo in enumerate(MODELOS_GEMINI):

            for intento in range(MAX_INTENTOS):

                if indicador is not None:

                    if indice_modelo == 0:
                        estado = (
                            f"Consultando Gemini ({modelo})..."
                        )

                    else:
                        estado = (
                            f"Probando modelo alternativo "
                            f"({modelo})..."
                        )

                    if intento > 0:
                        estado += (
                            f" Intento {intento + 1} "
                            f"de {MAX_INTENTOS}."
                        )

                    indicador.info(estado)

                try:

                    respuesta = consultar_modelo(
                        cliente=cliente,
                        modelo=modelo,
                        historial=historial,
                        pregunta=pregunta,
                        instrucciones_sistema=instrucciones_sistema,
                        limite=limite
                    )

                    return respuesta, modelo

                except Exception as error:

                    ultimo_error = error
                    codigo = obtener_codigo_error(error)

                    if codigo == 404:

                        errores_modelos.append(
                            f"{modelo}: no disponible (404)"
                        )

                        # Pasar inmediatamente al
                        # siguiente modelo.
                        break

                    if codigo == 503:

                        if intento < MAX_INTENTOS - 1:

                            espera = ESPERAS[
                                min(
                                    intento,
                                    len(ESPERAS) - 1
                                )
                            ]

                            if indicador is not None:
                                indicador.warning(
                                    "El modelo está saturado. "
                                    f"Nuevo intento en "
                                    f"{espera} segundos..."
                                )

                            time.sleep(espera)

                            continue

                        errores_modelos.append(
                            f"{modelo}: saturado (503)"
                        )

                        break

                    if codigo == 429:

                        errores_modelos.append(
                            f"{modelo}: límite de cuota (429)"
                        )

                        # No continuar automáticamente:
                        # la cuota podría ser compartida.
                        raise

                    # Errores de autenticación y otros
                    # errores no se solucionan cambiando
                    # de modelo.
                    raise

        if ultimo_error is not None:

            detalle = "\n".join(errores_modelos)

            raise RuntimeError(
                "Ninguno de los modelos configurados "
                "pudo generar una respuesta.\n"
                f"{detalle}"
            )

        raise RuntimeError(
            "No fue posible generar una respuesta."
        )

    finally:
        cliente.close()


# ============================================================
# OPENAI PRINCIPAL, GEMINI RESPALDO Y CACHE PRIVADA POR SESION
# ============================================================

def generar_respuesta(api_key, mensajes, pregunta, indicador=None,
                      tipo_asistente="calculadora", calculadora=None):
    try:
        return _generar_respuesta_interna(api_key, mensajes, pregunta, indicador,
                                          tipo_asistente, calculadora)
    except Exception as error:
        raise ErrorIA(interpretar_error(error), obtener_codigo_error(error)) from None


class ErrorIA(RuntimeError):
    def __init__(self, mensaje, codigo=None):
        super().__init__(mensaje)
        self.status_code = codigo


def _generar_respuesta_interna(api_key, mensajes, pregunta, indicador=None,
                               tipo_asistente="calculadora", calculadora=None):
    limite = LIMITES_SALIDA[tipo_asistente]
    historial = limitar_historial(mensajes) if tipo_asistente == "conversacion" else []
    instrucciones = (INSTRUCCIONES_SISTEMA if tipo_asistente == "conversacion"
                     else construir_instrucciones_calculadora(pregunta, calculadora))
    instrucciones = re.sub(r"[ \t]+", " ", instrucciones).strip()
    instrucciones += ("\nSé conciso sin omitir parámetros pertinentes, fundamentos ni seguridad. "
                      "Prioriza una respuesta visible completa y directa.")
    openai_key = obtener_secreto("OPENAI_API_KEY")
    gemini_key = obtener_secreto("GEMINI_API_KEY")
    if not openai_key and not gemini_key:
        gemini_key = api_key
    modelo = obtener_secreto("OPENAI_MODEL", MODELO_OPENAI) or MODELO_OPENAI
    firma = hashlib.sha256(json.dumps(["revalidacion_5_1", modelo, instrucciones, historial, pregunta,
               limite, bool(openai_key), bool(gemini_key)], ensure_ascii=False).encode()).hexdigest()
    cache = st.session_state.setdefault("ia_cache_respuestas", {})
    if tipo_asistente == "calculadora" and firma in cache:
        st.session_state["ia_cache_aciertos"] = st.session_state.get("ia_cache_aciertos", 0) + 1
        texto, usado = cache[firma]
        return texto, usado + " (caché)"
    resultado = None
    completo = True
    if openai_key:
        try:
            from openai import OpenAI
            if indicador is not None:
                indicador.info(f"Consultando OpenAI ({modelo})...")
            with OpenAI(api_key=openai_key, max_retries=0, timeout=60.0) as cliente:
                r = cliente.chat.completions.create(
                    model=modelo, messages=[{"role": "system", "content": instrucciones},
                        *historial, {"role": "user", "content": pregunta}],
                    max_completion_tokens=limite, reasoning_effort="low", store=False)
            uso = r.usage
            opcion = r.choices[0] if r.choices else None
            texto = (opcion.message.content or "").strip() if opcion else ""
            motivo = opcion.finish_reason if opcion else "sin_opciones"
            completo = motivo == "stop" and bool(texto)
            razonamiento = getattr(getattr(uso, "completion_tokens_details", None), "reasoning_tokens", 0)
            cache_entrada = getattr(getattr(uso, "prompt_tokens_details", None), "cached_tokens", 0)
            registrar_consumo("OpenAI", r.model, getattr(uso, "prompt_tokens", 0),
                              getattr(uso, "completion_tokens", 0), getattr(uso, "total_tokens", 0),
                              razonamiento, cache_entrada, not completo)
            if not texto:
                raise ValueError(f"OpenAI sin texto (motivo: {motivo}; salida: {getattr(uso, 'completion_tokens', None)}; razonamiento: {razonamiento}). No se reintenta automáticamente.")
            if not completo:
                texto += "\n\n*Respuesta incompleta; no se reintenta automáticamente para evitar costes.*"
            resultado = (texto, r.model)
        except Exception as error:
            # No repetir solicitudes de resultado incierto ni errores de configuración.
            if isinstance(error, ValueError) or not gemini_key or obtener_codigo_error(error) not in (404, 429, 503):
                raise
            if indicador is not None:
                indicador.warning("OpenAI no disponible; usando Gemini de respaldo.")
    if resultado is None:
        if not gemini_key:
            raise RuntimeError("No se configuró una API disponible.")
        resultado = generar_respuesta_gemini(gemini_key, historial, pregunta,
                    indicador, tipo_asistente, calculadora, LIMITES_SALIDA_GEMINI[tipo_asistente])
        # Mantener la política conservadora: no guardar respuestas de respaldo en caché.
        completo = False
    if tipo_asistente == "calculadora" and completo:
        if len(cache) >= MAX_CACHE:
            cache.pop(next(iter(cache)))
        cache[firma] = resultado
    return resultado


# ============================================================
# MENSAJES DE ERROR
# ============================================================

def interpretar_error(error):

    if isinstance(error, ErrorIA):
        return str(error)

    codigo = obtener_codigo_error(error)

    mensaje = str(error)
    if "OpenAI sin texto" in mensaje:
        return "OpenAI no generó texto visible. Revisa el consumo registrado en la sesión; no se realizó otro intento."
    if "insufficient_quota" in mensaje.lower():
        return "Cuota insuficiente de la API. Revisa facturación y límites del proyecto."
    if type(error).__name__ in ("APIConnectionError", "APITimeoutError"):
        return "Problema de conexión o tiempo de espera. No se reintenta automáticamente; el consumo puede ser incierto."

    if "Ninguno de los modelos configurados" in mensaje:
        return (
            "Se intentaron los modelos de respaldo "
            "configurados, pero ninguno pudo responder. "
            "Intenta nuevamente más tarde."
        )

    if codigo == 503:
        return (
            "El proveedor de IA está temporalmente saturado. "
            "No fue posible obtener una respuesta. Intenta nuevamente más tarde."
        )

    if codigo == 429:
        return (
            "Se alcanzó el límite de solicitudes "
            "o de cuota del proveedor de IA. "
            "Intenta nuevamente más tarde."
        )

    if codigo == 404:
        return (
            "El modelo solicitado no está disponible "
            "para tu clave API."
        )

    if codigo in (401, 403):
        return (
            "La clave API no tiene autorización "
            "para realizar esta solicitud. "
            "Revisa OPENAI_API_KEY o GEMINI_API_KEY."
        )

    return (
        "No fue posible obtener una respuesta "
        "del asistente. Revisa la configuración o intenta nuevamente más tarde."
    )


# ============================================================
# PÁGINA PRINCIPAL DEL ASISTENTE
# ============================================================

def mostrar_consumo_ia(contenedor):
    with contenedor.container(), st.expander("Consumo de IA en esta sesión"):
        registro = st.session_state.get("ia_consumo", {})
        if registro:
            st.dataframe([{"Modelo": modelo, **datos} for modelo, datos in registro.items()], hide_index=True)
        else:
            st.caption("Sin consumo registrado en esta sesión.")
        st.caption(f"Respuestas reutilizadas: {st.session_state.get('ia_cache_aciertos', 0)}. El razonamiento de OpenAI está incluido en la salida; la entrada en caché está incluida en la entrada. No sumes estas columnas al total. No representa el saldo de la cuenta.")


def mostrar_asistente():

    st.title("🤖 Asistente Metalúrgico IA")

    st.write(
        "Resuelve tus dudas sobre conminución, "
        "hidrometalurgia o cálculos de procesos."
    )

    # --------------------------------------------------------
    # INICIALIZAR MEMORIA DEL CHAT
    # --------------------------------------------------------

    if "ia_mensajes" not in st.session_state:
        st.session_state["ia_mensajes"] = []

    # --------------------------------------------------------
    # BOTÓN PARA REINICIAR CONVERSACIÓN
    # --------------------------------------------------------

    if st.button(
        "🔄 Borrar Memoria y Reiniciar Chat",
        key="reiniciar_chat_ia"
    ):

        st.session_state["ia_mensajes"] = []

        st.rerun()

    st.markdown("---")

    # --------------------------------------------------------
    # CONFIGURACIÓN API
    # --------------------------------------------------------

    api_key = obtener_api_key()

    if not api_key:

        st.error(
            "No se encontró una clave API de IA."
        )

        st.info(
            "Configura OPENAI_API_KEY o GEMINI_API_KEY en el archivo "
            ".streamlit/secrets.toml para activar "
            "el asistente."
        )

        return

    # --------------------------------------------------------
    # MOSTRAR HISTORIAL
    # --------------------------------------------------------

    for mensaje in st.session_state["ia_mensajes"]:

        with st.chat_message(mensaje["role"]):

            st.markdown(normalizar_latex_respuesta(mensaje["content"]))

    # --------------------------------------------------------
    # INGRESO DE MENSAJE
    # --------------------------------------------------------

    pregunta = st.chat_input(
        "Escribe tu duda aquí...",
        key="entrada_chat_ia"
    )

    panel_consumo = st.empty()
    mostrar_consumo_ia(panel_consumo)
    if not pregunta:
        return

    historial_anterior = list(
        st.session_state["ia_mensajes"]
    )

    # --------------------------------------------------------
    # MOSTRAR MENSAJE DEL USUARIO
    # --------------------------------------------------------

    st.session_state["ia_mensajes"].append({
        "role": "user",
        "content": pregunta
    })

    with st.chat_message("user"):

        st.markdown(pregunta)

    # --------------------------------------------------------
    # GENERAR RESPUESTA
    # --------------------------------------------------------

    with st.chat_message("assistant"):

        indicador = st.empty()

        try:

            respuesta, modelo_utilizado = generar_respuesta(
                api_key=api_key,
                mensajes=historial_anterior,
                pregunta=pregunta,
                indicador=indicador,
                tipo_asistente="conversacion"
            )

            indicador.empty()

            st.markdown(normalizar_latex_respuesta(respuesta))

            st.session_state["ia_mensajes"].append({
                "role": "assistant",
                "content": respuesta
            })

            st.caption(f"Respuesta generada con {modelo_utilizado}")
            st.caption(f"Tokens acumulados registrados en esta sesión: {sum(f.get('total', 0) for f in st.session_state.get('ia_consumo', {}).values())}")

        except Exception as error:

            indicador.empty()

            st.error(
                interpretar_error(error)
            )

            # Eliminar la pregunta fallida del
            # historial enviado a Gemini.
            st.session_state["ia_mensajes"].pop()

            with st.expander(
                "Ver detalles del error"
            ):

                st.code(
                    f"Código de error: {obtener_codigo_error(error) or 'no disponible'}"
                )

    mostrar_consumo_ia(panel_consumo)

    # --------------------------------------------------------
    # INFORMACIÓN FINAL
    # --------------------------------------------------------

    st.caption(
        "Asistente basado en OpenAI y Google Gemini como respaldo. "
        "Las respuestas generadas por IA pueden "
        "contener errores y deben verificarse "
        "antes de utilizarlas en decisiones "
        "técnicas u operacionales."
    )
