"""Reglas de puntuación del Yahtzee clásico.

Todas las funciones son puras: reciben los dados y devuelven puntos,
sin guardar ningún estado. Eso permite probar cada regla por separado.
"""

from collections import Counter

CATEGORIAS_SUPERIORES = ("unos", "doses", "treses", "cuatros", "cincos", "seises")
CATEGORIAS_INFERIORES = (
    "tres_iguales",
    "cuatro_iguales",
    "full_house",
    "escalera_pequena",
    "escalera_grande",
    "yahtzee",
    "chance",
)
CATEGORIAS = CATEGORIAS_SUPERIORES + CATEGORIAS_INFERIORES

UMBRAL_BONO_SUPERIOR = 63
BONO_SUPERIOR = 35
PUNTOS_FULL_HOUSE = 25
PUNTOS_ESCALERA_PEQUENA = 30
PUNTOS_ESCALERA_GRANDE = 40
PUNTOS_YAHTZEE = 50


def validar_dados(dados):
    """Comprueba que haya cinco dados y que cada uno esté entre 1 y 6."""
    if len(dados) != 5 or any(cara not in range(1, 7) for cara in dados):
        raise ValueError(f"Dados inválidos: {dados}")


def _racha_mas_larga(dados):
    """Longitud de la secuencia consecutiva más larga, ignorando repetidos."""
    racha = mejor = 0
    anterior = None
    for cara in sorted(set(dados)):
        if anterior is not None and cara == anterior + 1:
            racha += 1
        else:
            racha = 1
        mejor = max(mejor, racha)
        anterior = cara
    return mejor


def _tres_iguales(dados):
    """Suma de todos los dados si hay al menos tres caras iguales."""
    return sum(dados) if max(Counter(dados).values()) >= 3 else 0


def _cuatro_iguales(dados):
    """Suma de todos los dados si hay al menos cuatro caras iguales."""
    return sum(dados) if max(Counter(dados).values()) >= 4 else 0


def _full_house(dados):
    """25 puntos si hay un trío y una pareja de caras distintas."""
    es_full = sorted(Counter(dados).values()) == [2, 3]
    return PUNTOS_FULL_HOUSE if es_full else 0


def _escalera_pequena(dados):
    """30 puntos si hay cuatro números consecutivos."""
    return PUNTOS_ESCALERA_PEQUENA if _racha_mas_larga(dados) >= 4 else 0


def _escalera_grande(dados):
    """40 puntos si hay cinco números consecutivos."""
    return PUNTOS_ESCALERA_GRANDE if _racha_mas_larga(dados) == 5 else 0


def _yahtzee(dados):
    """50 puntos si los cinco dados son iguales."""
    return PUNTOS_YAHTZEE if len(set(dados)) == 1 else 0


def _chance(dados):
    """Suma de los cinco dados, sin condiciones."""
    return sum(dados)


_REGLAS_INFERIORES = {
    "tres_iguales": _tres_iguales,
    "cuatro_iguales": _cuatro_iguales,
    "full_house": _full_house,
    "escalera_pequena": _escalera_pequena,
    "escalera_grande": _escalera_grande,
    "yahtzee": _yahtzee,
    "chance": _chance,
}


def puntuar(categoria, dados):
    """Puntos que daría anotar `dados` en `categoria`."""
    validar_dados(dados)
    if categoria in CATEGORIAS_SUPERIORES:
        cara = CATEGORIAS_SUPERIORES.index(categoria) + 1
        return cara * dados.count(cara)
    if categoria in _REGLAS_INFERIORES:
        return _REGLAS_INFERIORES[categoria](dados)
    raise ValueError(f"Categoría desconocida: {categoria}")


def puntos_posibles(dados, disponibles):
    """Diccionario {categoría: puntos} solo para las categorías libres."""
    return {categoria: puntuar(categoria, dados) for categoria in disponibles}


def bono_superior(puntos_superiores):
    """35 puntos si la parte superior suma 63 o más."""
    return BONO_SUPERIOR if puntos_superiores >= UMBRAL_BONO_SUPERIOR else 0
