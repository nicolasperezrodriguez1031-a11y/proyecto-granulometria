import streamlit as st
import pandas as pd
from html import escape


def _excel_desde_tabla(tabla, nombre_hoja):
    """Genera el Excel en memoria para descargar desde Streamlit."""
    from io import BytesIO

    salida = BytesIO()

    with pd.ExcelWriter(salida, engine="openpyxl") as escritor:

        tabla.to_excel(
            escritor,
            sheet_name=nombre_hoja,
            index=False
        )

        hoja = escritor.sheets[nombre_hoja]

        from openpyxl.styles import Font, PatternFill, Alignment

        for celda in hoja[1]:

            celda.font = Font(
                bold=True,
                color="FFFFFF"
            )

            celda.fill = PatternFill(
                "solid",
                fgColor="17365D"
            )

            celda.alignment = Alignment(
                wrap_text=True
            )

        for columna in hoja.columns:

            letra = columna[0].column_letter

            largo = max(
                len(str(c.value or ""))
                for c in columna
            )

            hoja.column_dimensions[letra].width = min(
                max(largo + 3, 14),
                65
            )

        hoja.freeze_panes = "A2"

    return salida.getvalue()


# ============================================================
# CONSTANTES QUÍMICAS
# ============================================================

MASA_MOLAR_CU = 63.55
MASA_MOLAR_CUSO4_5H2O = 249.68
MASA_MOLAR_H2SO4 = 98.079


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def formatear_numero(valor, decimales=2):
    """
    Formatea números utilizando coma decimal
    y punto como separador de miles.
    """

    numero = f"{valor:,.{decimales}f}"

    if numero.startswith("-") and float(
        numero.replace(",", "")
    ) == 0:

        numero = numero[1:]

    return (
        numero.replace(",", "TEMP")
        .replace(".", ",")
        .replace("TEMP", ".")
    )


def tarjeta_resultado(
    titulo,
    valor,
    unidad,
    color,
    descripcion=""
):
    """
    Genera una tarjeta de resultados mediante HTML.

    El HTML se construye sin indentación inicial
    para evitar que Streamlit lo interprete
    como un bloque de código.
    """

    titulo = escape(str(titulo))
    valor = escape(str(valor))
    unidad = escape(str(unidad))
    descripcion = escape(str(descripcion))

    return (
        f'<div style="'
        f'background:#1e2430;'
        f'border:1px solid #374151;'
        f'border-top:4px solid {color};'
        f'border-radius:14px;'
        f'padding:24px 14px;'
        f'text-align:center;'
        f'min-height:185px;'
        f'box-sizing:border-box;'
        f'">'
        f'<div style="'
        f'font-size:15px;'
        f'font-weight:600;'
        f'color:#cbd5e1;'
        f'margin-bottom:15px;'
        f'">{titulo}</div>'
        f'<div style="'
        f'font-size:clamp(25px,3vw,39px);'
        f'font-weight:800;'
        f'color:{color};'
        f'line-height:1.2;'
        f'overflow-wrap:anywhere;'
        f'">{valor}</div>'
        f'<div style="'
        f'font-size:16px;'
        f'font-weight:600;'
        f'color:#ffffff;'
        f'margin-top:8px;'
        f'">{unidad}</div>'
        f'<div style="'
        f'font-size:12px;'
        f'color:#94a3b8;'
        f'margin-top:12px;'
        f'">{descripcion}</div>'
        f'</div>'
    )


# ============================================================
# FORMATO DE LA RESPUESTA DE IA
# ============================================================

