# Gemelo digital — Biodigestor BD-PTAR-UTC-600 v9

Modelo dinámico del biodigestor anaerobio de lodos de la PTAR de la
Universidad Técnica de Cotopaxi. Grupo G03, Ingeniería Industrial.

## Qué es esto, con precisión

**No es un gemelo digital completo**, y conviene decirlo así en la
sustentación. Un gemelo exige un activo físico que alimente el modelo con
datos en vivo, y el reactor todavía no existe.

| Nivel | Qué es | Estado del proyecto |
|---|---|---|
| Modelo digital | Representación estática | Lo que había: CAD + cálculos |
| **Modelo dinámico** | Simula el comportamiento en el tiempo | **Esto** |
| Sombra digital | El físico alimenta al modelo | `capa_datos.py` lo deja listo |
| Gemelo digital | El modelo también actúa sobre el físico | Fuera de alcance |

La capa de datos ya está construida: el día que el ESP32 publique lecturas,
solo cambia `capa_datos.py` y el resto del gemelo sigue funcionando.

## El hallazgo principal

El cálculo heredado estima 313 L/día de biogás asumiendo **conversión total**
del sustrato. Un reactor de mezcla completa real nunca convierte el 100 %:

| Escenario | Remoción | Biogás | vs diseño |
|---|---|---|---|
| Cálculo heredado | 100 % | 313 L/día | — |
| CSTR a 35 °C | 78 % | 245 L/día | −22 % |
| CSTR a 25 °C | 67 % | 209 L/día | −33 % |
| CSTR a 14 °C (ambiente de Latacunga) | 51 % | 161 L/día | −49 % |

Y el balance térmico es más duro todavía. Sostener 35 °C en un tanque de HDPE
sin aislar, con 14 °C de ambiente, cuesta **79,7 MJ/día** frente a los
**5,25 MJ/día** que el biogás produce: un déficit de **15 veces**.

| Aislamiento | U (W/m²·K) | Calor requerido | Balance |
|---|---|---|---|
| Sin aislamiento | 11,00 | 79,7 MJ/día | déficit 15,2× |
| Poliuretano 25 mm | 0,92 | 6,6 MJ/día | déficit 1,3× |
| Poliuretano 50 mm | 0,48 | 3,5 MJ/día | viable, +1,8 MJ/día |
| Poliuretano 100 mm | 0,24 | 1,8 MJ/día | viable, +3,5 MJ/día |

**Conclusión de diseño:** el régimen mesofílico solo se sostiene con al menos
50 mm de aislamiento. Sin aislar, el reactor opera en psicrofílico y el TRH de
30 días es insuficiente.

## El modelo

Reactor de mezcla completa con alimentación continua y degradación de primer
orden:

    dS/dt = (S_in − S) / TRH − k_ef(T, pH) · S

con corrección de temperatura y de pH:

    k_ef = k₃₅ · θ^(T−35) · I_pH        θ = 1,06
    I_pH = exp(−((pH − 7,0) / 0,6)²)

En estado estable:

    S = S_in / (1 + k·TRH)
    η  = k·TRH / (1 + k·TRH)

Y el balance térmico en régimen permanente:

    Q = U · A · (T_reactor − T_ambiente)
    1/U = 1/h_int + e_pared/k_HDPE + e_aislante/k_aislante + 1/h_ext

### Por qué primer orden y no ADM1

ADM1 es el modelo estándar de la IWA y existe `PyADM1`, pero tiene unas 35
variables de estado y decenas de parámetros de calibración. Sin caracterización
del lodo no hay forma de calibrarlo, y usarlo sería sofisticación falsa: ante la
pregunta "¿de dónde salieron esos coeficientes?" no habría respuesta. Un modelo
de primer orden es transparente, se calibra con los pocos datos disponibles y
se defiende.

## Archivos

| Archivo | Qué hace |
|---|---|
| `parametros.py` | Todos los valores de diseño en un solo sitio. Los supuestos están marcados |
| `modelo.py` | Cinética, estado estable, arranque transitorio y balance térmico |
| `escenarios.py` | Corre los escenarios, imprime las tablas y genera las figuras |
| `tablero.py` | Tablero interactivo de Streamlit para la sustentación |
| `capa_datos.py` | Lectura de sensores y contraste medición contra modelo |
| `estilo.py` | Paleta y estilo de las gráficas |
| `datos/plantilla_sensores.csv` | Plantilla donde el ESP32 escribirá las lecturas |
| `salidas/` | Figuras generadas |

## Cómo se ejecuta

```bash
pip install -r requirements.txt

python3 escenarios.py      # tablas de validación y figuras en salidas/
python3 capa_datos.py      # estado de la capa de datos
streamlit run tablero.py   # tablero interactivo
```

## Supuestos declarados

Ninguno de estos valores tiene respaldo experimental. Mantenerlos marcados es
lo que protege la honestidad técnica del trabajo.

- Carga de 4,17 kg/día y dilución 1:3, heredados del informe anterior
- Sólidos totales del lodo en 22,5 %, inferidos del factor 0,18 de la ecuación
  de producción del informe
- Sólidos volátiles al 80 % sobre ST
- Contenido de metano del 60 %, sin ensayo de composición
- Rendimiento de 0,25 L CH₄ por g de SV degradado
- k₃₅ = 0,12 día⁻¹ y θ = 1,06, valores de literatura sin calibrar con este lodo
- Temperatura ambiente media de 14 °C para Latacunga
- Coeficientes de convección de 500 W/m²·K interior y 15 W/m²·K exterior

## Inconsistencias que el modelo deja a la vista

1. **ST de la mezcla.** Con los supuestos del informe, la dilución 1:3 deja la
   mezcla en 5,62 % de ST, por debajo del rango 8–12 % que el propio informe
   declara.
2. **Concentración de entrada.** El balance de masa del informe implica
   45,0 g SV/L, pero su simulación en Colab arrancó con 25 g/L. Son cargas
   orgánicas distintas.
3. **Modelo de lote contra diseño continuo.** La simulación heredada es de
   lote; el diseño es de alimentación continua. De ahí la contradicción entre
   sus propias gráficas.

## Qué falta para subir de nivel

- Caracterización del lodo: ST, SV, pH y contaminantes → calibra el modelo
- Ficha de presión admisible del tanque → cierra el módulo de presión
- Reactor construido e instrumentado → convierte esto en sombra digital
- Análisis térmico y estructural en Fusion 360 → complementa el módulo térmico
