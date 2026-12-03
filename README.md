# Biodigestor anaerobio de lodos PTAR-UTC

Rediseño y validación por simulación de un prototipo de biodigestor de 600 L para los
lodos de la planta de tratamiento de aguas residuales de la Universidad Técnica de
Cotopaxi.

**Proyecto Tecnológico · Grupo G03 · Ingeniería Industrial · UTC · 2026**

🔗 **[Abrir el SCADA interactivo](https://jaime4vas-boop.github.io/Biodigestor_utc/scada.html)**
 · [Portada del proyecto](https://jaime4vas-boop.io/Biodigestor_utc/)

> Reemplaza `TUUSUARIO` por tu usuario de GitHub en estos dos enlaces.

---

## Qué es este proyecto

No parte de cero. Audita un diseño de biodigestor que existía en el expediente de la
carrera pero que **nunca fue construido ni verificado**.

El trabajo tuvo tres fases: diagnóstico criterio por criterio, levantamiento de la
información disponible, y rediseño con validación por simulación.

| Indicador | Resultado |
|---|---|
| Criterios técnicos auditados | 44 |
| Observaciones por corregir o verificar | 28 |
| Mejoras críticas identificadas | 3 |
| Aspectos de información verificados | 34 |

---

## Los cuatro hallazgos

**1. El volumen no cuadra con la geometría.** El informe heredado verifica los 600 L
tratando el tanque como cilindro recto, pero su propia tabla de cotas incluye un cono
de descarga a 45°. Con el cono dentro de la altura de 1,14 m el volumen cae a unos
457 L. Para dar 600 L reales el reactor debe medir **1,37 m**.

**2. La presión de diseño se contradice.** Válvula de alivio calibrada a 1,5 bar junto
a manómetro de columna de 0–60 mbar: dos órdenes de magnitud de diferencia. Un tanque
de HDPE de 600 L no es un recipiente a presión.

**3. La ecuación de producción está incompleta.** Declara sólidos volátiles del 80 %
pero sustituye 0,18. A la fórmula le falta el término de sólidos totales:

```
V_biogás = m_sustrato · %ST · %SV · Y_CH4 / %CH4
```

**4. El régimen mesofílico no se sostiene solo.** El diseño declara 30–40 °C sin
sistema que los mantenga. En Latacunga, a 2.750 m y con 14 °C de media, el reactor
opera en psicrofílico y el tiempo de retención de 30 días no alcanza.

---

## Lo que el modelo reveló

El cálculo heredado asume conversión total del sustrato. Un reactor de mezcla completa
nunca convierte el 100 %:

| Escenario | Remoción de SV | Biogás | Frente al diseño |
|---|---|---|---|
| Cálculo heredado | 100 % | 313 L/día | — |
| CSTR a 35 °C | 78 % | 245 L/día | −22 % |
| CSTR a 25 °C | 67 % | 209 L/día | −33 % |
| CSTR a 14 °C (ambiente) | 51 % | 161 L/día | −49 % |

Y el balance térmico es más duro. Sostener 35 °C sin aislamiento cuesta **79,7 MJ/día**
frente a los **5,25 MJ/día** que el biogás produce:

| Aislamiento | U (W/m²·K) | Calor requerido | Balance |
|---|---|---|---|
| Sin aislar | 11,00 | 79,7 MJ/día | déficit 15,2× |
| Poliuretano 25 mm | 0,92 | 6,6 MJ/día | déficit 1,3× |
| Poliuretano 50 mm | 0,48 | 3,5 MJ/día | viable, +1,8 MJ/día |
| Poliuretano 100 mm | 0,24 | 1,8 MJ/día | viable, +3,5 MJ/día |

**Conclusión de diseño:** el régimen mesofílico solo se sostiene con al menos 50 mm de
aislamiento.

### Sustitución de GLP

Los 313 L/día de biogás equivalen a **0,146 kg de GLP al día**: unos 53 kg al año,
3,6 cilindros de 15 kg. El valor del prototipo no está en la energía que produce, sino
en la gestión del lodo, el cumplimiento normativo y su uso docente.

---

## Contenido del repositorio

| Carpeta | Qué contiene |
|---|---|
| [`scada.html`](scada.html) | Sistema de supervisión con sinóptico isométrico. Se abre en el navegador |
| [`gemelo/`](gemelo/) | Gemelo digital en Python: modelo de proceso, balance térmico, escenarios y tablero |
| [`maqueta/`](maqueta/) | Archivos STL de la maqueta seccionada a escala 1:10, listos para imprimir |
| [`imagenes/`](imagenes/) | Gráficas y vistas generadas |

### Ejecutar el gemelo digital

```bash
cd gemelo
pip install -r requirements.txt
python3 escenarios.py      # tablas de validación y gráficas
streamlit run tablero.py   # tablero interactivo
```

### Imprimir la maqueta

Los tres STL de [`maqueta/`](maqueta/) se abren directamente en Cura, PrusaSlicer o
Bambu Studio. Las instrucciones de orientación y parámetros están en
[`maqueta/LEEME.md`](maqueta/LEEME.md).

---

## Alcance y limitaciones

Declararlas es parte del trabajo:

- **No se construyó el prototipo físico** ni se operó.
- **No se realizaron ensayos de laboratorio** sobre lodo, biogás ni digestato.
- **No se certifica la presión admisible** del tanque: se especifica el requisito.
- **El digestato no está autorizado para uso agrícola.** El lodo de una PTAR requiere
  caracterización conforme a la regulación de ARCA sobre uso de lodos. Diluir no es un
  tratamiento sanitario.
- **El SCADA monitorea, no protege.** La válvula de alivio, el antirretorno de llama y
  la detección de fugas son hardware independiente.

### Supuestos declarados

Ninguno tiene respaldo experimental todavía:

- Carga de 4,17 kg/día y dilución 1:3, heredados del informe anterior
- Sólidos totales del lodo en 22,5 %, inferidos del factor 0,18 de la ecuación
- Sólidos volátiles al 80 % sobre ST
- Contenido de metano del 60 %, sin ensayo de composición
- Rendimiento de 0,25 L CH₄ por g de SV degradado
- k₃₅ = 0,12 día⁻¹ y θ = 1,06, de literatura, sin calibrar con este lodo

### Datos pendientes

| Dato | Qué bloquea | A quién se pide |
|---|---|---|
| Caracterización del lodo | Dimensionamiento y producción | PTAR-UTC / laboratorio |
| Ficha de presión admisible del tanque | Calibración del alivio | Fabricante |
| Especificación del gasómetro | Almacenamiento y protecciones | Proveedor |
| Consumo y precio fechado del GLP | Cálculo de ahorro | Administración del campus |

---

## Por qué este repositorio existe

El diagnóstico registró que el código de simulación del grupo anterior no era
accesible y que sus resultados no podían reproducirse. Este repositorio cierra ese
pendiente: todo el modelo, los datos de entrada y los archivos de fabricación están
aquí, ejecutables y documentados.

Si otro grupo retoma el proyecto, no empieza buscando archivos perdidos.

---

## Licencia

[CC BY 4.0](LICENSE) — se permite compartir y adaptar con atribución.
