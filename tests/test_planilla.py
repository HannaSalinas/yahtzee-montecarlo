"""Pruebas de la planilla de un jugador."""

import pytest

from yahtzee.planilla import Planilla


def test_anotar_suma_al_total():
    """Anotar una casilla suma sus puntos."""
    planilla = Planilla()
    assert planilla.anotar("chance", [1, 2, 3, 4, 6]) == 16
    assert planilla.total() == 16
    assert "chance" not in planilla.disponibles()


def test_no_se_puede_repetir_casilla():
    """Cada casilla se usa una sola vez."""
    planilla = Planilla()
    planilla.anotar("chance", [1, 2, 3, 4, 6])
    with pytest.raises(ValueError):
        planilla.anotar("chance", [1, 1, 1, 1, 1])


def test_bono_superior_al_llegar_a_63():
    """Tres dados de cada número dan exactamente 63 y el bono de 35."""
    planilla = Planilla()
    categorias = ["unos", "doses", "treses", "cuatros", "cincos", "seises"]
    for cara, categoria in enumerate(categorias, start=1):
        otros = [d for d in range(1, 7) if d != cara][:2]
        planilla.anotar(categoria, [cara] * 3 + otros)
    assert planilla.subtotal_superior() == 63
    assert planilla.total() == 63 + 35


def test_sin_bono_si_no_llega():
    """Con menos de 63 no hay bono."""
    planilla = Planilla()
    planilla.anotar("unos", [1, 1, 1, 2, 3])
    assert planilla.total() == 3


def test_primer_yahtzee_no_da_bono():
    """El primer Yahtzee solo vale 50."""
    planilla = Planilla()
    planilla.anotar("yahtzee", [4, 4, 4, 4, 4])
    assert planilla.total() == 50
    assert planilla.bonos_yahtzee == 0


def test_segundo_yahtzee_da_bono_y_obliga_casilla_superior():
    """El segundo Yahtzee suma 100 y debe ir en la superior de su número."""
    planilla = Planilla()
    planilla.anotar("yahtzee", [4, 4, 4, 4, 4])
    assert list(planilla.opciones([2, 2, 2, 2, 2])) == ["doses"]
    planilla.anotar("doses", [2, 2, 2, 2, 2])
    assert planilla.bonos_yahtzee == 100
    assert planilla.total() == 50 + 10 + 100


def test_comodin_si_la_superior_esta_ocupada():
    """Con la superior usada, el Yahtzee extra puede ir en las inferiores."""
    planilla = Planilla()
    planilla.anotar("yahtzee", [6, 6, 6, 6, 6])
    planilla.anotar("seises", [6, 6, 1, 2, 3])
    opciones = planilla.opciones([6, 6, 6, 6, 6])
    assert "unos" not in opciones
    assert opciones["full_house"] == 25
    assert opciones["escalera_grande"] == 40
    assert opciones["tres_iguales"] == 30


def test_yahtzee_en_cero_no_da_bono():
    """Si la casilla Yahtzee quedó en 0, un Yahtzee nuevo no suma 100."""
    planilla = Planilla()
    planilla.anotar("yahtzee", [1, 2, 3, 4, 5])
    planilla.anotar("cincos", [5, 5, 5, 5, 5])
    assert planilla.bonos_yahtzee == 0


def test_planilla_completa():
    """Tras anotar las 13 casillas la planilla queda completa."""
    planilla = Planilla()
    for categoria in list(planilla.disponibles()):
        planilla.anotar(categoria, [1, 2, 3, 4, 6])
    assert planilla.completa()
    assert planilla.disponibles() == []
