import streamlit as st

# ============================================================
# IMPORTACIÓN DE MÓDULOS
# ============================================================

from modulos.inicio import mostrar_inicio, mostrar_quienes_somos

from modulos.caracterizacion import (
    mostrar_minerales,
    mostrar_estimador_ley
)

from modulos.conminucion import (
    mostrar_chancado,
    mostrar_granulometria,
    mostrar_razon_reduccion
)

from modulos.aglomeracion_lx import (
    mostrar_procesos_hidro,
    mostrar_aglomeracion,
    mostrar_preparacion_lx
)

from modulos.fundamentos_sx import mostrar_fundamentos_sx

from modulos.sx import (
    mostrar_sx,
    mostrar_calculadora_fa_fo
)

from modulos.electroobtencion import (
    mostrar_fundamentos_ew,
    mostrar_calculadora_ew
)

from modulos.preparacion_electrolito import (
    mostrar_preparacion_electrolito
)

from modulos.potenciales_reduccion import (
    mostrar_potenciales_reduccion
)

from modulos.asistente import mostrar_asistente


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="Calculadora de Procesos Metalúrgicos de Minerales Oxidados",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PERSISTENCIA DE DATOS ENTRE MÓDULOS
# ============================================================

# Claves correspondientes exclusivamente a campos de entrada
# que deben conservarse durante la sesión activa.
#
# No se incluyen botones, descargas, entradas del chat,
# resultados calculados ni componentes de activación temporal.

CLAVES_PERSISTENTES = {

    # --------------------------------------------------------
    # RAZÓN DE REDUCCIÓN
    # --------------------------------------------------------

    "rr_f80_input",
    "rr_p80_input",
    "rr_unidad",
    "rr_unidad_anterior",

    # --------------------------------------------------------
    # AGLOMERACIÓN Y CURADO
    # --------------------------------------------------------

    "agl_lab_base",
    "agl_lab_unidad",
    "agl_lab_masa",
    "agl_lab_humedad_inicial",
    "agl_lab_humedad_objetivo",
    "agl_lab_dosificacion",
    "agl_lab_concentracion",
    "agl_lab_densidad",

    # --------------------------------------------------------
    # PREPARACIÓN DE SOLUCIÓN LIXIVIANTE
    # --------------------------------------------------------

    "lx_unidad_volumen",
    "lx_volumen_solucion_laboratorio",
    "lx_ph_objetivo",
    "lx_pureza_acido",
    "lx_densidad_acido",

    # --------------------------------------------------------
    # CALCULADORA FA/FO
    # --------------------------------------------------------

    "sx_fafo_volumen_total",
    "sx_fafo_unidad",
    "sx_fafo_razon",

    # --------------------------------------------------------
    # SELECTOR DE ETAPA SX
    # --------------------------------------------------------

    "sx_etapa_seleccionada",

    # --------------------------------------------------------
    # EXTRACCIÓN POR SOLVENTES
    # --------------------------------------------------------

    "sx_ex_unidad_volumen",
    "sx_ex_corriente_concentracion",
    "sx_ex_forma_ingreso_fases",
    "sx_ex_razon_fafo",
    "sx_ex_total_fases",
    "sx_ex_q_pls",
    "sx_ex_q_org",
    "sx_ex_cu_pls",
    "sx_ex_cu_refino",
    "sx_ex_cu_org_desc",
    "sx_ex_cu_org_cargado",
    "sx_ex_unidad_masa_lab",

    # --------------------------------------------------------
    # REEXTRACCIÓN POR SOLVENTES
    # --------------------------------------------------------

    "sx_re_unidad_volumen",
    "sx_re_corriente_concentracion",
    "sx_re_forma_ingreso_fases",
    "sx_re_razon_fafo",
    "sx_re_total_fases",
    "sx_re_q_electrolito",
    "sx_re_q_organico",
    "sx_re_unidad_masa_lab",

    # --------------------------------------------------------
    # PREPARACIÓN DE ELECTROLITO RICO
    # --------------------------------------------------------

    "prep_ew_unidad_volumen",
    "prep_ew_volumen_l",
    "prep_ew_volumen_ml",
    "prep_ew_cobre",
    "prep_ew_acido",
    "prep_ew_pureza_acido",
    "prep_ew_densidad_acido",

    # --------------------------------------------------------
    # POTENCIALES DE REDUCCIÓN
    # --------------------------------------------------------

    "potencial_par_catodo",
    "potencial_par_anodo",

    # --------------------------------------------------------
    # ELECTRODEPOSICIÓN
    # --------------------------------------------------------

    # Área catódica activa total

    "ew_lab_unidad_dim",
    "ew_lab_caras_calculo",
    "ew_lab_cantidad_catodos",

    # Intensidad de corriente

    "ew_lab_modo_corriente",
    "ew_lab_corriente_manual",
    "ew_lab_densidad_corriente",
    "ew_lab_origen_area",
    "ew_lab_unidad_area",
    "ew_lab_caras_activas",
    "ew_lab_catodos_manual",

    # Masa teórica depositada

    "ew_lab_metal",
    "ew_lab_unidad_tiempo",

    # Masa real depositada

    "ew_lab_metodo_masa_real",
    "ew_lab_unidad_masa",

    # Eficiencia de corriente

    "ew_lab_modo_masa_teorica_eficiencia",
    "ew_lab_modo_masa_real_eficiencia",
    "ew_lab_masa_teorica_manual_eficiencia",
    "ew_lab_masa_real_manual_eficiencia",
}


