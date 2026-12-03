"""
Tablero interactivo del gemelo digital BD-PTAR-UTC-600 v9.

Ejecutar con:

    pip install -r requirements.txt
    streamlit run tablero.py

Mueve los deslizadores durante la sustentación para mostrar cómo responde
el reactor a la temperatura, la carga y el tiempo de retención.
"""

import numpy as np
import pandas as pd
import streamlit as st

import parametros as P
import modelo as M

BIOGAS_DISENO = 313.0

st.set_page_config(page_title="Gemelo digital · Biodigestor PTAR-UTC",
                   layout="wide")

st.title("Gemelo digital del biodigestor BD-PTAR-UTC-600")
st.caption(
    "Modelo de mezcla completa con cinética de primer orden corregida por "
    "temperatura y pH. Los valores de entrada son supuestos de diseño "
    "mientras el lodo no esté caracterizado."
)

# ----------------------------------------------------------- controles
with st.sidebar:
    st.header("Condiciones de operación")
    temperatura = st.slider("Temperatura del reactor (°C)",
                            10.0, 40.0, float(P.T_OPERACION_C), 0.5)
    ph = st.slider("pH del sustrato", 5.5, 8.5, float(P.PH_OPERACION), 0.1)
    trh = st.slider("Tiempo de retención hidráulica (días)",
                    10.0, 70.0, float(P.TRH_DIAS), 1.0)

    st.header("Alimentación")
    carga = st.slider("Lodo alimentado (kg/día)",
                      1.0, 12.0, float(P.CARGA_KG_DIA), 0.1)
    st_lodo = st.slider("Sólidos totales del lodo crudo (%)",
                        5.0, 40.0, P.ST_FRACCION * 100, 0.5)
    dilucion = st.slider("Dilución (partes de agua por parte de lodo)",
                         0.0, 6.0, float(P.DILUCION), 0.5)

    st.header("Entorno")
    t_ambiente = st.slider("Temperatura ambiente (°C)",
                           0.0, 30.0, float(P.T_AMBIENTE_C), 0.5)
    aislante_mm = st.slider("Aislante de poliuretano (mm)", 0, 150, 0, 5)

# ----------------------------------------------------------- derivados
caudal = carga * (1.0 + dilucion)
sv_dia = carga * (st_lodo / 100.0) * P.SV_SOBRE_ST * 1000.0
s_in = sv_dia / caudal if caudal > 0 else 0.0
st_mezcla = (carga * st_lodo / 100.0) / caudal * 100.0 if caudal > 0 else 0.0
v_reactor = caudal * trh

r = M.estado_estable(T_c=temperatura, ph=ph, trh_dias=trh,
                     s_entrada_g_l=s_in, v_reactor_l=v_reactor)
termico = M.demanda_termica(temperatura, t_ambiente, aislante_mm / 1000.0)

# ----------------------------------------------------------- indicadores
c1, c2, c3, c4 = st.columns(4)
c1.metric("Biogás", f"{r.biogas_l_dia:.0f} L/día",
          f"{(r.biogas_l_dia / BIOGAS_DISENO - 1) * 100:+.0f} % vs diseño")
c2.metric("Metano", f"{r.ch4_l_dia:.0f} L/día")
c3.metric("Remoción de SV", f"{r.remocion * 100:.0f} %")
c4.metric("GLP equivalente", f"{r.glp_equivalente_kg_dia:.3f} kg/día",
          f"{r.glp_equivalente_kg_dia * 365:.0f} kg/año")

# ----------------------------------------------------------- avisos
if v_reactor > 600:
    st.warning(
        f"El volumen útil requerido sube a {v_reactor:.0f} L y no cabe en el "
        f"tanque de 600 L. Reduce la carga, la dilución o el TRH."
    )
if not 8.0 <= st_mezcla <= 12.0:
    st.warning(
        f"Los sólidos totales de la mezcla quedan en {st_mezcla:.1f} %, fuera "
        f"del rango de trabajo 8–12 % que declara el diseño."
    )
if not 6.8 <= ph <= 7.2:
    st.warning(
        f"El pH de {ph:.1f} está fuera del rango metanogénico 6,8–7,2. "
        f"La cinética cae al {M.factor_ph(ph) * 100:.0f} % de su valor óptimo."
    )
if termico["energia_mj_dia"] > r.energia_mj_dia:
    veces = termico["energia_mj_dia"] / r.energia_mj_dia if r.energia_mj_dia else 0
    st.error(
        f"Sostener {temperatura:.0f} °C cuesta "
        f"{termico['energia_mj_dia']:.1f} MJ/día, {veces:.1f} veces la energía "
        f"que produce el biogás ({r.energia_mj_dia:.1f} MJ/día). "
        f"Con este aislamiento el régimen no se sostiene solo."
    )
else:
    st.success(
        f"El biogás produce {r.energia_mj_dia:.1f} MJ/día y mantener la "
        f"temperatura cuesta {termico['energia_mj_dia']:.1f} MJ/día. "
        f"Queda un excedente de "
        f"{r.energia_mj_dia - termico['energia_mj_dia']:.1f} MJ/día."
    )

# ----------------------------------------------------------- curvas
izq, der = st.columns(2)

with izq:
    st.subheader("Arranque del reactor")
    t, s, diario, acum = M.arranque(dias=int(max(120, trh * 4)),
                                    T_c=temperatura, ph=ph, trh_dias=trh,
                                    s_entrada_g_l=s_in)
    st.line_chart(pd.DataFrame({"biogás (L/día)": diario}, index=t),
                  x_label="días", y_label="L/día")

with der:
    st.subheader("Respuesta a la temperatura")
    temps = np.linspace(10, 40, 61)
    serie = [M.estado_estable(T_c=x, ph=ph, trh_dias=trh,
                              s_entrada_g_l=s_in,
                              v_reactor_l=v_reactor).biogas_l_dia
             for x in temps]
    st.line_chart(pd.DataFrame({"biogás (L/día)": serie}, index=temps),
                  x_label="temperatura (°C)", y_label="L/día")

# ----------------------------------------------------------- detalle
with st.expander("Detalle de cálculo"):
    st.dataframe(pd.DataFrame([
        ("Caudal alimentado", f"{caudal:.2f} L/día"),
        ("SV alimentados", f"{sv_dia:.0f} g SV/día"),
        ("Concentración de entrada", f"{s_in:.2f} g SV/L"),
        ("ST de la mezcla", f"{st_mezcla:.2f} %"),
        ("Volumen útil requerido", f"{v_reactor:.0f} L"),
        ("Carga orgánica (OLR)", f"{sv_dia / v_reactor:.2f} g SV/(L·día)"),
        ("k efectiva", f"{r.k_efectiva:.4f} 1/día"),
        ("Factor de temperatura", f"{M.factor_temperatura(temperatura):.3f}"),
        ("Factor de pH", f"{M.factor_ph(ph):.3f}"),
        ("Sustrato a la salida", f"{r.s_salida_g_l:.2f} g SV/L"),
        ("U del reactor", f"{termico['U_w_m2k']:.2f} W/m²·K"),
        ("Pérdida térmica", f"{termico['potencia_w']:.0f} W"),
    ], columns=["Variable", "Valor"]), hide_index=True,
        use_container_width=True)

st.caption(
    "Nivel de madurez: modelo digital dinámico preparado para gemelo. "
    "Sin reactor físico no hay flujo de datos en vivo; la capa de datos "
    "está lista para recibir las lecturas del ESP32."
)
