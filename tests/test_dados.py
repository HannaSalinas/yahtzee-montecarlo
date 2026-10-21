"""Pruebas del lanzamiento de dados."""

from collections import Counter

from yahtzee.dados import completar, crear_generador, lanzar


def test_lanzar_devuelve_cantidad_y_caras_validas():
    """Se lanzan los dados pedidos y todos caen entre 1 y 6."""
    dados = lanzar(5, crear_generador(1))
    assert len(dados) == 5
    assert all(1 <= cara <= 6 for cara in dados)


def test_misma_semilla_mismos_dados():
    """La semilla hace la simulación repetible."""
    assert lanzar(5, crear_generador(7)) == lanzar(5, crear_generador(7))


def test_completar_conserva_los_apartados():
    """Los dados apartados siguen en la mano y vuelve a haber cinco."""
    mano = completar([6, 6], crear_generador(3))
    assert len(mano) == 5
    assert mano.count(6) >= 2


def test_completar_sin_faltantes_no_cambia_nada():
    """Si se conservan los cinco, no se lanza nada."""
    assert completar([1, 2, 3, 4, 5], crear_generador(3)) == [1, 2, 3, 4, 5]


def test_distribucion_uniforme():
    """Con muchos lanzamientos cada cara se acerca a 1/6."""
    conteo = Counter(lanzar(60000, crear_generador(42)))
    for cara in range(1, 7):
        assert abs(conteo[cara] / 60000 - 1 / 6) < 0.01