# ============================================================
# CLAVES DINÁMICAS
# ============================================================

# Algunos campos utilizan claves que dependen de la unidad
# seleccionada o del nombre de la corriente metalúrgica.
#
# Estos prefijos permiten conservar sus valores sin necesidad
# de enumerar individualmente todas las unidades disponibles.

PREFIJOS_PERSISTENTES = (

    # Concentraciones de reextracción

    "sx_re_cu_",

    # Dimensiones catódicas

    "ew_lab_largo_",
    "ew_lab_ancho_",

    # Área ingresada manualmente

    "ew_lab_area_manual_",

    # Tiempo de electrólisis

    "ew_lab_tiempo_",

    # Masas experimentales

    "ew_lab_masa_inicial_",
    "ew_lab_masa_final_",
    "ew_lab_masa_lamina_",
)


# ============================================================
# CONSERVAR ESTADO DE LOS CAMPOS
# ============================================================

def conservar_datos_modulos():
    """
    Conserva los valores de los campos de entrada durante
    la sesión activa de Streamlit.

    La reasignación de las claves existentes evita que
    Streamlit elimine automáticamente los datos de widgets
    que dejan de mostrarse al cambiar de módulo.

    No inicializa campos nuevos ni modifica sus valores
    predeterminados.

    No modifica resultados calculados, respuestas de IA,
    fórmulas metalúrgicas ni datos de otros usuarios.
    """

    claves_actuales = list(st.session_state.keys())

    for clave in claves_actuales:

        if not isinstance(clave, str):
            continue

        es_clave_persistente = (
            clave in CLAVES_PERSISTENTES
        )

        es_clave_dinamica = (
            clave.startswith(PREFIJOS_PERSISTENTES)
        )

        if es_clave_persistente or es_clave_dinamica:

            st.session_state[clave] = (
                st.session_state[clave]
            )


# Ejecutar antes de crear los componentes de la interfaz.
# De esta manera se conservan también los campos que no
# se mostrarán durante la ejecución actual.

conservar_datos_modulos()


# ============================================================
# REGISTRO CENTRAL DE PÁGINAS
# ============================================================

PAGINAS = {
    "Inicio": mostrar_inicio,
    "Quiénes somos": mostrar_quienes_somos,

    "Minerales oxidados": mostrar_minerales,

    # Calculadora de Ley de Cabeza desactivada temporalmente.
    # Su código permanece guardado en modulos/caracterizacion.py.
    # Para reactivarla, quitar el comentario de la línea siguiente.
    # "Estimador Ley de Cabeza": mostrar_estimador_ley,

    "Fundamentos conminución": mostrar_chancado,
    "Análisis granulométrico": mostrar_granulometria,
    "Razón de Reducción": mostrar_razon_reduccion,

    "Fundamentos de Aglomeración y Lixiviación": mostrar_procesos_hidro,
    "Aglomeración y Curado de Laboratorio": mostrar_aglomeracion,
    "Preparación de Solución LX": mostrar_preparacion_lx,

    "Fundamentos SX": mostrar_fundamentos_sx,
    "Calculadora FA/FO": mostrar_calculadora_fa_fo,
    "Módulo Extracción / SX": mostrar_sx,

    "Fundamentos EW": mostrar_fundamentos_ew,
    "Preparación de Electrolito Rico": mostrar_preparacion_electrolito,
    "Potenciales de Reducción": mostrar_potenciales_reduccion,
    "Calculadora de Electrodepósito": mostrar_calculadora_ew,

    "Asistente Metalúrgico IA": mostrar_asistente
}


# ============================================================
# ESTADO DE NAVEGACIÓN
# ============================================================

if "pagina_actual" not in st.session_state:
    st.session_state.pagina_actual = "Inicio"


