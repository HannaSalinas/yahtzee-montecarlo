"""Estrategias de juego: cómo decide cada jugador.

Una estrategia toma dos decisiones:
  1. Qué dados conservar entre un tiro y el siguiente.
  2. En qué casilla anotar al terminar el turno.
"""

from collections import Counter
from itertools import combinations

from yahtzee.dados import completar


def _cara_mas_repetida(dados):
    """Cara que más se repite; si hay empate, la más alta."""
    conteo = Counter(dados)
    return max(conteo, key=lambda cara: (conteo[cara], cara))


def _conservar_repetidos(dados):
    """Se queda con todos los dados de la cara más repetida."""
    cara = _cara_mas_repetida(dados)
    return [d for d in dados if d == cara]


def _casilla_con_mas_puntos(planilla, dados):
    """Casilla permitida que más puntos da ahora mismo."""
    opciones = planilla.opciones(dados)
    return max(opciones, key=lambda categoria: opciones[categoria])


class Aleatoria:
    """Conserva cada dado con probabilidad 1/2 y anota en una casilla al azar."""

    nombre = "Aleatoria"

    def elegir_conservados(self, dados, tiros_restantes, planilla, rng):
        """Cada dado se conserva o no según una moneda."""
        del tiros_restantes, planilla
        return [d for d in dados if rng.random() < 0.5]

    def elegir_categoria(self, dados, planilla, rng):
        """Cualquier casilla permitida, con igual probabilidad."""
        return rng.choice(list(planilla.opciones(dados)))


class Voraz:
    """Conserva la cara más repetida y anota donde más puntos obtiene."""

    nombre = "Voraz"

    def elegir_conservados(self, dados, tiros_restantes, planilla, rng):
        """Se queda con los dados de la cara más repetida."""
        del tiros_restantes, planilla, rng
        return _conservar_repetidos(dados)

    def elegir_categoria(self, dados, planilla, rng):
        """La casilla que más puntos da en este momento."""
        del rng
        return _casilla_con_mas_puntos(planilla, dados)


class Montecarlo:
    """Decide qué conservar simulando lo que podría pasar.

    Para cada forma posible de conservar dados, simula varios finales del
    turno y se queda con la opción de mayor puntaje promedio.
    """

    nombre = "Montecarlo"

    def __init__(self, simulaciones=30):
        self.simulaciones = simulaciones

    def elegir_conservados(self, dados, tiros_restantes, planilla, rng):
        """Elige el subconjunto de dados con mejor puntaje esperado."""
        mejor = []
        mejor_valor = -1.0
        for candidato in _subconjuntos(dados):
            valor = self._valor_esperado(candidato, tiros_restantes, planilla, rng)
            if valor > mejor_valor:
                mejor, mejor_valor = list(candidato), valor
        return mejor

    def elegir_categoria(self, dados, planilla, rng):
        """La casilla que más puntos da en este momento."""
        del rng
        return _casilla_con_mas_puntos(planilla, dados)

    def _valor_esperado(self, candidato, tiros_restantes, planilla, rng):
        """Puntaje promedio de `simulaciones` finales posibles del turno."""
        total = 0
        for _ in range(self.simulaciones):
            mano = completar(candidato, rng)
            for _ in range(tiros_restantes - 1):
                mano = completar(_conservar_repetidos(mano), rng)
            total += max(planilla.opciones(mano).values())
        return total / self.simulaciones


def _subconjuntos(dados):
    """Todas las formas distintas de conservar dados, desde ninguno hasta todos."""
    distintos = set()
    for cantidad in range(len(dados) + 1):
        for combinacion in combinations(dados, cantidad):
            distintos.add(tuple(sorted(combinacion)))
    return sorted(distintos)
