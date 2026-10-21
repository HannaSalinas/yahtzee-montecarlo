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
