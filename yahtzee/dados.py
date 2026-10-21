"""Lanzamiento de dados.

Cada dado sigue una distribución uniforme discreta: las caras 1 a 6
tienen probabilidad 1/6. Esa es la base del método de Montecarlo aquí.
"""

import random

CARAS = 6
CANTIDAD_DADOS = 5


def lanzar(cantidad, rng):
    """Lanza `cantidad` dados y devuelve las caras ordenadas."""
    return sorted(rng.randint(1, CARAS) for _ in range(cantidad))


def completar(conservados, rng):
    """Relanza los dados que faltan para volver a tener cinco.

    `conservados` son las caras que el jugador decidió apartar.
    Los demás dados se lanzan de nuevo.
    """
    faltantes = CANTIDAD_DADOS - len(conservados)
    return sorted(list(conservados) + lanzar(faltantes, rng))


def crear_generador(semilla=None):
    """Generador propio, para repetir una simulación con la misma semilla."""
    return random.Random(semilla)
