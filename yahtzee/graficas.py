"""Gráficas de los resultados de la simulación."""

from math import sqrt

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

Z_95 = 1.96
COLORES = ("#2a6f97", "#e07a1f")


def _nueva_figura(filas, columnas, ancho, alto):
    """Crea la figura sin abrir ventana (solo se guarda en archivo)."""
    plt.switch_backend("Agg")
    return plt.subplots(filas, columnas, figsize=(ancho, alto))


def _guardar(figura, ruta):
    """Ajusta márgenes, guarda la imagen y libera la memoria."""
    figura.tight_layout()
    figura.savefig(ruta, dpi=150)
    plt.close(figura)


def graficar_histogramas(experimentos, ruta):
    """Distribución de puntajes de cada jugador en cada enfrentamiento."""
    figura, ejes = _nueva_figura(2, 2, 11, 8)
    for eje, experimento in zip(ejes.flat, experimentos.values()):
        for i, estrategia in enumerate(experimento["estrategias"]):
            puntajes = [r.puntajes[i] for r in experimento["resultados"]]
            eje.hist(
                puntajes,
                bins=30,
                alpha=0.6,
                color=COLORES[i],
                label=f"J{i + 1}: {estrategia.nombre}",
            )
        eje.set_title(experimento["titulo"])
        eje.set_xlabel("Puntaje final")
        eje.set_ylabel("Partidas")
        eje.legend()
    _guardar(figura, ruta)


def graficar_convergencia(experimentos, ruta):
    """Cómo se estabiliza la probabilidad de victoria del jugador 1."""
    figura, ejes = _nueva_figura(2, 2, 11, 8)
    for eje, experimento in zip(ejes.flat, experimentos.values()):
        tamanos = [n for n, _ in experimento["curva"]]
        valores = [p for _, p in experimento["curva"]]
        final = valores[-1]
        margen = [Z_95 * sqrt(final * (1 - final) / n) for n in tamanos]
        eje.plot(tamanos, valores, marker="o", color=COLORES[0])
        eje.fill_between(
            tamanos,
            [max(0.0, final - m) for m in margen],
            [min(1.0, final + m) for m in margen],
            alpha=0.2,
            color=COLORES[1],
            label="Margen de error al 95%",
        )
        eje.set_xscale("log")
        eje.set_title(experimento["titulo"])
        eje.set_xlabel("Partidas simuladas (escala log)")
        eje.set_ylabel("P(gana el jugador 1)")
        eje.legend()
    _guardar(figura, ruta)


def graficar_medias(estadisticas, ruta):
    """Puntaje promedio de cada estrategia con su intervalo de confianza."""
    figura, eje = _nueva_figura(1, 1, 7, 5)
    nombres = [fila[0] for fila in estadisticas]
    medias = [fila[2] for fila in estadisticas]
    errores = [fila[3] for fila in estadisticas]
    barras = eje.bar(nombres, medias, yerr=errores, capsize=6, color="#2a6f97")
    eje.bar_label(barras, fmt="%.1f", padding=4)
    eje.set_ylabel("Puntaje promedio por partida")
    eje.set_title("Puntaje promedio por estrategia (IC 95%)")
    _guardar(figura, ruta)



def _panel_probabilidad(eje, filas):
    """Probabilidad de victoria de J1 con su IC 95%, recortado a [0, 1]."""
    tamanos = [f["partidas"] for f in filas]
    valores = [f["prob_victoria_j1"] for f in filas]
    errores = [f["ic95_prob_j1"] for f in filas]
    recortados = [
        [min(e, p) for p, e in zip(valores, errores)],
        [min(e, 1 - p) for p, e in zip(valores, errores)],
    ]
    eje.errorbar(
        tamanos, valores, yerr=recortados, marker="o", capsize=4,
        color=COLORES[0], label="P(gana J1) ± IC 95%",
    )
    eje.axhline(valores[-1], color=COLORES[0], linestyle=":", linewidth=1)
    eje.set_ylabel("P(gana el jugador 1)")


def _panel_medias(eje, filas, estrategias):
    """Puntaje promedio de cada jugador con su IC 95%."""
    tamanos = [f["partidas"] for f in filas]
    for i, estrategia in enumerate(estrategias):
        medias = [f[f"media_j{i + 1}"] for f in filas]
        eje.errorbar(
            tamanos, medias, yerr=[f[f"ic95_media_j{i + 1}"] for f in filas],
            marker="o", capsize=4, color=COLORES[i],
            label=f"J{i + 1}: {estrategia.nombre}",
        )
        eje.axhline(medias[-1], color=COLORES[i], linestyle=":", linewidth=1)
    eje.set_ylabel("Puntaje promedio ± IC 95%")


def _etiqueta_menor(valor, _):
    """En escala log, solo rotula las marcas 2 y 5 de cada década."""
    return f"{valor:g}" if f"{valor:.0e}"[0] in "25" else ""


def _panel_margen(eje, filas, estrategias):
    """Margen de error del promedio frente a una curva c/√N.

    La constante c se ajusta con el N más grande; si los puntos siguen la
    línea punteada, el margen baja en proporción a 1/√N.
    """
    tamanos = [f["partidas"] for f in filas]
    for i, estrategia in enumerate(estrategias):
        errores = [f[f"ic95_media_j{i + 1}"] for f in filas]
        constante = errores[-1] * sqrt(tamanos[-1])
        eje.plot(
            tamanos, errores, marker="o", color=COLORES[i],
            label=f"J{i + 1}: {estrategia.nombre}",
        )
        eje.plot(
            tamanos, [constante / sqrt(n) for n in tamanos], linestyle="--",
            color=COLORES[i], linewidth=1, label=f"J{i + 1}: referencia c/√N",
        )
    eje.set_yscale("log")
    eje.yaxis.set_major_formatter(FuncFormatter(lambda valor, _: f"{valor:g}"))
    eje.yaxis.set_minor_formatter(FuncFormatter(_etiqueta_menor))
    eje.set_ylabel("Margen de error del promedio (puntos)")


def graficar_iteraciones(iteraciones, ruta):
    """Ley de los grandes números: las estimaciones se estabilizan al crecer N.

    Por fila, un enfrentamiento. Columnas: probabilidad de victoria de J1,
    puntaje promedio de cada jugador y margen de error del puntaje promedio.
    """
    figura, ejes = _nueva_figura(len(iteraciones), 3, 15, 4 * len(iteraciones))
    for fila_ejes, iteracion in zip(ejes, iteraciones.values()):
        _panel_probabilidad(fila_ejes[0], iteracion["filas"])
        _panel_medias(fila_ejes[1], iteracion["filas"], iteracion["estrategias"])
        _panel_margen(fila_ejes[2], iteracion["filas"], iteracion["estrategias"])
        for eje in fila_ejes:
            eje.set_xscale("log")
            eje.set_xlabel("Partidas simuladas N (escala log)")
            eje.set_title(iteracion["titulo"])
            eje.legend(fontsize=8)
    _guardar(figura, ruta)
