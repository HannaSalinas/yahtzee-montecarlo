"""Gráficas de los resultados de la simulación."""

from math import sqrt

import matplotlib.pyplot as plt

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
