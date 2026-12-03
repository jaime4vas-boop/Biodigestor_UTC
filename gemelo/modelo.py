"""
Modelo de proceso y balance térmico del biodigestor BD-PTAR-UTC-600 v9.

Reactor de mezcla completa (CSTR) con alimentación continua y cinética de
degradación de primer orden, corregida por temperatura e inhibición por pH.

    dS/dt = (S_in - S) / TRH  -  k_ef(T, pH) * S

Se eligió primer orden y no ADM1 deliberadamente: ADM1 exige decenas de
parámetros de calibración que este proyecto no puede sustentar mientras el
lodo no esté caracterizado. Un modelo transparente y defendible vale más
que uno sofisticado sin datos.
"""

from dataclasses import dataclass
import math
import numpy as np
from scipy.integrate import solve_ivp

import parametros as P


# ---------------------------------------------------------------- factores

def factor_temperatura(T_c: float) -> float:
    """Corrección de Arrhenius simplificada, referida a 35 °C."""
    return P.THETA_ARRHENIUS ** (T_c - 35.0)


def factor_ph(ph: float) -> float:
    """Inhibición por pH como campana centrada en el óptimo.

    Vale 1,0 en el pH óptimo y cae a ~0,5 a media unidad de distancia.
    """
    return math.exp(-(((ph - P.PH_OPTIMO) / P.PH_ANCHO) ** 2))


def k_efectiva(T_c: float, ph: float) -> float:
    """Constante cinética efectiva (1/día)."""
    return P.K_35 * factor_temperatura(T_c) * factor_ph(ph)


# ---------------------------------------------------------------- resultado

@dataclass
class Resultado:
    """Estado estable del reactor para unas condiciones dadas."""
    T_c: float
    ph: float
    trh_dias: float
    k_efectiva: float
    s_entrada_g_l: float
    s_salida_g_l: float
    remocion: float
    ch4_l_dia: float
    biogas_l_dia: float
    energia_mj_dia: float
    glp_equivalente_kg_dia: float

    def resumen(self) -> str:
        return (
            f"T={self.T_c:.0f} °C  pH={self.ph:.1f}  TRH={self.trh_dias:.0f} d  "
            f"k={self.k_efectiva:.4f} 1/d  remoción={self.remocion*100:.1f} %  "
            f"biogás={self.biogas_l_dia:.0f} L/d  GLP eq={self.glp_equivalente_kg_dia:.3f} kg/d"
        )


# ---------------------------------------------------------------- proceso

def estado_estable(T_c=None, ph=None, trh_dias=None,
                   s_entrada_g_l=None, v_reactor_l=None) -> Resultado:
    """Resuelve el reactor en régimen permanente de forma analítica.

    En estado estable dS/dt = 0, de donde:
        S = S_in / (1 + k * TRH)
    y la eficiencia de remoción es:
        eta = k * TRH / (1 + k * TRH)
    """
    T_c = P.T_OPERACION_C if T_c is None else T_c
    ph = P.PH_OPERACION if ph is None else ph
    trh_dias = P.TRH_DIAS if trh_dias is None else trh_dias
    s_in = P.s_entrada_g_l() if s_entrada_g_l is None else s_entrada_g_l
    v_r = P.V_REACTOR_L if v_reactor_l is None else v_reactor_l

    k = k_efectiva(T_c, ph)
    s_out = s_in / (1.0 + k * trh_dias)
    remocion = (s_in - s_out) / s_in if s_in > 0 else 0.0

    caudal_l_dia = v_r / trh_dias
    sv_degradados_g_dia = (s_in - s_out) * caudal_l_dia
    ch4_l_dia = P.Y_CH4_L_POR_G_SV * sv_degradados_g_dia
    biogas_l_dia = ch4_l_dia / P.FRACCION_CH4

    energia_mj_dia = (ch4_l_dia / 1000.0) * P.PCI_CH4_MJ_M3
    glp_kg_dia = energia_mj_dia / P.PCI_GLP_MJ_KG

    return Resultado(
        T_c=T_c, ph=ph, trh_dias=trh_dias, k_efectiva=k,
        s_entrada_g_l=s_in, s_salida_g_l=s_out, remocion=remocion,
        ch4_l_dia=ch4_l_dia, biogas_l_dia=biogas_l_dia,
        energia_mj_dia=energia_mj_dia, glp_equivalente_kg_dia=glp_kg_dia,
    )


