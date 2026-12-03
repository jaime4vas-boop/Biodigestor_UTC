"""
Corre los escenarios del gemelo digital y genera las gráficas de salida.

    python3 escenarios.py

Escribe las figuras en salidas/ e imprime la tabla de validación contra el
cálculo de diseño heredado.
"""

import numpy as np
import matplotlib
import matplotlib.pyplot as plt

import parametros as P
import modelo as M
import estilo

BIOGAS_DISENO_L_DIA = 313.0   # valor del informe heredado
SALIDAS = "salidas"


def tabla_validacion():
    print("=" * 78)
    print("VALIDACIÓN DEL MODELO CONTRA EL CÁLCULO DE DISEÑO")
    print("=" * 78)
    print(f"Carga alimentada        : {P.CARGA_KG_DIA:.2f} kg/día de lodo")
    print(f"Caudal de mezcla        : {P.caudal_alimentacion_l_dia():.2f} L/día")
    print(f"SV alimentados          : {P.sv_alimentados_g_dia():.1f} g SV/día")
    print(f"Concentración de entrada: {P.s_entrada_g_l():.2f} g SV/L")
    print(f"ST de la mezcla         : {P.st_mezcla_fraccion()*100:.2f} %  "
          f"(el informe declara 8-10 %)")
    print(f"Carga orgánica (OLR)    : {P.carga_organica_g_l_dia():.2f} g SV/(L·día)")
    print()
    print(f"{'Escenario':<34}{'k (1/d)':>9}{'Remoción':>11}"
          f"{'Biogás':>11}{'vs diseño':>11}")
    print("-" * 78)

    filas = [
        ("Cálculo heredado (conversión total)", None),
        ("CSTR a 35 °C (objetivo mesofílico)", 35.0),
        ("CSTR a 25 °C", 25.0),
        ("CSTR a 20 °C", 20.0),
        ("CSTR a 14 °C (ambiente Latacunga)", 14.0),
    ]
    for nombre, temp in filas:
        if temp is None:
            print(f"{nombre:<34}{'—':>9}{'100,0 %':>11}"
                  f"{BIOGAS_DISENO_L_DIA:>9.0f} L{'—':>11}")
            continue
        r = M.estado_estable(T_c=temp)
        delta = (r.biogas_l_dia / BIOGAS_DISENO_L_DIA - 1.0) * 100.0
        print(f"{nombre:<34}{r.k_efectiva:>9.4f}{r.remocion*100:>10.1f} %"
              f"{r.biogas_l_dia:>9.0f} L{delta:>10.0f} %")
    print()


def tabla_termica():
    print("=" * 78)
    print("BALANCE ENERGÉTICO: ¿ALCANZA EL BIOGÁS PARA CALENTAR EL REACTOR?")
    print("=" * 78)
    print(f"{'Aislamiento':<22}{'U (W/m²K)':>11}{'Pérdida':>12}"
          f"{'Producido':>12}{'Balance':>12}{'':>8}")
    print("-" * 78)
    casos = [("Sin aislamiento", 0.0), ("Poliuretano 25 mm", 0.025),
             ("Poliuretano 50 mm", 0.050), ("Poliuretano 100 mm", 0.100)]
    for nombre, esp in casos:
        b = M.balance_energetico(espesor_aislante_m=esp)
        marca = "viable" if b["viable"] else f"déficit {b['veces']:.1f}x"
        print(f"{nombre:<22}{b['detalle_termico']['U_w_m2k']:>11.2f}"
              f"{b['requerido_mj_dia']:>10.1f} MJ"
              f"{b['producido_mj_dia']:>10.2f} MJ"
              f"{b['balance_mj_dia']:>10.1f} MJ  {marca:>8}")
    print()
    print("Pérdidas por pared en régimen permanente, de 35 °C a 14 °C ambiente.")
    print("No incluye el calentamiento del sustrato que entra cada día.")
    print()


