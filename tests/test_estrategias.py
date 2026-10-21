"""Pruebas de las estrategias."""

from yahtzee.dados import crear_generador
from yahtzee.estrategias import Aleatoria, Montecarlo, Voraz
from yahtzee.planilla import Planilla


def test_voraz_conserva_la_cara_mas_repetida():
    """Con tres treses, conserva los treses."""
    conservados = Voraz().elegir_conservados(
        [3, 3, 3, 5, 6], 2, Planilla(), crear_generador(1)
    )
    assert conservados == [3, 3, 3]


def test_voraz_en_empate_prefiere_la_cara_mas_alta():
    """Con dos parejas, se queda con la de números más altos."""
    conservados = Voraz().elegir_conservados(
        [2, 2, 5, 5, 6], 2, Planilla(), crear_generador(1)
    )
    assert conservados == [5, 5]


def test_voraz_anota_donde_mas_puntos_gana():
    """Con cinco dados iguales, anota el Yahtzee."""
    categoria = Voraz().elegir_categoria(
        [4, 4, 4, 4, 4], Planilla(), crear_generador(1)
    )
    assert categoria == "yahtzee"


def test_aleatoria_anota_en_casilla_permitida():
    """La casilla elegida siempre está entre las opciones."""
    planilla = Planilla()
    dados = [1, 2, 3, 4, 6]
    categoria = Aleatoria().elegir_categoria(dados, planilla, crear_generador(2))
    assert categoria in planilla.opciones(dados)


def test_montecarlo_se_planta_con_escalera_grande():
    """Con una escalera grande hecha y la casilla libre, no relanza."""
    estrategia = Montecarlo(simulaciones=100)
    conservados = estrategia.elegir_conservados(
        [1, 2, 3, 4, 5], 2, Planilla(), crear_generador(1)
    )
    assert conservados == [1, 2, 3, 4, 5]


def test_montecarlo_no_relanza_todo_en_el_ultimo_tiro():
    """Con cuatro seises y un solo tiro, conserva los seises."""
    estrategia = Montecarlo(simulaciones=100)
    conservados = estrategia.elegir_conservados(
        [2, 6, 6, 6, 6], 1, Planilla(), crear_generador(1)
    )
    assert conservados == [6, 6, 6, 6]
