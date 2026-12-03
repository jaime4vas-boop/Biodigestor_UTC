"""
Capa de datos del gemelo: aquí entran las lecturas de los sensores.

Hoy el reactor no existe, así que el gemelo corre con valores de diseño.
Cuando el ESP32 empiece a publicar, este módulo es el único que cambia:
leer_mediciones() devuelve el mismo dicccionario y el resto del gemelo
sigue funcionando sin tocarse.

Etiquetas según el diagrama de instrumentación del proyecto:
    TT-01  temperatura (PT100)      QT-01  pH
    PI-01  presión del domo         FQ-01  caudal de biogás
    AT-01  composición del gas
"""

from pathlib import Path
import pandas as pd

import parametros as P

ARCHIVO = Path(__file__).parent / "datos" / "plantilla_sensores.csv"


def valores_de_diseno() -> dict:
    """Condiciones nominales, mientras no haya mediciones."""
    return {
        "origen": "diseño",
        "TT_01_temperatura_c": P.T_OPERACION_C,
        "QT_01_ph": P.PH_OPERACION,
        "PI_01_presion_mbar": None,
        "FQ_01_biogas_l_dia": None,
        "AT_01_ch4_pct": P.FRACCION_CH4 * 100.0,
        "AT_01_h2s_ppm": None,
    }


def leer_mediciones(archivo=ARCHIVO) -> dict:
    """Última lectura real disponible, o los valores de diseño si no hay.

    Devuelve siempre el mismo diccionario, de modo que el resto del gemelo
    no distingue entre operar con datos o con supuestos: solo cambia la
    clave 'origen'.
    """
    if not Path(archivo).exists():
        return valores_de_diseno()

    df = pd.read_csv(archivo)
    df = df.dropna(subset=["TT_01_temperatura_c", "QT_01_ph"], how="all")
    if df.empty:
        return valores_de_diseno()

    fila = df.sort_values("marca_tiempo").iloc[-1]
    base = valores_de_diseno()
    base["origen"] = f"medición {fila['marca_tiempo']}"
    for clave in list(base):
        if clave in fila.index and pd.notna(fila[clave]):
            base[clave] = float(fila[clave])
    return base


def contraste_con_modelo() -> pd.DataFrame:
    """Compara lo medido contra lo que el modelo predice.

    Este es el contraste que convierte un modelo en una sombra digital:
    cuando la diferencia se sale de tolerancia, algo pasa en el reactor
    que el modelo no explica.
    """
    import modelo as M

    m = leer_mediciones()
    pred = M.estado_estable(T_c=m["TT_01_temperatura_c"], ph=m["QT_01_ph"])
    filas = [
        ("Biogás (L/día)", m["FQ_01_biogas_l_dia"], pred.biogas_l_dia),
        ("CH4 (%)", m["AT_01_ch4_pct"], P.FRACCION_CH4 * 100.0),
    ]
    datos = []
    for nombre, medido, predicho in filas:
        desvio = (None if medido is None
                  else (medido / predicho - 1.0) * 100.0 if predicho else None)
        datos.append({
            "variable": nombre,
            "medido": medido,
            "modelo": round(predicho, 2),
            "desvío_%": None if desvio is None else round(desvio, 1),
        })
    return pd.DataFrame(datos)


if __name__ == "__main__":
    m = leer_mediciones()
    print(f"Origen de los datos: {m['origen']}")
    print()
    print(contraste_con_modelo().to_string(index=False))
