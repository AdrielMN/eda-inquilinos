# EDA de inquilinos

Análisis exploratorio de 12,170 perfiles de personas que buscan compañero de departamento (Práctica 2 de *Introducción a la Ciencia de Datos*, Unidad 2). Este repositorio es el proyecto de la Práctica 3 · Reto 3 (Unidad 3): el mismo análisis, ahora bajo control de versiones.

**Autor:** Alvaro Adriel Márquez Negroe

## Contenido

| Archivo | Para qué sirve |
|---|---|
| `eda_inquilinos.py` | Script que limpia los datos y genera las gráficas |
| `ds_inquilinos_v3.csv` | Datos originales (12,170 filas y 21 columnas) |
| `PRACTICA_2_ALVARO_ADRIEL_MARQUEZ_NEGROE.ipynb` | Cuaderno completo de la Práctica 2, con las 20 preguntas |
| `figuras/` | Gráficas que produce el script |

## Cómo reproducirlo

```bash
pip install pandas numpy matplotlib
python eda_inquilinos.py
```

El script imprime un resumen en la terminal y guarda las gráficas en `figuras/`. Debe ejecutarse desde la carpeta del proyecto, porque lee `ds_inquilinos_v3.csv` con ruta relativa.

## Limpieza aplicada

1. Nombres de columna en minúsculas y sin espacios sobrantes.
2. Marcas de faltante (`?`, `-`, `sin dato`) convertidas en `NaN`.
3. Textos normalizados (minúsculas, sin acentos); `regueton` corregido a `reggaeton`; `salsa` y `maestria`, que no están en el catálogo, pasan a `NaN`.
4. `presupuesto_renta` convertido a número (venía como `"$12,400"` en 376 filas).
5. Valores imposibles a `NaN`: edad fuera de 18 a 70, horas de sueño fuera de 3 a 12 y renta a más de 3 rangos intercuartílicos.
6. Duplicados eliminados: exactos y por `id_inquilino` (se conserva el primero). Quedan 12,000 filas.
7. Imputación: mediana en las columnas numéricas y moda en las categóricas.

## Resultados principales

- Fuma el 47.82 % de los inquilinos; el 53.56 % tiene mascotas y el 52.64 % prefiere quedarse en casa como plan perfecto.
- Nivel educativo: 6,113 universitaria, 3,231 secundaria y 2,656 primaria.
- Mediana de edad: 34 años; de presupuesto de renta: $9,300; de horas de sueño: 6.9.

## Pregunta 21

**¿El presupuesto de renta mediano cambia si el inquilino tiene mascotas?**

Sí, y a favor de quienes las tienen: la mediana es de $9,600 con mascotas y de $8,900 sin ellas, una diferencia de $700. Como control, calculé la misma mediana sin imputar los faltantes ($9,700 contra $8,800) y la diferencia se mantiene, así que la imputación no la explica.

| Mascotas | Mediana | Media | Inquilinos |
|---|---|---|---|
| Con mascotas | $9,600 | $9,632.80 | 6,427 |
| Sin mascotas | $8,900 | $8,820.69 | 5,573 |

![Renta mediana según mascotas](figuras/p21.png)

Esto describe una asociación entre ambas variables; con estos datos no se puede decir que tener mascotas cause un presupuesto mayor. Para reproducirlo, ejecute `python eda_inquilinos.py`: la sección final del resumen y la gráfica `figuras/p21.png` corresponden a esta pregunta.
