"""Planilla de un jugador: casillas anotadas, bonos y total."""

from yahtzee.puntuacion import (
    CATEGORIAS,
    CATEGORIAS_INFERIORES,
    CATEGORIAS_SUPERIORES,
    PUNTOS_ESCALERA_GRANDE,
    PUNTOS_ESCALERA_PEQUENA,
    PUNTOS_FULL_HOUSE,
    PUNTOS_YAHTZEE,
    bono_superior,
    puntuar,
    validar_dados,
)

BONO_YAHTZEE_EXTRA = 100

# Con la regla del comodín, estas casillas dan su puntaje fijo.
_PUNTOS_COMODIN = {
    "full_house": PUNTOS_FULL_HOUSE,
    "escalera_pequena": PUNTOS_ESCALERA_PEQUENA,
    "escalera_grande": PUNTOS_ESCALERA_GRANDE,
}


def _es_yahtzee(dados):
    """True si los cinco dados son iguales."""
    return len(set(dados)) == 1


class Planilla:
    """Casillas de un jugador y reglas para anotar en ellas."""

    def __init__(self):
        self.puntos = {}
        self.bonos_yahtzee = 0

    def disponibles(self):
        """Categorías que todavía no se han usado."""
        return [c for c in CATEGORIAS if c not in self.puntos]

    def completa(self):
        """True cuando las 13 casillas ya están anotadas."""
        return len(self.puntos) == len(CATEGORIAS)

    def opciones(self, dados):
        """Dónde se puede anotar `dados` y cuántos puntos daría cada opción.

        Normalmente son todas las casillas libres. Si sale un Yahtzee y la
        casilla Yahtzee ya está usada, rige la regla del comodín: primero
        la casilla superior de ese número, luego las inferiores libres y,
        si no queda ninguna, cualquier superior libre.
        """
        validar_dados(dados)
        libres = self.disponibles()
        if not (_es_yahtzee(dados) and "yahtzee" in self.puntos):
            return {c: puntuar(c, dados) for c in libres}

        superior = CATEGORIAS_SUPERIORES[dados[0] - 1]
        if superior in libres:
            return {superior: puntuar(superior, dados)}
        inferiores = [c for c in libres if c in CATEGORIAS_INFERIORES]
        permitidas = inferiores or libres
        return {
            c: _PUNTOS_COMODIN.get(c, puntuar(c, dados)) for c in permitidas
        }

    def anotar(self, categoria, dados):
        """Anota `dados` en `categoria` y devuelve los puntos obtenidos."""
        permitidas = self.opciones(dados)
        if categoria not in permitidas:
            raise ValueError(f"No se puede anotar en '{categoria}'")
        if _es_yahtzee(dados) and self.puntos.get("yahtzee") == PUNTOS_YAHTZEE:
            self.bonos_yahtzee += BONO_YAHTZEE_EXTRA
        self.puntos[categoria] = permitidas[categoria]
        return permitidas[categoria]

    def subtotal_superior(self):
        """Suma de la parte superior (unos a seises)."""
        return sum(self.puntos.get(c, 0) for c in CATEGORIAS_SUPERIORES)

    def total(self):
        """Puntaje final: casillas + bono superior + bonos de Yahtzee."""
        return (
            sum(self.puntos.values())
            + bono_superior(self.subtotal_superior())
            + self.bonos_yahtzee
        )
