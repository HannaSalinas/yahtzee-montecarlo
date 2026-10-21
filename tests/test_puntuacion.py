"""Pruebas de las reglas de puntuación."""

import pytest

from yahtzee.puntuacion import (
    CATEGORIAS,
    bono_superior,
    puntos_posibles,
    puntuar,
)


@pytest.mark.parametrize(
    "categoria, dados, esperado",
    [
        ("unos", [1, 1, 3, 4, 1], 3),
        ("seises", [6, 6, 2, 3, 4], 12),
        ("cincos", [1, 2, 3, 4, 6], 0),
        ("tres_iguales", [3, 3, 3, 4, 5], 18),
        ("tres_iguales", [3, 3, 4, 4, 5], 0),
        ("tres_iguales", [2, 2, 2, 2, 2], 10),
        ("cuatro_iguales", [4, 4, 4, 4, 1], 17),
        ("cuatro_iguales", [4, 4, 4, 1, 1], 0),
        ("full_house", [2, 2, 5, 5, 5], 25),
        ("full_house", [2, 2, 2, 2, 5], 0),
        ("full_house", [3, 3, 3, 3, 3], 0),
        ("escalera_pequena", [1, 2, 3, 4, 6], 30),
        ("escalera_pequena", [2, 3, 4, 5, 5], 30),
        ("escalera_pequena", [1, 2, 4, 5, 6], 0),
        ("escalera_grande", [1, 2, 3, 4, 5], 40),
        ("escalera_grande", [2, 3, 4, 5, 6], 40),
        ("escalera_grande", [1, 2, 3, 4, 6], 0),
        ("yahtzee", [6, 6, 6, 6, 6], 50),
        ("yahtzee", [6, 6, 6, 6, 5], 0),
        ("chance", [1, 2, 3, 4, 6], 16),
    ],
)
def test_puntuar(categoria, dados, esperado):
    """Cada categoría puntúa lo que dicen las reglas."""
    assert puntuar(categoria, dados) == esperado


def test_bono_superior():
    """El bono aparece justo desde 63 puntos."""
    assert bono_superior(62) == 0
    assert bono_superior(63) == 35


def test_puntos_posibles_solo_libres():
    """Solo se calculan las categorías disponibles."""
    resultado = puntos_posibles([1, 1, 1, 1, 1], ["unos", "yahtzee"])
    assert resultado == {"unos": 5, "yahtzee": 50}


def test_hay_trece_categorias():
    """El juego clásico tiene 13 casillas."""
    assert len(CATEGORIAS) == 13


def test_dados_invalidos():
    """Cantidad o valores fuera de rango lanzan error."""
    with pytest.raises(ValueError):
        puntuar("chance", [1, 2, 3])
    with pytest.raises(ValueError):
        puntuar("chance", [1, 2, 3, 4, 7])
    with pytest.raises(ValueError):
        puntuar("inventada", [1, 2, 3, 4, 5])
