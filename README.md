# Yahtzee con el método de Montecarlo

Simulación del Yahtzee clásico entre dos jugadores, escrita en Python. El proyecto responde a la Actividad didáctica 2-M1 (módulo 1) de Simulación en IU Digital de Antioquia: aplicar el método de Montecarlo a un juego de dados, ejecutarlo y analizar los resultados aleatorios que produce.

**Autora:** Hanna Jineth Contreras Salinas

## Qué hace

- Juega partidas completas de Yahtzee entre dos jugadores: 13 rondas, cinco dados y hasta tres lanzamientos por turno.
- Cada jugador sigue una estrategia automática: aleatoria, voraz o Montecarlo.
- Repite miles de partidas y calcula probabilidad de ganar, puntaje promedio con intervalo de confianza, frecuencia del bono superior y de los Yahtzees.
- Comprueba con una prueba chi-cuadrado que el dado simulado es uniforme.
- Guarda tablas, gráficas y un reporte de texto en la carpeta `resultados/`.

## Estructura del repositorio

```
yahtzee-montecarlo/
├── yahtzee/
│   ├── puntuacion.py     # reglas de puntuación de las 13 casillas
│   ├── dados.py          # lanzamiento de dados (distribución uniforme)
│   ├── planilla.py       # hoja de anotación: casillas, bonos, comodín
│   ├── estrategias.py    # jugadores: Aleatoria, Voraz y Montecarlo
│   ├── turno.py          # un turno: hasta tres tiros y una anotación
│   ├── partida.py        # partida completa entre dos jugadores
│   ├── simulacion.py     # método de Montecarlo: N partidas y estadísticas
│   ├── graficas.py       # gráficas con matplotlib
│   └── experimentos.py   # los enfrentamientos oficiales y el reporte
├── tests/                # 63 pruebas automáticas (pytest)
├── resultados/           # tablas, gráficas y reporte de la corrida oficial
├── requirements.txt
└── README.md
```

## Instalación

Requiere Python 3.12 (probado con 3.12.3).

```bash
git clone https://github.com/HannaSalinas/yahtzee-montecarlo.git
cd yahtzee-montecarlo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

Correr los cuatro enfrentamientos oficiales (tarda unos 5 a 10 minutos, casi todo en las partidas de Montecarlo):

```bash
python -m yahtzee.experimentos
```

Opciones:

| Opción | Qué hace | Valor por defecto |
|---|---|---|
| `--partidas` | partidas de los enfrentamientos rápidos | 10000 |
| `--partidas-montecarlo` | partidas de los enfrentamientos con Montecarlo | 500 |
| `--semilla` | semilla del generador aleatorio | 2026 |
| `--salida` | carpeta donde se guardan los resultados | `resultados` |

Versión rápida para comprobar que todo funciona:

```bash
python -m yahtzee.experimentos --partidas 2000 --partidas-montecarlo 100 --salida prueba_rapida
```

Usarlo como librería:

```python
from yahtzee.estrategias import Aleatoria, Voraz
from yahtzee.simulacion import resumir, simular