def formatear_respuesta_ia_electrolito(respuesta):
    """
    Normaliza la representación de las fórmulas químicas
    en la respuesta de IA.

    No modifica los resultados numéricos de la calculadora.
    """

    import re

    texto = str(respuesta)

    reemplazos = [
        ("CuSO4·5H2O", "CuSO₄·5H₂O"),
        ("CuSO4.5H2O", "CuSO₄·5H₂O"),
        ("CuSO4*5H2O", "CuSO₄·5H₂O"),
        ("CuSO4", "CuSO₄"),
        ("H2SO4", "H₂SO₄"),
        ("HSO4^-", "HSO₄⁻"),
        ("HSO4−", "HSO₄⁻"),
        ("HSO4-", "HSO₄⁻"),
        ("SO4^2−", "SO₄²⁻"),
        ("SO4^2-", "SO₄²⁻"),
        ("SO4^2+", "SO₄²⁺"),
        ("SO4^{2-}", "SO₄²⁻"),
        ("SO42−", "SO₄²⁻"),
        ("SO42-", "SO₄²⁻"),
        ("Cu^{2+}", "Cu²⁺"),
        ("Cu^2+", "Cu²⁺"),
        ("Cu2+", "Cu²⁺"),
        ("H^{+}", "H⁺"),
        ("H^+", "H⁺"),
        ("H+", "H⁺"),
        ("e^-", "e⁻"),
        ("e−", "e⁻"),
        ("H2O", "H₂O"),
        ("H3O+", "H₃O⁺"),
    ]

    # Conserva los bloques matemáticos correctamente delimitados.
    # Solo normaliza las fórmulas escritas en texto convencional.

    partes = re.split(
        r"(\$\$[\s\S]*?\$\$|\$[^\n$]+?\$)",
        texto
    )

    for indice in range(0, len(partes), 2):

        for original, corregido in reemplazos:

            partes[indice] = partes[indice].replace(
                original,
                corregido
            )

    return "".join(partes)


# ============================================================
# FUNCIONES DE CÁLCULO
# ============================================================

def calcular_preparacion_electrolito(
    volumen_l,
    concentracion_cobre,
    concentracion_acido,
    pureza_acido,
    densidad_acido
):
    """
    Calcula los reactivos necesarios para preparar
    una solución electrolítica de cobre y ácido sulfúrico.

    Parámetros:
    - volumen_l: volumen final en litros.
    - concentracion_cobre: Cu2+ en g/L.
    - concentracion_acido: H2SO4 en g/L.
    - pureza_acido: porcentaje de H2SO4 comercial.
    - densidad_acido: densidad en g/mL.

    Se considera CuSO4·5H2O puro.
    """

    # --------------------------------------------------------
    # MASA DE COBRE
    # --------------------------------------------------------

    masa_cobre_g = (
        concentracion_cobre * volumen_l
    )

    # --------------------------------------------------------
    # SULFATO DE COBRE PENTAHIDRATADO
    # --------------------------------------------------------

    masa_sulfato_g = (
        masa_cobre_g
        * MASA_MOLAR_CUSO4_5H2O
        / MASA_MOLAR_CU
    )

    # --------------------------------------------------------
    # MASA DE ÁCIDO SULFÚRICO PURO
    # --------------------------------------------------------

    masa_acido_puro_g = (
        concentracion_acido * volumen_l
    )

    # --------------------------------------------------------
    # MASA DE SOLUCIÓN COMERCIAL
    # --------------------------------------------------------

    # Evita división por cero cuando la pureza
    # todavía no ha sido ingresada.

    if pureza_acido > 0:

        masa_solucion_acido_g = (
            masa_acido_puro_g
            / (pureza_acido / 100.0)
        )

    else:

        masa_solucion_acido_g = 0.0

    # --------------------------------------------------------
    # VOLUMEN DE ÁCIDO COMERCIAL
    # --------------------------------------------------------

    # Evita división por cero cuando la densidad
    # todavía no ha sido ingresada.

    if densidad_acido > 0:

        volumen_acido_ml = (
            masa_solucion_acido_g
            / densidad_acido
        )

    else:

        volumen_acido_ml = 0.0

    return {
        "masa_cobre_g": masa_cobre_g,
        "masa_sulfato_g": masa_sulfato_g,
        "masa_acido_puro_g": masa_acido_puro_g,
        "masa_solucion_acido_g": masa_solucion_acido_g,
        "volumen_acido_ml": volumen_acido_ml
    }


# ============================================================
# PÁGINA DE PREPARACIÓN DE ELECTROLITO RICO
# ============================================================

