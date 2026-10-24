"""Método de Montecarlo: repetir muchas partidas y analizar los resultados."""

from math import sqrt
from statistics import mean, stdev

from yahtzee.dados import crear_generador
from yahtzee.partida import jugar_partida

Z_95 = 1.96


def simular(estrategias, partidas, semilla=None):
    """Juega `partidas` partidas y devuelve el resultado de cada una."""
    rng = crear_generador(semilla)
    return [jugar_partida(estrategias, rng) for _ in range(partidas)]


def _desviacion(valores):
    """Desviación estándar muestral (0 si hay menos de dos datos)."""
    return stdev(valores) if len(valores) > 1 else 0.0


def _resumir_jugador(resultados, indice, nombre):
    """Estadísticas de un jugador a lo largo de todas las partidas."""
    n = len(resultados)
    puntajes = [r.puntajes[indice] for r in resultados]
    victorias = sum(1 for r in resultados if r.ganador() == indice)
    desviacion = _desviacion(puntajes)
    return {
        "nombre": nombre,
        "victorias": victorias,
        "prob_victoria": victorias / n,
        "media": mean(puntajes),
        "desviacion": desviacion,
        "ic95_media": Z_95 * desviacion / sqrt(n),
        "minimo": min(puntajes),
        "maximo": max(puntajes),
        "prob_bono_superior": sum(r.bonos[indice] for r in resultados) / n,
        "yahtzees_por_partida": sum(r.yahtzees[indice] for r in resultados) / n,
    }


def resumir(resultados, estrategias):
    """Tabla de estadísticas: una entrada por jugador y los empates."""
    n = len(resultados)
    return {
        "partidas": n,
        "empates": sum(1 for r in resultados if r.ganador() is None),
        "jugadores": [
            _resumir_jugador(resultados, i, estrategia.nombre)
            for i, estrategia in enumerate(estrategias)
        ],
    }


def ic95_proporcion(proporcion, n):
    """Margen de error al 95% de una proporción estimada con n partidas."""
    return Z_95 * sqrt(proporcion * (1 - proporcion) / n)


def analisis_iteraciones(resultados, estrategias, tamanos):
    """Estadísticas usando solo las primeras n partidas, para cada n de `tamanos`.

    Con la misma semilla, las primeras n partidas de una corrida larga son
    exactamente las que daría una corrida de n partidas. Así se ve cómo
    cambian las estimaciones al crecer N sin repetir la simulación.
    """
    filas = []
    for n in sorted(tamanos):
        if not 0 < n <= len(resultados):
            raise ValueError(f"No hay {n} partidas en los resultados")
        resumen = resumir(resultados[:n], estrategias)
        uno, dos = resumen["jugadores"]
        filas.append(
            {
                "partidas": n,
                "prob_victoria_j1": uno["prob_victoria"],
                "ic95_prob_j1": ic95_proporcion(uno["prob_victoria"], n),
                "media_j1": uno["media"],
                "desviacion_j1": uno["desviacion"],
                "ic95_media_j1": uno["ic95_media"],
                "media_j2": dos["media"],
                "desviacion_j2": dos["desviacion"],
                "ic95_media_j2": dos["ic95_media"],
            }
        )
    return filas


def convergencia(resultados, jugador, cortes):
    """Probabilidad de victoria acumulada en cada tamaño de muestra de `cortes`.

    Sirve para ver cómo la estimación se estabiliza al crecer N.
    """
    victorias = 0
    curva = []
    pendientes = sorted(cortes)
    for n, resultado in enumerate(resultados, start=1):
        victorias += resultado.ganador() == jugador
        if pendientes and n == pendientes[0]:
            curva.append((n, victorias / n))
            pendientes.pop(0)
    return curva