jugadores = (Voraz(), Aleatoria())
resultados = simular(jugadores, partidas=1000, semilla=2026)
print(resumir(resultados, jugadores))
```

Pruebas y calidad del código:

```bash
python -m pytest -q
python -m pylint yahtzee tests
```

## Reglas implementadas

Se sigue el Yahtzee clásico, con las reglas de [Solitaired](https://solitaired.com/yahtzee):

- **Parte superior:** unos, doses, treses, cuatros, cincos y seises suman los dados de esa cara. Si el subtotal llega a 63, hay un bono de 35 puntos.
- **Parte inferior:** tres iguales y cuatro iguales (suman todos los dados), full house (25), escalera pequeña (30), escalera grande (40), Yahtzee (50) y chance (suma de los dados).
- **Yahtzee extra:** si la casilla Yahtzee ya tiene 50 y sale otro, se suman 100 puntos de bono. Si esa casilla quedó en 0, no hay bono.
- **Regla del comodín:** con un Yahtzee extra la anotación es obligatoria. Primero va a la casilla superior de ese número; si está ocupada, a cualquier casilla inferior libre (full house, escalera pequeña y escalera grande valen su puntaje completo); y si no queda ninguna, a cualquier casilla superior libre.

## Metodología

### Distribución de probabilidad

Cada dado sigue una distribución uniforme discreta sobre {1, ..., 6}: cada cara tiene probabilidad 1/6 y los lanzamientos son independientes. Se implementa con `random.Random(semilla).randint(1, 6)`. Usar un generador propio por simulación permite repetir exactamente cualquier resultado con la misma semilla.

### Estrategias

Cada jugador toma dos decisiones: qué dados conservar entre un tiro y el siguiente, y en qué casilla anotar al final del turno.

| Estrategia | Qué dados conserva | Dónde anota |
|---|---|---|
| Aleatoria | cada dado con probabilidad 1/2 | casilla permitida al azar |
| Voraz | la cara más repetida (en empate, la más alta) | la casilla que más puntos da |
| Montecarlo | el subconjunto con mejor puntaje esperado, estimado simulando | la casilla que más puntos da |

Voraz y Montecarlo anotan con el mismo criterio. Así, lo único que cambia entre ellas es cómo deciden qué dados conservar, y cualquier diferencia de resultados se puede atribuir a esa decisión.

La estrategia Montecarlo, para cada forma posible de conservar dados (máximo 32), simula 30 finales posibles del turno, completando los lanzamientos que faltan con la política voraz, y se queda con la opción de mayor puntaje promedio.

### Modelo de Markov

Dentro de un turno, el estado es `(dados conservados, lanzamientos restantes)`. El siguiente estado depende solo del actual y de la decisión tomada, no de cómo se llegó a él: los dados que se relanzan caen de forma independiente con probabilidad 1/6 por cara. Eso es la propiedad de Markov. A nivel de partida, el estado es `(casillas libres, subtotal superior, ronda)`.

Como cada jugador puede elegir qué hacer en cada estado, el proceso es un proceso de decisión de Markov. Al fijar una estrategia (una política), queda una cadena de Markov, y la simulación de Montecarlo permite estimar su comportamiento sin calcular a mano las probabilidades de transición.

### Cómo se aplica Montecarlo

1. Una partida es una realización del experimento aleatorio.
2. Se repite N veces con semillas controladas.
3. Se estiman probabilidades y promedios con las frecuencias observadas.
4. La precisión mejora con N: el margen de error al 95% es proporcional a 1/√N, por lo que reducirlo a la mitad exige cuatro veces más partidas.

Los dos jugadores no interactúan (lo que saca uno no afecta al otro), así que el orden de turno no cambia las probabilidades. Un enfrentamiento de control, Voraz contra Voraz, lo comprueba.

## Resultados

Corrida oficial con la semilla 2026 (reproducible con `python -m yahtzee.experimentos`). El jugador 1 es el de la izquierda.

| Enfrentamiento | Partidas | Gana J1 | Gana J2 | Puntaje promedio J1 | Puntaje promedio J2 |
|---|---|---|---|---|---|
| Voraz vs Voraz (control) | 10000 | 49,7% | 49,9% | 162,5 ± 1,4 | 163,2 ± 1,4 |
| Voraz vs Aleatoria | 10000 | 99,6% | 0,4% | 162,7 ± 1,4 | 46,0 ± 0,4 |
| Montecarlo vs Voraz | 500 | 71,8% | 28,2% | 191,1 ± 3,9 | 163,9 ± 6,0 |
| Montecarlo vs Aleatoria | 500 | 100% | 0% | 186,6 ± 3,8 | 45,6 ± 1,6 |

Los valores con ± son intervalos de confianza del 95%. Reuniendo todas las partidas de cada estrategia, el puntaje promedio es 46,0 ± 0,3 para Aleatoria, 162,8 ± 0,8 para Voraz y 188,9 ± 2,7 para Montecarlo.

Prueba de uniformidad del dado (60000 lanzamientos): chi-cuadrado = 9,57, menor que el valor crítico 11,07 (5 grados de libertad, nivel 0,05). No se rechaza que el dado sea uniforme.

![Convergencia de la probabilidad de victoria](resultados/convergencia_victoria.png)
![Distribución de puntajes](resultados/histogramas_puntajes.png)
![Puntaje promedio por estrategia](resultados/puntaje_promedio.png)

Los datos completos están en `resultados/resumen_enfrentamientos.csv` y `resultados/reporte.txt`.

### Hallazgos

- El enfrentamiento de control da casi 50/50, así que el código no favorece a ninguna posición.
- Montecarlo supera a Voraz en el 71,8% de las partidas, con un margen de error de unos ±4 puntos porcentuales: la ventaja es real, no suerte.
- Montecarlo hace menos Yahtzees por partida (entre 0,28 y 0,34) que Voraz (cerca de 0,6) y alcanza menos veces el bono superior, pero aun así gana por puntaje. Una explicación probable es que decide por puntos inmediatos y prefiere asegurar buenas manos antes que perseguir un Yahtzee.

## Limitaciones

- Ninguna estrategia valora el "futuro" de una casilla: todas anotan por puntos inmediatos, así que ninguna es una estrategia óptima.
- Montecarlo usa solo 30 simulaciones por decisión y se evalúa con 500 partidas, porque cada partida cuesta mucho más tiempo de cómputo que las de las otras estrategias.
- Los jugadores no reaccionan al marcador del rival.

## Referencias

- Reglas: [Solitaired, Yahtzee](https://solitaired.com/yahtzee).
- *Laboratorio Yahtzee Montecarlo*, material de clase compartido por el profesor Julián Andrés Loaiza López. Se usó como referencia para la idea de decidir qué dados conservar mediante simulación. Este proyecto se diferencia en que implementa las reglas completas (bono superior, Yahtzee extra y comodín), corrige la decisión del tercer lanzamiento (el ejemplo relanzaba siempre los cinco dados), simula miles de partidas en vez de una sola, compara tres estrategias con un enfrentamiento de control, valida la uniformidad del dado y cuenta con pruebas automáticas.