def cambiar_pagina(nombre_pagina):
    """Actualiza la página seleccionada."""

    if nombre_pagina in PAGINAS:
        st.session_state.pagina_actual = nombre_pagina


# ============================================================
# FUNCIÓN AUXILIAR PARA BOTONES
# ============================================================

def boton_navegacion(texto, pagina):
    """Genera un botón de navegación."""

    st.button(
        texto,
        key=f"nav_{pagina}",
        use_container_width=True,
        on_click=cambiar_pagina,
        args=(pagina,)
    )


# ============================================================
# MENÚ LATERAL
# ============================================================

with st.sidebar:

    st.title("Menú de Navegación")

    boton_navegacion("🏠 Inicio", "Inicio")
    boton_navegacion("👥 Quiénes somos", "Quiénes somos")

    st.markdown("---")

    # 1. CARACTERIZACIÓN MINERALÓGICA

    with st.expander(
        "1️⃣ Caracterización mineralógica",
        expanded=True
    ):

        boton_navegacion(
            "🟤 Minerales oxidados",
            "Minerales oxidados"
        )

        # ====================================================
        # CALCULADORA DE LEY DE CABEZA DESACTIVADA
        # ====================================================
        # El botón está oculto, pero su código sigue guardado.
        #
        # Para volver a mostrarlo, quitar los comentarios:
        #
        # boton_navegacion(
        #     "🧮 Estimador Ley de Cabeza",
        #     "Estimador Ley de Cabeza"
        # )

    # 2. CONMINUCIÓN

    with st.expander(
        "2️⃣ Conminución",
        expanded=True
    ):

        boton_navegacion(
            "🔨 Fundamentos conminución",
            "Fundamentos conminución"
        )

        boton_navegacion(
            "📊 Análisis granulométrico",
            "Análisis granulométrico"
        )

        boton_navegacion(
            "📐 Razón de Reducción",
            "Razón de Reducción"
        )

    # 3. AGLOMERACIÓN Y LIXIVIACIÓN

    with st.expander(
        "3️⃣ Aglomeración y LX",
        expanded=True
    ):

        boton_navegacion(
            "💧 Fundamentos de Aglomeración y Lixiviación",
            "Fundamentos de Aglomeración y Lixiviación"
        )

        boton_navegacion(
            "🧪 Aglomeración y Curado de Laboratorio",
            "Aglomeración y Curado de Laboratorio"
        )

        boton_navegacion(
            "🧪 Preparación de Solución LX",
            "Preparación de Solución LX"
        )

    # 4. EXTRACCIÓN POR SOLVENTES

    with st.expander(
        "4️⃣ Extracción por solventes",
        expanded=True
    ):

        boton_navegacion(
            "📘 Fundamentos del Proceso SX",
            "Fundamentos SX"
        )

        boton_navegacion(
            "🧪 Calculadora FA/FO",
            "Calculadora FA/FO"
        )

        boton_navegacion(
            "🧲 Módulo Extracción / SX",
            "Módulo Extracción / SX"
        )

    # 5. ELECTROOBTENCIÓN

    with st.expander(
        "5️⃣ Electroobtención",
        expanded=True
    ):

        boton_navegacion(
            "⚡ Fundamentos EW",
            "Fundamentos EW"
        )

        boton_navegacion(
            "🧪 Preparación de Electrolito Rico",
            "Preparación de Electrolito Rico"
        )

        boton_navegacion(
            "🔋 Potenciales de Reducción",
            "Potenciales de Reducción"
        )

        boton_navegacion(
            "🧮 Calculadora de Electrodepósito",
            "Calculadora de Electrodepósito"
        )

    st.markdown("---")

    # 6. ASISTENTE IA

    boton_navegacion(
        "🤖 Asistente Metalúrgico IA",
        "Asistente Metalúrgico IA"
    )


# ============================================================
# EJECUCIÓN DE LA PÁGINA SELECCIONADA
# ============================================================

pagina_actual = st.session_state.pagina_actual

if pagina_actual not in PAGINAS:

    st.warning(
        "La página seleccionada no existe. "
        "Se mostrará la página de inicio."
    )

    pagina_actual = "Inicio"
    st.session_state.pagina_actual = pagina_actual

funcion_pagina = PAGINAS[pagina_actual]

funcion_pagina()


# ============================================================
# PIE DE PÁGINA
# ============================================================

st.markdown("---")

st.markdown(
    """
    <p style="
        text-align: center;
        color: #a1aab5;
        font-size: 0.9rem;
    ">
        Creado por D&P
    </p>
    """,
    unsafe_allow_html=True
)