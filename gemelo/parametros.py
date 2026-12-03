"""
Parámetros de diseño del biodigestor BD-PTAR-UTC-600 v9.

Todo valor que el proyecto no ha medido queda marcado como SUPUESTO.
Cambiar un número aquí y en ningún otro sitio.

Fuente de los valores heredados: informe de Proyecto Tecnológico UTC
(Chasipanta, Chicaiza, Gualán e Hidalgo), secciones 3.1 a 3.3.
"""

# --- Reactor -----------------------------------------------------------
V_REACTOR_L = 500.0        # volumen útil de líquido (L)
V_GAS_L = 100.0            # cámara de gas (L)
D_INTERNO_M = 0.82         # diámetro interno (m)
H_TOTAL_M = 1.14           # altura total (m)
ESPESOR_PARED_M = 0.010    # pared de HDPE (m)

# --- Alimentación ------------------------------------------------------
CARGA_KG_DIA = 4.17        # SUPUESTO: lodo fresco alimentado (kg/día)
DILUCION = 3.0             # SUPUESTO: partes de agua por parte de lodo
ST_FRACCION = 0.225        # SUPUESTO: sólidos totales del lodo crudo
SV_SOBRE_ST = 0.80         # SUPUESTO: sólidos volátiles sobre ST

# --- Cinética ----------------------------------------------------------
K_35 = 0.12                # constante de primer orden a 35 °C (1/día)
THETA_ARRHENIUS = 1.06     # coeficiente de corrección por temperatura
Y_CH4_L_POR_G_SV = 0.25    # rendimiento (L CH4 / g SV degradado)
FRACCION_CH4 = 0.60        # SUPUESTO: contenido de metano del biogás

# --- Operación ---------------------------------------------------------
TRH_DIAS = 30.0            # tiempo de retención hidráulica de diseño
T_OPERACION_C = 35.0       # temperatura objetivo (mesofílico)
PH_OPERACION = 7.0         # pH objetivo
PH_OPTIMO = 7.0
PH_ANCHO = 0.6             # ancho de la campana de inhibición por pH

# --- Entorno (Latacunga, ~2750 m) --------------------------------------
T_AMBIENTE_C = 14.0        # temperatura media ambiente (°C)

# --- Propiedades térmicas ----------------------------------------------
K_HDPE_W_MK = 0.45         # conductividad del HDPE (W/m·K)
H_INTERNO_W_M2K = 500.0    # convección interior, líquido agitado
H_EXTERNO_W_M2K = 15.0     # convección exterior con viento moderado
K_AISLANTE_W_MK = 0.025    # poliuretano, si se aísla

# --- Energía -----------------------------------------------------------
PCI_CH4_MJ_M3 = 35.8       # poder calorífico inferior del metano
PCI_GLP_MJ_KG = 46.0       # poder calorífico inferior del GLP

# --- Derivados ---------------------------------------------------------
def caudal_alimentacion_l_dia() -> float:
    """Volumen diario alimentado, asumiendo densidad 1 kg/L."""
    return CARGA_KG_DIA * (1.0 + DILUCION)

def sv_alimentados_g_dia() -> float:
    """Sólidos volátiles que entran al reactor cada día (g SV/día)."""
    return CARGA_KG_DIA * ST_FRACCION * SV_SOBRE_ST * 1000.0

def s_entrada_g_l() -> float:
    """Concentración de SV en la mezcla alimentada (g SV/L)."""
    return sv_alimentados_g_dia() / caudal_alimentacion_l_dia()

def st_mezcla_fraccion() -> float:
    """Sólidos totales de la mezcla ya diluida."""
    return (CARGA_KG_DIA * ST_FRACCION) / (CARGA_KG_DIA * (1.0 + DILUCION))

def carga_organica_g_l_dia() -> float:
    """Carga orgánica volumétrica, OLR (g SV por litro de reactor y día)."""
    return sv_alimentados_g_dia() / V_REACTOR_L

def area_reactor_m2() -> float:
    """Superficie de intercambio con el ambiente (lateral + tapa + fondo)."""
    import math
    r = D_INTERNO_M / 2.0
    lateral = math.pi * D_INTERNO_M * H_TOTAL_M
    tapas = 2.0 * math.pi * r ** 2
    return lateral + tapas
