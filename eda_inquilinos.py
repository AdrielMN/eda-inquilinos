"""EDA de inquilinos (Práctica 2) como script.

Lee ds_inquilinos_v3.csv, aplica la misma limpieza del cuaderno de la Práctica 2
y guarda tres gráficas en la carpeta figuras/.

Uso:  python eda_inquilinos.py
"""
import os
import unicodedata

import matplotlib

matplotlib.use("Agg")  # sin ventana: solo guarda las figuras
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RUTA = "ds_inquilinos_v3.csv"
CARPETA_FIGURAS = "figuras"
MARCAS_FALTANTE = ["?", "-", "sin dato"]


def normaliza(x):
    """Minúsculas, sin acentos ni espacios sobrantes; arregla la codificación rota de 'mañana'."""
    if pd.isna(x):
        return x
    x = str(x).replace("√±", "ñ")
    x = unicodedata.normalize("NFKD", x)
    x = "".join(ch for ch in x if not unicodedata.combining(ch))
    return x.strip().lower()


def limpiar(ruta=RUTA):
    """Devuelve (df limpio e imputado, df sin imputar) con los mismos pasos de la Práctica 2."""
    df = pd.read_csv(ruta)
    df.columns = df.columns.str.strip().str.lower()

    # Faltantes disfrazados ("?", "-", "sin dato") -> NaN
    for c in df.select_dtypes(exclude="number").columns:
        marcado = df[c].astype("string").str.strip().str.lower().isin(MARCAS_FALTANTE)
        df[c] = df[c].where(~marcado, np.nan)

    # Textos: minúsculas, sin acentos; 'regueton' -> 'reggaeton'; categorías fuera de catálogo -> NaN
    cols_cat = [c for c in df.select_dtypes(exclude="number").columns if c != "presupuesto_renta"]
    for c in cols_cat:
        df[c] = df[c].map(normaliza)
    df["musica_tipo"] = df["musica_tipo"].replace({"regueton": "reggaeton"})
    df.loc[df["musica_tipo"] == "salsa", "musica_tipo"] = np.nan
    df.loc[df["nivel_educativo"] == "maestria", "nivel_educativo"] = np.nan

    # Presupuesto: "$12,400" -> 12400.0
    texto = df["presupuesto_renta"].astype("string").str.replace(r"[\$,\s]", "", regex=True)
    df["presupuesto_renta"] = pd.to_numeric(texto, errors="coerce").astype(float)

    # Valores imposibles -> NaN (edad 18-70, sueño 3-12 h, renta a más de 3 x IQR)
    df.loc[(df["edad"] < 18) | (df["edad"] > 70), "edad"] = np.nan
    df.loc[(df["horas_sueno"] < 3) | (df["horas_sueno"] > 12), "horas_sueno"] = np.nan
    p = df["presupuesto_renta"]
    q1, q3 = p.quantile(0.25), p.quantile(0.75)
    iqr = q3 - q1
    df.loc[(p < q1 - 3 * iqr) | (p > q3 + 3 * iqr), "presupuesto_renta"] = np.nan

    # Duplicados: exactos y por id_inquilino (se conserva el primero)
    df = df.drop_duplicates().drop_duplicates(subset="id_inquilino", keep="first")
    sin_imputar = df.copy()

    # Imputación: mediana en numéricas, moda en categóricas
    num_cols = ["edad", "presupuesto_renta", "horas_sueno"]
    cat_cols = [c for c in df.columns if c not in num_cols + ["id_inquilino"]]
    df[num_cols] = df[num_cols].fillna(df[num_cols].median())
    df[cat_cols] = df[cat_cols].fillna(df[cat_cols].mode().iloc[0])
    return df.reset_index(drop=True), sin_imputar


def guarda(fig, nombre):
    os.makedirs(CARPETA_FIGURAS, exist_ok=True)
    fig.tight_layout()
    fig.savefig(os.path.join(CARPETA_FIGURAS, nombre), dpi=120)
    plt.close(fig)


def pregunta_21(df, sin_imputar):
    """Pregunta 21: ¿el presupuesto de renta mediano cambia si el inquilino tiene mascotas?"""
    resumen = df.groupby("mascotas")["presupuesto_renta"].agg(["median", "mean", "count"]).round(2)
    # Control: la misma mediana sin imputar (la imputación usa la mediana global y podría acercar los grupos)
    sin = sin_imputar.groupby("mascotas")["presupuesto_renta"].median()
    resumen["mediana sin imputar"] = sin
    print("\nPregunta 21: presupuesto de renta según mascotas")
    print(resumen.to_string())
    diferencia = resumen.loc["con mascotas", "median"] - resumen.loc["sin mascotas", "median"]
    print(f"Diferencia de medianas (con - sin mascotas): ${diferencia:,.0f}")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(resumen.index, resumen["median"], color=["#4c78a8", "#9ecae9"])
    for i, v in enumerate(resumen["median"]):
        ax.text(i, v + 150, f"${v:,.0f}", ha="center")
    ax.set_title("Renta mediana según mascotas")
    ax.set_xlabel("Mascotas")
    ax.set_ylabel("Presupuesto de renta mediano ($)")
    ax.set_ylim(0, resumen["median"].max() * 1.15)
    guarda(fig, "p21.png")


def main():
    df, sin_imputar = limpiar()
    print("Filas y columnas tras la limpieza:", df.shape)
    print("Valores faltantes restantes:", int(df.isna().sum().sum()))

    # Hábitos (% del total)
    habitos = pd.Series({
        "Fuma": (df["fumador"] == "si").mean() * 100,
        "Tiene mascotas": (df["mascotas"] == "con mascotas").mean() * 100,
        "Plan perfecto: quedarse en casa": (df["plan_perfecto"] == "casa").mean() * 100,
    }).round(2)
    print("\nHábitos (%):")
    print(habitos.to_string())
    fig, ax = plt.subplots(figsize=(8, 3))
    habitos.plot.barh(ax=ax, color="#4c78a8")
    ax.set_title("Hábitos de los inquilinos (% del total)")
    ax.set_xlabel("Porcentaje (%)")
    ax.set_xlim(0, 100)
    guarda(fig, "habitos.png")

    # Nivel educativo
    edu = df["nivel_educativo"].value_counts()
    print("\nNivel educativo:")
    print(edu.to_string())
    fig, ax = plt.subplots(figsize=(6, 4))
    edu.plot.bar(ax=ax, color="#4c78a8", rot=0)
    ax.set_title("Nivel educativo")
    ax.set_xlabel("Nivel educativo")
    ax.set_ylabel("Número de inquilinos")
    guarda(fig, "nivel_educativo.png")

    # Edad, renta y sueño
    estadisticos = df[["edad", "presupuesto_renta", "horas_sueno"]].agg(["mean", "median", "std"]).T
    print("\nEdad, presupuesto de renta y horas de sueño:")
    print(estadisticos.round(2).to_string())
    fig, ax = plt.subplots(1, 3, figsize=(14, 3.8))
    for a, (c, etiqueta) in zip(ax, [("edad", "Edad (años)"),
                                     ("presupuesto_renta", "Presupuesto de renta ($)"),
                                     ("horas_sueno", "Horas de sueño")]):
        a.hist(df[c], bins=30, color="#4c78a8", edgecolor="white")
        a.axvline(df[c].median(), color="green", label="mediana")
        a.set_title(f"Histograma de {c}")
        a.set_xlabel(etiqueta)
        a.set_ylabel("Frecuencia")
        a.legend()
    guarda(fig, "distribuciones.png")

    pregunta_21(df, sin_imputar)


if __name__ == "__main__":
    main()
