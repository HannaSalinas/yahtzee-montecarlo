"""Pruebas de la simulación de Montecarlo."""

from yahtzee.estrategias import Aleatoria, Voraz
from yahtzee.partida import ResultadoPartida
from yahtzee.simulacion import convergencia, resumir, simular


def _sintetico():
    """Tres partidas inventadas: gana el 1, gana el 2 y un empate."""
    return [
        ResultadoPartida((200, 100), (1, 0), (True, False)),
        ResultadoPartida((100, 150), (0, 2), (False, False)),
        ResultadoPartida((90, 90), (0, 0), (False, True)),
    ]


def test_simular_juega_las_partidas_pedidas():
    """Se obtiene un resultado por partida."""
    assert len(simular((Aleatoria(), Aleatoria()), 25, semilla=1)) == 25


def test_simular_es_repetible():
    """La misma semilla da exactamente los mismos resultados."""
    una = simular((Voraz(), Aleatoria()), 20, semilla=5)
    otra = simular((Voraz(), Aleatoria()), 20, semilla=5)
    assert una == otra


def test_resumir_con_datos_conocidos():
    """Las estadísticas coinciden con las cuentas hechas a mano."""
    resumen = resumir(_sintetico(), (Voraz(), Aleatoria()))
    primero, segundo = resumen["jugadores"]
    assert resumen["partidas"] == 3
    assert resumen["empates"] == 1
    assert primero["victorias"] == 1
    assert segundo["victorias"] == 1
    assert primero["media"] == 130
    assert primero["maximo"] == 200
    assert primero["prob_bono_superior"] == 1 / 3
    assert segundo["yahtzees_por_partida"] == 2 / 3


def test_voraz_le_gana_a_aleatoria():
    """La estrategia pensada gana casi siempre."""
    resultados = simular((Voraz(), Aleatoria()), 300, semilla=2026)
    resumen = resumir(resultados, (Voraz(), Aleatoria()))
    assert resumen["jugadores"][0]["prob_victoria"] > 0.9


def test_control_voraz_contra_voraz_es_parejo():
    """Con la misma estrategia, ninguna posición tiene ventaja."""
    resultados = simular((Voraz(), Voraz()), 1000, semilla=7)
    resumen = resumir(resultados, (Voraz(), Voraz()))
    assert 0.40 < resumen["jugadores"][0]["prob_victoria"] < 0.60


def test_convergencia_termina_en_la_probabilidad_final():
    """El último punto de la curva es la probabilidad con todas las partidas."""
    curva = convergencia(_sintetico(), 0, [1, 2, 3])
    assert curva == [(1, 1.0), (2, 0.5), (3, 1 / 3)]