def figura_arranque():
    t, s, diario, acum = M.arranque(dias=120)
    estilo.aplicar()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))

    ax1.plot(t, s, color=estilo.SERIE_1)
    ax1.set_title("El sustrato se estabiliza, no se agota")
    ax1.set_xlabel("días desde el arranque")
    ax1.set_ylabel("sustrato en el reactor (g SV/L)")
    ss = M.estado_estable()
    ax1.axhline(ss.s_salida_g_l, color=estilo.REFERENCIA, linewidth=1,
                linestyle="--")
    ax1.annotate(f"estado estable {ss.s_salida_g_l:.1f} g/L",
                 xy=(t[-1], ss.s_salida_g_l), xytext=(-6, 8),
                 textcoords="offset points", ha="right",
                 color=estilo.TEXTO_SUAVE, fontsize=9)

    ax2.plot(t, diario, color=estilo.SERIE_1)
    ax2.axhline(BIOGAS_DISENO_L_DIA, color=estilo.REFERENCIA, linewidth=1,
                linestyle="--")
    ax2.annotate(f"cálculo de diseño {BIOGAS_DISENO_L_DIA:.0f} L/día",
                 xy=(t[-1], BIOGAS_DISENO_L_DIA), xytext=(-6, 8),
                 textcoords="offset points", ha="right",
                 color=estilo.TEXTO_SUAVE, fontsize=9)
    ax2.annotate(f"modelo {diario[-1]:.0f} L/día",
                 xy=(t[-1], diario[-1]), xytext=(-6, -16),
                 textcoords="offset points", ha="right",
                 color=estilo.TEXTO, fontsize=9)
    ax2.set_title("La producción llega a un techo por debajo del diseño")
    ax2.set_xlabel("días desde el arranque")
    ax2.set_ylabel("biogás (L/día)")
    ax2.set_ylim(0, max(BIOGAS_DISENO_L_DIA * 1.15, diario.max() * 1.2))

    fig.suptitle("Arranque del reactor a 35 °C, pH 7,0 y TRH de 30 días",
                 x=0.012, ha="left", fontsize=13, color=estilo.TEXTO,
                 fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(f"{SALIDAS}/01_arranque.png", dpi=160)
    plt.close(fig)


def figura_temperatura():
    temps = np.linspace(10, 40, 61)
    biogas = [M.estado_estable(T_c=t).biogas_l_dia for t in temps]
    estilo.aplicar()
    fig, ax = plt.subplots(figsize=(8.5, 4.6))

    ax.plot(temps, biogas, color=estilo.SERIE_1)
    ax.axhline(BIOGAS_DISENO_L_DIA, color=estilo.REFERENCIA, linewidth=1,
               linestyle="--")
    ax.annotate(f"cálculo de diseño: {BIOGAS_DISENO_L_DIA:.0f} L/día",
                xy=(10.4, BIOGAS_DISENO_L_DIA), xytext=(0, 7),
                textcoords="offset points", color=estilo.TEXTO_SUAVE,
                fontsize=9)
    ax.axvspan(30, 40, color=estilo.SERIE_3, alpha=0.08)
    ax.annotate("rango mesofílico\nde diseño", xy=(35, 40), ha="center",
                color=estilo.TEXTO_SUAVE, fontsize=9)

    for t_marca in (14.0, 35.0):
        r = M.estado_estable(T_c=t_marca)
        ax.plot([t_marca], [r.biogas_l_dia], marker="o", markersize=7,
                color=estilo.SERIE_1, markeredgecolor=estilo.SUPERFICIE,
                markeredgewidth=2)
        dx, ha = (8, "left") if t_marca < 25 else (-10, "right")
        ax.annotate(f"{r.biogas_l_dia:.0f} L/día a {t_marca:.0f} °C",
                    xy=(t_marca, r.biogas_l_dia), xytext=(dx, -14),
                    textcoords="offset points", color=estilo.TEXTO,
                    ha=ha, fontsize=9)

    ax.set_title("Sin control térmico la producción cae a la mitad")
    ax.set_xlabel("temperatura de operación (°C)")
    ax.set_ylabel("biogás en estado estable (L/día)")
    ax.set_ylim(0, BIOGAS_DISENO_L_DIA * 1.1)
    fig.tight_layout()
    fig.savefig(f"{SALIDAS}/02_temperatura.png", dpi=160)
    plt.close(fig)


def figura_balance_termico():
    casos = [("Sin\naislamiento", 0.0), ("Poliuretano\n25 mm", 0.025),
             ("Poliuretano\n50 mm", 0.050), ("Poliuretano\n100 mm", 0.100)]
    requerido, producido = [], []
    for _, esp in casos:
        b = M.balance_energetico(espesor_aislante_m=esp)
        requerido.append(b["requerido_mj_dia"])
        producido.append(b["producido_mj_dia"])

    estilo.aplicar()
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    x = np.arange(len(casos))
    ancho = 0.38
    ax.bar(x - ancho / 2, requerido, ancho, color=estilo.SERIE_2,
           label="Calor requerido", edgecolor=estilo.SUPERFICIE, linewidth=2)
    ax.bar(x + ancho / 2, producido, ancho, color=estilo.SERIE_1,
           label="Energía del biogás", edgecolor=estilo.SUPERFICIE, linewidth=2)

    for i, v in enumerate(requerido):
        ax.annotate(f"{v:.0f}", xy=(i - ancho / 2, v), xytext=(0, 4),
                    textcoords="offset points", ha="center",
                    color=estilo.TEXTO, fontsize=9)
    ax.annotate(f"{producido[0]:.1f}", xy=(0 + ancho / 2, producido[0]),
                xytext=(0, 4), textcoords="offset points", ha="center",
                color=estilo.TEXTO, fontsize=9)

    ax.set_yscale("log")
    ax.set_ylim(1, 160)
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100])
    ax.yaxis.set_major_formatter(
        matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xticks(x)
    ax.set_xticklabels([c[0] for c in casos])
    ax.set_ylabel("energía (MJ/día, escala logarítmica)")
    ax.set_title("Calentar el reactor a 35 °C cuesta más de lo que produce")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(f"{SALIDAS}/03_balance_termico.png", dpi=160)
    plt.close(fig)


def figura_trh():
    trhs = np.linspace(10, 70, 61)
    estilo.aplicar()
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    series = [(35.0, estilo.SERIE_1, "35 °C"),
              (25.0, estilo.SERIE_2, "25 °C"),
              (14.0, estilo.SERIE_3, "14 °C")]
    for temp, color, etiqueta in series:
        y = [M.estado_estable(T_c=temp, trh_dias=d).remocion * 100 for d in trhs]
        ax.plot(trhs, y, color=color, label=etiqueta)
        ax.annotate(etiqueta, xy=(trhs[-1], y[-1]), xytext=(6, -3),
                    textcoords="offset points", color=estilo.TEXTO, fontsize=9)

    ax.axvline(P.TRH_DIAS, color=estilo.REFERENCIA, linewidth=1, linestyle="--")
    ax.annotate("TRH de diseño\n30 días", xy=(P.TRH_DIAS, 12), xytext=(6, 0),
                textcoords="offset points", color=estilo.TEXTO_SUAVE, fontsize=9)
    ax.set_title("A baja temperatura hace falta mucho más tiempo de retención")
    ax.set_xlabel("tiempo de retención hidráulica (días)")
    ax.set_ylabel("remoción de sólidos volátiles (%)")
    ax.set_ylim(0, 100)
    ax.set_xlim(10, 76)
    ax.legend(loc="lower right", title=None)
    fig.tight_layout()
    fig.savefig(f"{SALIDAS}/04_trh.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    tabla_validacion()
    tabla_termica()
    figura_arranque()
    figura_temperatura()
    figura_balance_termico()
    figura_trh()
    print(f"Figuras escritas en {SALIDAS}/")