def arranque(dias=120, T_c=None, ph=None, trh_dias=None,
             s_entrada_g_l=None, s_inicial_g_l=0.0, puntos=600):
    """Simula el transitorio de arranque del reactor desde vacío.

    Devuelve (t, S, biogas_diario, biogas_acumulado).
    """
    T_c = P.T_OPERACION_C if T_c is None else T_c
    ph = P.PH_OPERACION if ph is None else ph
    trh_dias = P.TRH_DIAS if trh_dias is None else trh_dias
    s_in = P.s_entrada_g_l() if s_entrada_g_l is None else s_entrada_g_l

    k = k_efectiva(T_c, ph)
    caudal_l_dia = P.V_REACTOR_L / trh_dias

    def derivada(t, y):
        s = max(y[0], 0.0)
        ds = (s_in - s) / trh_dias - k * s
        ch4 = P.Y_CH4_L_POR_G_SV * k * s * P.V_REACTOR_L
        return [ds, ch4 / P.FRACCION_CH4]

    t_eval = np.linspace(0.0, dias, puntos)
    sol = solve_ivp(derivada, (0.0, dias), [s_inicial_g_l, 0.0],
                    t_eval=t_eval, method="LSODA", rtol=1e-8, atol=1e-10)

    s = sol.y[0]
    acumulado = sol.y[1]
    biogas_diario = P.Y_CH4_L_POR_G_SV * k * s * P.V_REACTOR_L / P.FRACCION_CH4
    return sol.t, s, biogas_diario, acumulado


# ---------------------------------------------------------------- térmico

def coeficiente_global(espesor_aislante_m=0.0) -> float:
    """Coeficiente global de transferencia U (W/m²·K).

    Suma las resistencias en serie: convección interior, pared de HDPE,
    aislante opcional y convección exterior.
    """
    r = 1.0 / P.H_INTERNO_W_M2K
    r += P.ESPESOR_PARED_M / P.K_HDPE_W_MK
    if espesor_aislante_m > 0.0:
        r += espesor_aislante_m / P.K_AISLANTE_W_MK
    r += 1.0 / P.H_EXTERNO_W_M2K
    return 1.0 / r


def demanda_termica(T_objetivo_c=None, T_ambiente_c=None,
                    espesor_aislante_m=0.0) -> dict:
    """Energía diaria necesaria para sostener la temperatura de operación.

    Solo considera pérdidas por las paredes en régimen permanente. No
    incluye el calentamiento del sustrato que entra cada día, que es menor
    pero no nulo.
    """
    T_obj = P.T_OPERACION_C if T_objetivo_c is None else T_objetivo_c
    T_amb = P.T_AMBIENTE_C if T_ambiente_c is None else T_ambiente_c

    u = coeficiente_global(espesor_aislante_m)
    area = P.area_reactor_m2()
    potencia_w = u * area * (T_obj - T_amb)
    energia_mj_dia = potencia_w * 86400.0 / 1e6

    return {
        "U_w_m2k": u,
        "area_m2": area,
        "potencia_w": potencia_w,
        "energia_mj_dia": energia_mj_dia,
        "energia_kwh_dia": energia_mj_dia / 3.6,
    }


def balance_energetico(T_objetivo_c=None, T_ambiente_c=None,
                       espesor_aislante_m=0.0, ph=None, trh_dias=None) -> dict:
    """Compara lo que el reactor produce contra lo que cuesta calentarlo."""
    T_obj = P.T_OPERACION_C if T_objetivo_c is None else T_objetivo_c
    res = estado_estable(T_c=T_obj, ph=ph, trh_dias=trh_dias)
    dem = demanda_termica(T_obj, T_ambiente_c, espesor_aislante_m)
    producido = res.energia_mj_dia
    requerido = dem["energia_mj_dia"]
    return {
        "producido_mj_dia": producido,
        "requerido_mj_dia": requerido,
        "balance_mj_dia": producido - requerido,
        "veces": (requerido / producido) if producido > 0 else float("inf"),
        "viable": producido > requerido,
        "detalle_termico": dem,
        "proceso": res,
    }
