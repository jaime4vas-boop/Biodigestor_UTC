# Maqueta seccionada — Biodigestor BD-PTAR-UTC-600 v9

Modelo a escala **1:10** para impresión 3D, cortado por la mitad para que se vea
el interior. Tres piezas que encajan sin pegamento.

**Tamaño impreso:** 86 × 73 × 144 mm. Entra en cualquier impresora de escritorio.

---

## Lo importante: esta es la geometría CORREGIDA

El informe heredado verificaba los 600 L tratando el tanque como cilindro recto,
pero su propia tabla de cotas incluye un cono de descarga a 45°. Las dos cosas no
pueden ser ciertas a la vez: con el cono dentro de la altura de 1,14 m, el volumen
real cae a unos 457 L.

Esta maqueta corrige esa incoherencia. Con cono de 0,35 m y cuerpo cilíndrico de
1,00 m, el volumen interno da:

| | Maqueta | Objetivo del diseño |
|---|---|---|
| Cono de descarga (0,35 m) | 71,9 L | — |
| Cuerpo cilíndrico (1,00 m) | 528,1 L | — |
| **Total** | **600,0 L** | 600 L |
| Volumen útil (líquido) | 499,7 L | 500 L |
| Cámara de gas | 100,3 L | 100 L |

La altura total pasa de 1,14 m a **1,37 m**. Ese es el cambio que la maqueta hace
visible, y es un buen tema de conversación en el stand.

---

## Las tres piezas

| Archivo | Qué es | Filamento sugerido |
|---|---|---|
| `01_carcasa.stl` | Cuerpo, cono, techo, tuberías de carga y descarga, pies | Gris o blanco |
| `02_sedimento.stl` | Lodo sedimentado en el cono | Café oscuro |
| `03_liquido.stl` | Masa en digestión hasta el nivel de 500 L | Ámbar o café claro |

El contraste de colores es lo que hace que la maqueta se explique sola: se ve dónde
termina el líquido y dónde empieza la cámara de gas, sin que nadie tenga que
decirlo.

---

## Cómo imprimirla

**Material:** PLA. No necesita resistencia mecánica.

| Parámetro | Valor |
|---|---|
| Altura de capa | 0,2 mm |
| Perímetros | 3 |
| Relleno | 15 % carcasa · 10 % piezas de contenido |
| Soportes | Solo en la carcasa, modo "en todas partes" |
| Balsa o falda | Falda, 2 líneas |

**Orientación:**

- **Carcasa** — vertical, tal como viene el archivo, apoyada en los dos pies. El cono
  tiene 45° exactos y se imprime sin problema. Los soportes son solo para las dos
  tuberías horizontales y para el aro del drenaje.
- **Sedimento** — **gíralo 180°** para que la punta del cono quede arriba. Así apoya
  en toda su cara ancha y no necesita soporte.
- **Líquido** — tal como viene, apoyado en su cara inferior. Sin soportes.

Tiempo estimado: unas 5 a 6 horas las tres piezas juntas.

---

## Montaje

1. Retira los soportes de la carcasa y limpia el interior con una lima pequeña.
2. Mete primero el sedimento en el cono, con la punta hacia abajo.
3. Encima, el líquido. Debe quedar enrasado con la línea de 500 L.
4. Si quedan flojas, una gota de pegamento en el fondo basta.

Las piezas de contenido tienen 0,4 mm de holgura contra la pared interna. Si tu
impresora imprime generosa y quedan apretadas, baja el flujo o escala las piezas 2 y
3 al 99 %.

---

## Si la quieres más grande

```bash
python3 generar.py 1.5     # 1,5 veces: 129 × 110 × 216 mm
python3 generar.py 2.0     # el doble: 172 × 146 × 288 mm
```

A escala 1:5 (factor 2) la maqueta llena mucho más el stand, y aun así entra en una
Ender 3 o una Prusa. El factor solo cambia el tamaño impreso; la geometría y las
proporciones son las mismas.

---

## Qué decir en el stand

Tres frases que funcionan, en orden:

> *"Está cortada por la mitad para que vean lo que pasa adentro."*

> *"El café oscuro del fondo es el lodo que sedimenta y se purga por abajo. El claro
> es la masa en digestión. El hueco de arriba es la cámara de gas: cien litros, el
> veinte por ciento del volumen útil."*

> *"Y esta altura no es la del diseño original. El informe que recibimos calculaba el
> volumen como si el tanque fuera un cilindro recto, pero tiene un cono abajo. Al
> corregirlo, el reactor tiene que crecer veintitrés centímetros para seguir dando
> seiscientos litros."*

Esa última frase es la que convierte una maqueta bonita en evidencia de que
auditaron el diseño.

---

## Archivos

| Archivo | Contenido |
|---|---|
| `01_carcasa.stl` · `02_sedimento.stl` · `03_liquido.stl` | Listos para laminar |
| `generar.py` | Genera los STL; cambia las cotas ahí si ajustas el diseño |
| `vista_previa.png` | Las tres piezas y el conjunto |