def mostrar_preparacion_electrolito():

    st.title("🧪 Preparación de Electrolito Rico")

    st.write(
        "Esta calculadora permite determinar las cantidades "
        "de sulfato de cobre pentahidratado (CuSO₄·5H₂O) "
        "y ácido sulfúrico (H₂SO₄) necesarias para preparar "
        "un volumen definido de solución electrolítica."
    )

    st.info(
        "El cálculo considera la preparación de una solución "
        "a partir de reactivos químicos. No representa "
        "directamente el enriquecimiento industrial del "
        "electrolito mediante reextracción SX."
    )

    st.markdown("---")

    # ========================================================
    # 1. PARÁMETROS DE PREPARACIÓN
    # ========================================================

    st.header("1. Parámetros de Preparación")

    # --------------------------------------------------------
    # PRIMERA FILA: UNIDAD Y VOLUMEN
    # --------------------------------------------------------

    columna1, columna2 = st.columns(2)

    with columna1:

        unidad_volumen = st.selectbox(
            "Unidad de medida del volumen",
            options=["L", "mL"],
            index=0,
            key="prep_ew_unidad_volumen"
        )

    with columna2:

        if unidad_volumen == "L":

            volumen_ingresado = st.number_input(
                "Volumen final del electrolito [L]",
                min_value=0.0,
                value=0.0,
                step=0.5,
                format="%.2f",
                key="prep_ew_volumen_l"
            )

            volumen_l = volumen_ingresado

        else:

            volumen_ingresado = st.number_input(
                "Volumen final del electrolito [mL]",
                min_value=0.0,
                value=0.0,
                step=100.0,
                format="%.2f",
                key="prep_ew_volumen_ml"
            )

            volumen_l = volumen_ingresado / 1000.0

    # --------------------------------------------------------
    # SEGUNDA FILA: CONCENTRACIONES
    # --------------------------------------------------------

    columna3, columna4 = st.columns(2)

    with columna3:

        concentracion_cobre = st.number_input(
            "Concentración objetivo de Cu²⁺ [g/L]",
            min_value=0.0,
            value=0.0,
            step=1.0,
            format="%.2f",
            key="prep_ew_cobre"
        )

    with columna4:

        concentracion_acido = st.number_input(
            "Concentración objetivo de H₂SO₄ [g/L]",
            min_value=0.0,
            value=0.0,
            step=5.0,
            format="%.2f",
            key="prep_ew_acido"
        )

    # --------------------------------------------------------
    # TERCERA FILA: PROPIEDADES DEL ÁCIDO
    # --------------------------------------------------------

    columna5, columna6 = st.columns(2)

    with columna5:

        pureza_acido = st.number_input(
            "Pureza del H₂SO₄ comercial [%]",
            min_value=0.0,
            max_value=100.0,
            value=0.0,
            step=0.5,
            format="%.2f",
            key="prep_ew_pureza_acido"
        )

    with columna6:

        densidad_acido = st.number_input(
            "Densidad del H₂SO₄ comercial [g/mL]",
            min_value=0.0,
            value=0.0,
            step=0.01,
            format="%.2f",
            key="prep_ew_densidad_acido"
        )

    # ========================================================
    # CÁLCULOS INTERNOS
    # ========================================================

    resultados = calcular_preparacion_electrolito(
        volumen_l=volumen_l,
        concentracion_cobre=concentracion_cobre,
        concentracion_acido=concentracion_acido,
        pureza_acido=pureza_acido,
        densidad_acido=densidad_acido
    )

    # Las cantidades no disponibles no equivalen
    # a una dosificación nula.

    requiere_acido = (
        volumen_l > 0
        and concentracion_acido > 0
    )

    masa_acido_disponible = (
        not requiere_acido
        or pureza_acido > 0
    )

    volumen_acido_disponible = (
        masa_acido_disponible
        and (
            not requiere_acido
            or densidad_acido > 0
        )
    )

    masa_acido_visible = (
        formatear_numero(
            resultados["masa_solucion_acido_g"]
        )
        if masa_acido_disponible
        else "No disponible"
    )

    volumen_acido_visible = (
        formatear_numero(
            resultados["volumen_acido_ml"]
        )
        if volumen_acido_disponible
        else "No disponible"
    )

    if not volumen_acido_disponible:

        st.warning(
            "Completa la pureza y la densidad del ácido "
            "comercial para obtener su dosificación. "
            "Las cantidades no disponibles no representan cero."
        )

    st.markdown("---")

    # ========================================================
    # 2. RESULTADOS DE PREPARACIÓN
    # ========================================================

    st.header("2. Resultados de Preparación")

    st.write(
        "Cantidades de reactivos necesarias para alcanzar "
        "las concentraciones seleccionadas."
    )

    resultado1, resultado2, resultado3 = st.columns(
        3,
        gap="medium"
    )

    # --------------------------------------------------------
    # TARJETA 1: SULFATO DE COBRE
    # --------------------------------------------------------

    with resultado1:

        st.markdown(
            tarjeta_resultado(
                titulo="🧪 CuSO₄·5H₂O requerido",
                valor=formatear_numero(
                    resultados["masa_sulfato_g"]
                ),
                unidad="gramos (g)",
                color="#22c55e",
                descripcion="Sulfato de cobre pentahidratado"
            ),
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # TARJETA 2: ÁCIDO SULFÚRICO
    # --------------------------------------------------------

    with resultado2:

        st.markdown(
            tarjeta_resultado(
                titulo="💧 H₂SO₄ comercial requerido",
                valor=volumen_acido_visible,
                unidad="mililitros (mL)",
                color="#38bdf8",
                descripcion="Volumen de ácido comercial"
            ),
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # TARJETA 3: MASA DE SOLUCIÓN ÁCIDA
    # --------------------------------------------------------

    with resultado3:

        st.markdown(
            tarjeta_resultado(
                titulo="⚖️ Masa de solución ácida",
                valor=masa_acido_visible,
                unidad="gramos (g)",
                color="#fbbf24",
                descripcion="Masa total de ácido comercial"
            ),
            unsafe_allow_html=True
        )

    st.caption(
        "Los resultados se actualizan automáticamente "
        "al modificar los parámetros de preparación."
    )

    st.markdown("---")

    # ========================================================
    # 3. RESUMEN DE REACTIVOS
    # ========================================================

    st.header("3. Resumen de Reactivos")

    tabla_reactivos = pd.DataFrame(
        {
            "Reactivo": [
                "Sulfato de cobre pentahidratado",
                "Ácido sulfúrico comercial"
            ],
            "Cantidad requerida": [
                (
                    f"{formatear_numero(resultados['masa_sulfato_g'])} g"
                ),
                (
                    f"{volumen_acido_visible} mL"
                    if volumen_acido_disponible
                    else "No disponible"
                )
            ]
        }
    )

    st.table(tabla_reactivos)

    st.download_button(
        "📥 Exportar resumen de reactivos a Excel",
        data=_excel_desde_tabla(
            tabla_reactivos,
            "Reactivos EW"
        ),
        file_name="preparacion_electrolito_reactivos.xlsx",
        mime=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        ),
        key="prep_ew_exportar_excel",
        disabled=not volumen_acido_disponible,
        use_container_width=True,
    )

    st.markdown("#### Condiciones de Preparación")

    resumen1, resumen2 = st.columns(2)

    with resumen1:

        st.write(
            "**Volumen final objetivo:** "
            f"{formatear_numero(volumen_ingresado)} "
            f"{unidad_volumen}"
        )

        st.write(
            "**Volumen equivalente:** "
            f"{formatear_numero(volumen_l, 3)} L"
        )

    with resumen2:

        st.write(
            "**Concentración de Cu²⁺:** "
            f"{formatear_numero(concentracion_cobre)} g/L"
        )

        st.write(
            "**Concentración de H₂SO₄:** "
            f"{formatear_numero(concentracion_acido)} g/L"
        )

    st.info(
        "El volumen ingresado corresponde al volumen "
        "final de la solución, no al volumen inicial "
        "de agua. Los volúmenes de los reactivos "
        "no deben sumarse directamente para determinar "
        "el volumen final."
    )

    st.warning(
        "Seguridad: la preparación de electrolitos "
        "con ácido sulfúrico concentrado requiere "
        "procedimientos de laboratorio autorizados, "
        "protección personal y control térmico. "
        "El ácido se incorpora lentamente al agua, "
        "nunca al revés. Los cálculos no sustituyen "
        "un procedimiento de seguridad."
    )

    st.caption(
        "Modelo de cálculo estequiométrico para "
        "preparación de soluciones. El sulfato de cobre "
        "pentahidratado se considera puro. No se "
        "contemplan impurezas adicionales, contracción "
        "de volumen ni cambios de densidad de la "
        "mezcla final."
    )

    # ========================================================
    # 4. EXPLICACIÓN DEL RESULTADO CON IA
    # ========================================================

    st.markdown("---")

    st.header("4. 🤖 Explicación del resultado con IA")

    st.write(
        "Solicita al asistente metalúrgico una explicación "
        "de las cantidades calculadas para preparar el electrolito rico."
    )

    datos_ia_validos = (
        volumen_l > 0
        and (
            concentracion_cobre > 0
            or concentracion_acido > 0
        )
        and (
            concentracion_acido == 0
            or (
                pureza_acido > 0
                and densidad_acido > 0
            )
        )
    )

    # La versión permite eliminar respuestas anteriores
    # cuando se actualizan las instrucciones de la IA.

    firma_ia = (
        "prep_ew_ia_v2",
        unidad_volumen,
        volumen_ingresado,
        concentracion_cobre,
        concentracion_acido,
        pureza_acido,
        densidad_acido
    )

    if st.session_state.get("prep_ew_ia_firma") != firma_ia:

        st.session_state["prep_ew_ia_firma"] = firma_ia

        st.session_state.pop(
            "prep_ew_ia_respuesta",
            None
        )

        st.session_state.pop(
            "prep_ew_ia_modelo",
            None
        )

    if st.button(
        "🤖 Explicar resultado con IA",
        key="prep_ew_explicar_resultado_ia",
        use_container_width=True,
        disabled=not datos_ia_validos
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

            # ================================================
            # DATOS DE ENTRADA PARA LA IA
            # ================================================

            datos_preparacion_ia = (
                "DATOS DE PREPARACIÓN DEL ELECTROLITO\n\n"

                f"Volumen final objetivo: "
                f"{formatear_numero(volumen_ingresado)} "
                f"{unidad_volumen}\n"

                f"Concentración nominal objetivo de cobre: "
                f"{formatear_numero(concentracion_cobre)} g/L\n"

                f"Concentración nominal objetivo de H₂SO₄: "
                f"{formatear_numero(concentracion_acido)} g/L\n"

                f"Masa de cobre elemental equivalente: "
                f"{formatear_numero(resultados['masa_cobre_g'])} g\n"

                f"Masa requerida de CuSO₄·5H₂O: "
                f"{formatear_numero(resultados['masa_sulfato_g'])} g\n"
            )

            if concentracion_acido > 0:

                datos_preparacion_ia += (
                    f"Pureza másica del ácido comercial: "
                    f"{formatear_numero(pureza_acido)} %\n"

                    f"Densidad del ácido comercial: "
                    f"{formatear_numero(densidad_acido)} g/mL\n"

                    f"Masa de solución ácida comercial: "
                    f"{formatear_numero(resultados['masa_solucion_acido_g'])} g\n"

                    f"Volumen requerido de ácido comercial: "
                    f"{formatear_numero(resultados['volumen_acido_ml'])} mL\n"
                )

            else:

                datos_preparacion_ia += (
                    "No se requiere añadir ácido sulfúrico comercial.\n"
                    "La pureza y densidad del ácido no aplican "
                    "a esta preparación.\n"
                    "Masa de solución ácida comercial: 0,00 g\n"
                    "Volumen de ácido comercial: 0,00 mL\n"
                )

            if concentracion_cobre == 0:

                datos_preparacion_ia += (
                    "No se requiere sulfato de cobre pentahidratado.\n"
                    "La solución objetivo no contiene cobre añadido.\n"
                )

            # ================================================
            # INSTRUCCIONES ESPECÍFICAS DE LA IA
            # ================================================

            instrucciones_ia = """
Actúa como especialista en hidrometalurgia,
química de soluciones y electrodeposición de cobre.

Analiza exclusivamente la preparación de electrolito
en laboratorio mediante reactivos químicos.

No confundas esta preparación con el enriquecimiento
industrial de electrolito mediante extracción por
solventes o reextracción SX.

La respuesta debe ser profesional, académica,
metalúrgicamente correcta, clara y proporcionada
a los datos disponibles.

==================================================
1. RESULTADOS
==================================================

Presenta los resultados calculados de manera ordenada,
preferentemente mediante una lista breve.

Identifica claramente:

- Volumen final objetivo de la solución.
- Concentración nominal objetivo de cobre.
- Concentración nominal objetivo de ácido sulfúrico.
- Masa de cobre elemental equivalente.
- Masa requerida de sulfato de cobre pentahidratado.
- Masa de solución ácida comercial.
- Volumen requerido de ácido comercial.

Cuando corresponda, indica la pureza másica y
la densidad declarada del ácido comercial.

Distingue los parámetros ingresados de las cantidades
calculadas.

No presentes las concentraciones objetivo como
concentraciones experimentalmente verificadas.

No afirmes que la concentración objetivo fue alcanzada
experimentalmente.

No muestres ni reconstruyas la masa de ácido puro.

No inventes cantidades adicionales de reactivos.

No inventes el volumen inicial de agua.

El volumen ingresado corresponde al volumen final
de la solución, no al volumen inicial de agua.

No repitas innecesariamente el volumen final.

==================================================
2. EXPLICACIÓN METALÚRGICA
==================================================

Explica que el sulfato de cobre pentahidratado aporta
cobre disuelto a la solución.

Diferencia la masa de cobre elemental equivalente
de la masa total de sulfato de cobre pentahidratado.

La masa de cobre elemental equivalente no representa
cobre metálico que deba añadirse directamente.

El modelo considera sulfato de cobre pentahidratado
sin corrección adicional por pureza.

No introduzcas correcciones de pureza de esta sal.

No describas todos los reactivos como puros cuando
el ácido comercial tiene una pureza inferior al 100 %.

Explica que la pureza del ácido sulfúrico comercial
corresponde a una fracción másica.

La densidad permite convertir la masa requerida
de solución ácida comercial en volumen de dosificación.

A masa requerida constante, una mayor densidad
implica un menor volumen de ácido comercial.

La densidad no modifica la masa de solución ácida
requerida por el cálculo estequiométrico.

Si la dosificación se realiza por volumen, una
densidad real distinta de la declarada puede alterar
la masa de ácido incorporada.

FUNCIÓN DEL COBRE EN ELECTRODEPOSICIÓN:

El cobre disuelto constituye la fuente de cobre
que puede reducirse y depositarse en el cátodo
durante la electrodeposición.

Cuando resulte pertinente, utiliza la reacción:

Cu²⁺ + 2e⁻ → Cu(s)

Aclara que esta reacción corresponde a la etapa
posterior de electrodeposición, no a una reacción
de deposición que esté ocurriendo durante la
preparación del electrolito.

FUNCIÓN DEL ÁCIDO SULFÚRICO:

El ácido sulfúrico contribuye a mantener un medio
ácido y a la conductividad eléctrica del electrolito.

No afirmes que aumentar la concentración de ácido
mejora necesariamente la eficiencia de corriente,
la calidad del depósito o la conductividad de
manera ilimitada o universalmente proporcional.

La conductividad depende de la composición,
temperatura y propiedades de la solución.

DISOCIACIÓN DEL ÁCIDO SULFÚRICO:

Si explicas la disociación, diferencia sus dos etapas.

Primera etapa, representada de forma simplificada:

H₂SO₄ → H⁺ + HSO₄⁻

Segunda etapa, correspondiente a un equilibrio:

HSO₄⁻ ⇌ H⁺ + SO₄²⁻

No representes ambas etapas como una disociación
completa e irreversible de todos los protones.

En electrolitos concentrados, la distribución de
especies depende de la composición y de las
actividades químicas.

No calcules la actividad de H⁺, la concentración
de protones libres ni el pH a partir de la
concentración nominal de ácido sulfúrico.

DIFERENCIACIÓN DE CONCEPTOS QUÍMICOS:

La concentración nominal de H₂SO₄ representa
la cantidad equivalente de ácido incorporada
por unidad de volumen final.

La acidez libre es una magnitud determinada
mediante un procedimiento analítico apropiado
para la matriz del electrolito.

El pH está relacionado con la actividad de
los protones.

No trates el pH, la concentración nominal de
ácido, la acidez libre y la actividad de H⁺
como magnitudes equivalentes.

No afirmes que una titulación determina
directamente la actividad de H⁺.

No afirmes que la medición de pH permite
determinar directamente la concentración
de H₂SO₄ en un electrolito concentrado.

==================================================
3. ANÁLISIS TÉCNICO
==================================================

Evalúa la coherencia estequiométrica y dimensional
de las cantidades proporcionadas.

No reemplaces los resultados de la calculadora.

No generes discrepancias artificiales por
recalcular a partir de resultados redondeados.

Diferencia coherencia matemática de validación
experimental.

Los resultados corresponden a una preparación
teórica basada en los parámetros ingresados.

No afirmes que la solución fue preparada,
analizada o verificada experimentalmente.

La concentración de cobre indicada corresponde
a la concentración nominal de cobre total
disuelto expresada como masa de Cu por litro.

No interpretes este valor como una determinación
directa de la concentración de Cu²⁺ libre
ni de su actividad química.

Las técnicas AAS e ICP permiten cuantificar
cobre elemental en la muestra mediante un
procedimiento analítico apropiado.

No permiten por sí solas determinar la
especiación química del cobre ni la actividad
de los iones Cu²⁺ libres.

Explica únicamente las limitaciones relevantes.

La transparencia de la solución no demuestra
por sí sola la disolución completa ni la
exactitud de las concentraciones.

No deduzcas la eficiencia de corriente,
la recuperación de cobre, la calidad del
depósito, la difusión, la migración o la
conductividad real únicamente a partir de
los datos de preparación.

No inventes anomalías, pérdidas, contaminaciones,
precipitados o problemas operacionales.

Si mencionas posibles desviaciones, identifícalas
como hipótesis que requieren comprobación.

No asignes probabilidades a causas sin evidencia.

No atribuyas automáticamente una baja eficiencia
de electrodeposición a una concentración
determinada de cobre o ácido.

No recomiendes modificar las concentraciones
objetivo sin un fundamento experimental
o una especificación del proceso.

Si no se añade ácido comercial, no interpretes
esa condición como ausencia absoluta de H⁺
ni como demostración de pH neutro.

Si la concentración objetivo de cobre es cero,
no afirmes que la solución puede producir
un depósito de cobre sin una fuente adicional.

==================================================
4. RECOMENDACIONES
==================================================

Formula recomendaciones concretas, justificadas
y relacionadas con la preparación del electrolito.

Prioriza entre dos y cuatro recomendaciones
pertinentes.

Cuando corresponda:

- Verificar la concentración total de cobre
  disuelto mediante un método analítico validado.

- Determinar la acidez libre mediante una
  titulación apropiada para la composición
  del electrolito.

- Comprobar la pureza declarada y la densidad
  del ácido comercial mediante información
  técnica confiable del lote.

- Controlar la temperatura durante la preparación.

- Completar el volumen final de la solución
  después del enfriamiento y de acuerdo con
  el procedimiento del laboratorio.

- Utilizar material volumétrico adecuado.

Diferencia la ficha de datos de seguridad
del certificado de análisis del reactivo.

No utilices la expresión agua aforada.

El aforo corresponde a la solución final.

No recomiendes preparar inicialmente el volumen
total objetivo de agua y añadir posteriormente
todos los reactivos.

No sumes directamente los volúmenes de los
reactivos para determinar el volumen final.

No inventes tolerancias analíticas, porcentajes
de error ni criterios de aceptación numéricos.

Si se requiere un criterio de aceptación,
remite a la incertidumbre del método validado
o al criterio establecido por el laboratorio.

No utilices expresiones incompletas como:

- ±X
- ±x aceptable
- diferencia menor que ±
- tolerancia desconocida

Si propones un ensayo comparativo, identifica
correctamente la variable independiente,
las variables dependientes y las condiciones
controladas.

No clasifiques como variable independiente
una magnitud que permanece constante.

No es obligatorio proponer un ensayo adicional
si las recomendaciones de verificación son
suficientes para el caso.

No recomiendes purificar reactivos ni efectuar
ensayos innecesarios.

Finaliza con una conclusión breve que distinga
los resultados teóricos de la comprobación
experimental.

==================================================
5. ADVERTENCIAS DE SEGURIDAD
==================================================

Cuando se utilice ácido sulfúrico comercial,
incluye una quinta sección de seguridad.

Indica que el ácido sulfúrico concentrado es
corrosivo y que su dilución es exotérmica.

El ácido debe añadirse lentamente al agua,
nunca el agua al ácido concentrado.

Controlar la temperatura durante la incorporación.

Completar el aforo de la solución final
después del enfriamiento.

Utilizar gafas contra salpicaduras químicas,
pantalla facial, guantes químicamente compatibles
y protección corporal adecuada.

Trabajar con ventilación apropiada y acceso
a lavaojos y ducha de emergencia.

Seguir la ficha de datos de seguridad y el
procedimiento autorizado por el laboratorio.

Si no existe un procedimiento autorizado,
no presentar el cálculo como autorización
para realizar la preparación.

No recomendar respiradores sin una evaluación
de riesgos.

No recomendar recipientes improvisados de agua
como sustitutos de equipos de emergencia.

Si no se utiliza ácido sulfúrico comercial,
adapta las recomendaciones de seguridad a los
reactivos realmente empleados.

==================================================
FORMATO OBLIGATORIO DE LA RESPUESTA
==================================================

Utiliza los siguientes encabezados:

## 1. Resultados

## 2. Explicación metalúrgica

## 3. Análisis técnico

## 4. Recomendaciones

## 5. Advertencias de seguridad para la preparación

Presenta la quinta sección de acuerdo con los
reactivos efectivamente utilizados.

Utiliza español técnico y profesional.

Utiliza coma decimal y dos decimales en
los resultados numéricos.

Los coeficientes estequiométricos, cargas
iónicas y subíndices químicos no requieren
dos decimales.

No conviertas innecesariamente los volúmenes
a otras unidades si ello genera pérdida de
precisión en la presentación.

Escribe todas las fórmulas químicas mediante
caracteres Unicode correctamente representados.

Ejemplos correctos:

Cu²⁺
CuSO₄·5H₂O
H₂SO₄
HSO₄⁻
SO₄²⁻
H⁺
H₂O
e⁻

Para las reacciones químicas, utiliza directamente
los caracteres Unicode y las flechas químicas:

Cu²⁺ + 2e⁻ → Cu(s)

H₂SO₄ → H⁺ + HSO₄⁻

HSO₄⁻ ⇌ H⁺ + SO₄²⁻

No utilices comandos LaTeX sin renderizar.

No utilices llaves, guiones bajos o símbolos
de programación para representar especies
químicas.

No muestres nombres internos de variables.

No muestres nombres de funciones de Python.

No menciones instrucciones internas, restricciones
del prompt ni indicaciones sobre cómo debes
generar la respuesta.

Evita expresiones como:

- KPI enviado.
- Se repite exactamente.
- Se conserva tal cual.
- Usted indicó.
- Según las instrucciones.
- No debo mostrar.
- No se me proporcionó.
- No propongo tiempos ni dosis.

Redacta directamente la explicación técnica.

No repitas los mismos resultados en todas
las secciones.

No extiendas innecesariamente el análisis.

No incluyas recomendaciones genéricas que no
guarden relación con los datos de preparación.
"""

            pregunta_ia = (
                datos_preparacion_ia
                + "\n\n"
                + instrucciones_ia
            )

            # ================================================
            # GENERACIÓN DE RESPUESTA
            # ================================================

            indicador_ia = st.empty()

            try:

                respuesta_ia, modelo_ia = generar_respuesta(
                    api_key=api_key,
                    mensajes=[],
                    pregunta=pregunta_ia,
                    indicador=indicador_ia,
                    tipo_asistente="calculadora",
                    calculadora="electrolito_rico"
                )

                respuesta_ia = (
                    formatear_respuesta_ia_electrolito(
                        respuesta_ia
                    )
                )

                st.session_state[
                    "prep_ew_ia_respuesta"
                ] = respuesta_ia

                st.session_state[
                    "prep_ew_ia_modelo"
                ] = modelo_ia

            except Exception as error:

                try:

                    st.error(
                        interpretar_error(error)
                    )

                except Exception:

                    st.error(
                        "No se pudo generar la explicación con IA."
                    )

            finally:

                indicador_ia.empty()

    # ========================================================
    # VISUALIZACIÓN DE LA RESPUESTA
    # ========================================================

    if not datos_ia_validos:

        st.info(
            "Ingresa un volumen final mayor que cero y al menos una "
            "concentración objetivo positiva. Si utilizas H₂SO₄, "
            "ingresa también su pureza y densidad para habilitar la IA."
        )

    elif st.session_state.get("prep_ew_ia_respuesta"):

        st.markdown(
            "### 🤖 Interpretación del asistente"
        )

        respuesta_visible = st.session_state[
            "prep_ew_ia_respuesta"
        ]

        st.markdown(respuesta_visible)

        if st.session_state.get("prep_ew_ia_modelo"):

            st.caption(
                f"Modelo utilizado: "
                f"{st.session_state['prep_ew_ia_modelo']}"
            )