# Yahtzee con el método de Montecarlo

Simulación del Yahtzee clásico entre dos jugadores, escrita en Python. Compara tres estrategias automáticas (aleatoria, voraz y Montecarlo) en miles de partidas, y la Montecarlo le gana a la voraz en el 71,8 % de 500 partidas. También muestra con datos la Ley de los Grandes Números.

Proyecto académico individual: Actividad didáctica 2-M1 del curso de Simulación, Institución Universitaria Digital de Antioquia (IU Digital). El objetivo era aplicar el método de Montecarlo a un juego de dados, ejecutarlo y analizar los resultados aleatorios que produce.

**Autora:** Hanna Salinas

## Qué hace

- Juega partidas completas de Yahtzee entre dos jugadores: 13 rondas, cinco dados y hasta tres lanzamientos por turno.
- Cada jugador sigue una estrategia automática: aleatoria, voraz o Montecarlo.
- Repite miles de partidas y calcula probabilidad de ganar, puntaje promedio con intervalo de confianza, frecuencia del bono superior y de los Yahtzees.
- Comprueba con una prueba chi-cuadrado que el dado simulado es uniforme.
- Repite un mismo enfrentamiento con 10, 100, 1000, 10000 y 50000 partidas para mostrar la Ley de los Grandes Números.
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
│   └── experimentos.py   # enfrentamientos, análisis de iteraciones y reporte
├── tests/                # 69 pruebas automáticas (pytest)
├── resultados/           # tablas, gráficas y reporte de la corrida oficial
├── Contreras_Hanna_Montecarlo.docx   # documento técnico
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

Correr los cuatro enfrentamientos oficiales y el análisis de iteraciones (tarda unos 15 a 20 minutos, casi todo en las partidas de Montecarlo y en las 50000 partidas del análisis):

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
| `--iteraciones` | tamaños N del análisis de la Ley de los Grandes Números | `10 100 1000 10000 50000` |

Versión rápida para comprobar que todo funciona:

```bash
python -m yahtzee.experimentos --partidas 2000 --partidas-montecarlo 100 --iteraciones 10 100 1000 --salida prueba_rapida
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

Se sigue el Yahtzee clásico, con las reglas de [Solitaired](https://solitaired.com/guides/how-to-play-yahtzee). La regla del comodín, que Solitaired solo menciona, se tomó del [instructivo oficial del juego](https://www.hasbro.com/common/instruct/Yahtzee.pdf) (Milton Bradley, 1996):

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

### Modelo de Markov (apoyo)

Dentro de un turno, el estado es `(dados conservados, lanzamientos restantes)`. El estado siguiente depende solo del actual y de la decisión del jugador, porque los dados que se relanzan caen de forma independiente. Al fijar una estrategia, el turno se comporta como una cadena de Markov, y la simulación permite estimar sus resultados sin calcular a mano las probabilidades de transición.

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

## Ley de los Grandes Números

Para ver cómo se estabilizan las estimaciones, corrí los enfrentamientos Voraz vs Voraz y Voraz vs Aleatoria con N = 10, 100, 1000, 10000 y 50000 partidas, con la semilla 2026 en los dos. Con la misma semilla, las primeras N partidas de la corrida de 50000 son las mismas que daría una corrida de N partidas, así que simulé una sola vez y medí en cada N. Los valores con ± son intervalos de confianza del 95%.

**Voraz vs Voraz**

| N | P(gana J1) | Media J1 | Desv. J1 | Media J2 | Desv. J2 |
|---|---|---|---|---|---|
| 10 | 60,0% ± 30,4% | 138,9 ± 24,3 | 39,2 | 138,9 ± 14,9 | 24,0 |
| 100 | 48,0% ± 9,8% | 162,2 ± 15,1 | 76,8 | 160,9 ± 12,2 | 62,0 |
| 1000 | 47,8% ± 3,1% | 160,6 ± 4,4 | 70,5 | 165,1 ± 4,4 | 71,7 |
| 10000 | 49,7% ± 1,0% | 162,5 ± 1,4 | 70,2 | 163,2 ± 1,4 | 72,0 |
| 50000 | 49,5% ± 0,4% | 162,4 ± 0,6 | 70,8 | 162,6 ± 0,6 | 71,1 |

**Voraz vs Aleatoria**

| N | P(gana J1) | Media J1 (Voraz) | Desv. J1 | Media J2 (Aleatoria) | Desv. J2 |
|---|---|---|---|---|---|
| 10 | 100,0% ± 0,0% | 213,5 ± 86,0 | 138,7 | 45,8 ± 12,3 | 19,9 |
| 100 | 99,0% ± 2,0% | 160,8 ± 14,5 | 73,8 | 49,6 ± 3,7 | 19,0 |
| 1000 | 99,3% ± 0,5% | 163,4 ± 4,3 | 69,6 | 46,7 ± 1,1 | 18,4 |
| 10000 | 99,5% ± 0,1% | 162,3 ± 1,4 | 71,0 | 46,0 ± 0,4 | 18,2 |
| 50000 | 99,5% ± 0,1% | 162,2 ± 0,6 | 71,1 | 46,2 ± 0,2 | 18,3 |

![Ley de los Grandes Números](resultados/ley_grandes_numeros.png)

Con 10 partidas los resultados varían mucho: en el control J1 gana el 60% y en Voraz vs Aleatoria el promedio de Voraz sale en 213,5, muy por encima de su valor real. Desde 1000 partidas los promedios quedan cerca de 162 para Voraz y de 46 para Aleatoria, y casi no cambian al pasar a 10000 y 50000. La desviación estándar, en cambio, se mantiene entre 69,6 y 72,0 puntos para Voraz y entre 18,2 y 18,4 para Aleatoria desde N = 1000: lo que baja no es la variación de cada partida, sino la incertidumbre del promedio.

El margen de error sigue la fórmula 1,96·s/√N. Al pasar de 1000 a 50000 partidas (50 veces más), el margen del promedio de J1 en el control baja de 4,4 a 0,6 puntos, es decir, se divide por unos 7, que es √50. En el panel derecho de la gráfica los puntos caen sobre la línea c/√N desde N = 1000.

Con N = 10 en Voraz vs Aleatoria el intervalo de la probabilidad da ± 0,0% porque Voraz ganó las 10 partidas, y la fórmula p(1-p)/N vale cero. Eso no significa que la estimación sea exacta; con tan pocas partidas el intervalo normal no sirve.

La fila de N = 10000 del control coincide con la tabla principal, porque las dos usan la semilla 2026. La de Voraz vs Aleatoria es un poco distinta (99,5% en vez de 99,6%), porque en la tabla principal ese enfrentamiento usa la semilla 2027.

Los datos están en `resultados/ley_grandes_numeros.csv` y en la última sección de `resultados/reporte.txt`.

## Metodología USA, MODIFICA y CREA

**Usa.** De la guía *Laboratorio Yahtzee Montecarlo* del profesor tomé la idea central: usar simulación para decidir qué dados conservar en cada lanzamiento, probando las opciones con dados aleatorios y quedándome con la que da más puntos en promedio.

**Modifica.** Cambié el ejemplo en dos puntos. En el tercer lanzamiento el ejemplo relanzaba siempre los cinco dados; en mi versión la estrategia evalúa qué conservar también en ese tiro, y si conviene se planta. Además, la guía jugaba una sola partida; yo repito miles con semillas controladas para que los resultados se puedan estimar y repetir.

**Crea.** Lo que escribí yo: las reglas completas de puntuación con el bono superior, el Yahtzee extra y la regla del comodín; las estrategias Aleatoria y Voraz para comparar con Montecarlo; el enfrentamiento de control Voraz vs Voraz; la prueba chi-cuadrado del dado; las 69 pruebas automáticas; las gráficas y el reporte, y el análisis de iteraciones de la Ley de los Grandes Números.

## Modificaciones y aportes sobre la guía suministrada

| Aspecto | Guía del profesor | Este proyecto |
|---|---|---|
| Reglas | No incluía el bono superior, el Yahtzee extra ni el comodín | Reglas completas: bono superior de 35 puntos, Yahtzee extra de 100 puntos y regla del comodín |
| Tercer lanzamiento | Relanzaba siempre los cinco dados | La estrategia decide qué conservar en cada tiro y puede plantarse |
| Número de partidas | Una partida | Miles de partidas con semilla fija (10000 en los enfrentamientos rápidos y 500 con Montecarlo) |
| Estrategias | No comparaba estrategias | Aleatoria, Voraz y Montecarlo, con un enfrentamiento de control Voraz vs Voraz |
| Validación del dado | No se comprobaba | Prueba chi-cuadrado con 60000 lanzamientos |
| Pruebas | No tenía | 69 pruebas con pytest y Pylint en 10/10 |
| Convergencia | No se analizaba | Análisis con N = 10, 100, 1000, 10000 y 50000 y margen de error frente a 1/√N |

## Limitaciones

- Ninguna estrategia valora el "futuro" de una casilla: todas anotan por puntos inmediatos, así que ninguna es una estrategia óptima.
- Montecarlo usa solo 30 simulaciones por decisión y se evalúa con 500 partidas, porque cada partida cuesta mucho más tiempo de cómputo que las de las otras estrategias.
- Los jugadores no reaccionan al marcador del rival.

## Referencias

- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90-95. https://doi.org/10.1109/MCSE.2007.55
- Law, A. M. (2015). *Simulation modeling and analysis* (5.ª ed.). McGraw-Hill Education.
- Loaiza López, J. A. (2026). *Laboratorio Yahtzee Montecarlo* [Material de clase no publicado]. Institución Universitaria Digital de Antioquia. Se usó como referencia para la idea de decidir qué dados conservar mediante simulación; las diferencias están en la sección "Modificaciones y aportes sobre la guía suministrada".
- Milton Bradley Company. (1996). *Yahtzee: Instructions* [Instructivo del juego]. Hasbro. https://www.hasbro.com/common/instruct/Yahtzee.pdf
- Python Software Foundation. (s. f.). *random: Generate pseudo-random numbers*. Python 3.12 documentation. https://docs.python.org/3.12/library/random.html
- Ross, S. M. (2013). *Simulation* (5.ª ed.). Academic Press.
- Solitaired. (s. f.). *Yahtzee*. https://solitaired.com/yahtzee
- Taparia, N. (2024, 4 de diciembre). *How to play Yahtzee*. Solitaired. https://solitaired.com/guides/how-to-play-yahtzee

## Licencia

[MIT](LICENSE) © 2026 Hanna Salinas.
