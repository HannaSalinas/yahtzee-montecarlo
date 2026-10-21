"""Pruebas del turno."""

import pytest

from yahtzee.dados import crear_generador
from yahtzee.estrategias import Aleatoria
from yahtzee.planilla import Planilla
from yahtzee.turno import jugar_turno


class _ConservaTodo(Aleatoria):
    """Se planta desde el primer tiro."""

    def elegir_conservados(self, dados, tiros_restantes, planilla, rng):
        return list(dados)


class _RelanzaTodo(Aleatoria):
    """Nunca conserva nada."""

    def elegir_conservados(self, dados, tiros_restantes, planilla, rng):
        return []


class _Tramposa(Aleatoria):
    """Intenta conservar dados que no salieron."""

    def elegir_conservados(self, dados, tiros_restantes, planilla, rng):
        return [7]


def test_turno_que_se_planta_usa_un_tiro():
    """Si conserva los cinco dados, no hay más tiros."""
    resultado = jugar_turno(_ConservaTodo(), Planilla(), crear_generador(1))
    assert resultado.tiros == 1


def test_turno_que_relanza_usa_tres_tiros():
    """Sin conservar nada se gastan los tres tiros."""
    resultado = jugar_turno(_RelanzaTodo(), Planilla(), crear_generador(1))
    assert resultado.tiros == 3


def test_turno_anota_en_la_planilla():
    """Tras el turno la casilla queda usada y los puntos coinciden."""
    planilla = Planilla()
    resultado = jugar_turno(Aleatoria(), planilla, crear_generador(5))
    assert planilla.puntos[resultado.categoria] == resultado.puntos


def test_no_se_pueden_conservar_dados_inexistentes():
    """Conservar un dado que no salió es un error."""
    with pytest.raises(ValueError):
        jugar_turno(_Tramposa(), Planilla(), crear_generador(1))


def test_trece_turnos_llenan_la_planilla():
    """Una partida de un jugador son 13 turnos."""
    planilla = Planilla()
    rng = crear_generador(9)
    for _ in range(13):
        jugar_turno(Aleatoria(), planilla, rng)
    assert planilla.completa()
