"""Un turno de Yahtzee: hasta tres tiros y una anotación."""

from collections import Counter
from typing import NamedTuple

from yahtzee.dados import CANTIDAD_DADOS, completar, lanzar

TIROS_POR_TURNO = 3


class ResultadoTurno(NamedTuple):
    """Lo que ocurrió en un turno, para poder analizarlo después."""

    dados: list
    tiros: int
    categoria: str
    puntos: int


def _validar_conservados(conservados, dados):
    """Solo se pueden conservar dados que realmente salieron."""
    if Counter(conservados) - Counter(dados):
        raise ValueError(f"No se puede conservar {conservados} de {dados}")


def jugar_turno(estrategia, planilla, rng):
    """Juega un turno completo y anota el resultado en la planilla."""
    dados = lanzar(CANTIDAD_DADOS, rng)
    tiros = 1
    for tiros_restantes in range(TIROS_POR_TURNO - 1, 0, -1):
        conservados = estrategia.elegir_conservados(
            dados, tiros_restantes, planilla, rng
        )
        _validar_conservados(conservados, dados)
        if len(conservados) == CANTIDAD_DADOS:
            break
        dados = completar(conservados, rng)
        tiros += 1
    categoria = estrategia.elegir_categoria(dados, planilla, rng)
    puntos = planilla.anotar(categoria, dados)
    return ResultadoTurno(dados, tiros, categoria, puntos)
