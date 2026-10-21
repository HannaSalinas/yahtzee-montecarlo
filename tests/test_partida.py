"""Pruebas de la partida."""

from yahtzee.dados import crear_generador
from yahtzee.estrategias import Aleatoria
from yahtzee.partida import ResultadoPartida, jugar_partida


def test_ganador_del_jugador_uno():
    """Gana quien tiene más puntos."""
    assert ResultadoPartida((200, 150), (0, 0), (False, False)).ganador() == 0


def test_ganador_del_jugador_dos():
    """También puede ganar el segundo."""
    assert ResultadoPartida((100, 150), (0, 0), (False, False)).ganador() == 1


def test_empate():
    """Con los mismos puntos no gana nadie."""
    assert ResultadoPartida((120, 120), (0, 0), (False, False)).ganador() is None


def test_partida_devuelve_datos_de_dos_jugadores():
    """Cada resultado trae puntaje, Yahtzees y bono de ambos."""
    resultado = jugar_partida((Aleatoria(), Aleatoria()), crear_generador(1))
    assert len(resultado.puntajes) == 2
    assert all(puntos >= 0 for puntos in resultado.puntajes)
    assert all(cantidad >= 0 for cantidad in resultado.yahtzees)
    assert len(resultado.bonos) == 2


def test_misma_semilla_misma_partida():
    """La partida es repetible con la misma semilla."""
    una = jugar_partida((Aleatoria(), Aleatoria()), crear_generador(11))
    otra = jugar_partida((Aleatoria(), Aleatoria()), crear_generador(11))
    assert una == otra
