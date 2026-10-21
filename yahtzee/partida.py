"""Una partida completa de Yahtzee entre dos jugadores."""

from typing import NamedTuple

from yahtzee.planilla import Planilla
from yahtzee.puntuacion import CATEGORIAS, UMBRAL_BONO_SUPERIOR
from yahtzee.turno import jugar_turno

RONDAS = len(CATEGORIAS)


class ResultadoPartida(NamedTuple):
    """Resumen de una partida, listo para acumular estadísticas."""

    puntajes: tuple
    yahtzees: tuple
    bonos: tuple

    def ganador(self):
        """Índice del jugador ganador (0 o 1), o None si hay empate."""
        if self.puntajes[0] == self.puntajes[1]:
            return None
        return 0 if self.puntajes[0] > self.puntajes[1] else 1


def jugar_partida(estrategias, rng):
    """Juega 13 rondas; en cada una juega primero el jugador 1 y luego el 2.

    En Yahtzee los jugadores no interactúan: lo que saca uno no afecta al
    otro. Por eso el orden de turno no cambia las probabilidades.
    """
    planillas = [Planilla() for _ in estrategias]
    yahtzees = [0] * len(estrategias)
    for _ in range(RONDAS):
        for i, estrategia in enumerate(estrategias):
            turno = jugar_turno(estrategia, planillas[i], rng)
            if len(set(turno.dados)) == 1:
                yahtzees[i] += 1
    return ResultadoPartida(
        puntajes=tuple(p.total() for p in planillas),
        yahtzees=tuple(yahtzees),
        bonos=tuple(p.subtotal_superior() >= UMBRAL_BONO_SUPERIOR for p in planillas),
    )
