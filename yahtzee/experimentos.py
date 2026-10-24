"""Experimentos oficiales: enfrentamientos, tablas y gráficas.

Uso:  python -m yahtzee.experimentos
"""

import argparse
import csv
from collections import Counter
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

from yahtzee.dados import crear_generador, lanzar
from yahtzee.estrategias import Aleatoria, Montecarlo, Voraz
from yahtzee.graficas import (
    graficar_convergencia,
    graficar_histogramas,
    graficar_iteraciones,
    graficar_medias,
)
from yahtzee.simulacion import analisis_iteraciones, convergencia, resumir, simular

Z_95 = 1.96
CHI2_CRITICO = 11.07  # 5 grados de libertad, nivel de significancia 0.05
CORTES_BASE = (10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000)

# (clave, título, estrategias de J1 y J2, ¿es lento por usar Montecarlo?)
ENFRENTAMIENTOS = (
    ("control", "Control: Voraz vs Voraz", (Voraz, Voraz), False),
    ("voraz_vs_aleatoria", "Voraz vs Aleatoria", (Voraz, Aleatoria), False),
    ("montecarlo_vs_voraz", "Montecarlo vs Voraz", (Montecarlo, Voraz), True),
    (
        "montecarlo_vs_aleatoria",
        "Montecarlo vs Aleatoria",
        (Montecarlo, Aleatoria),
        True,
    ),
)

# Ley de los grandes números: mismo enfrentamiento con N creciente.
TAMANOS_ITERACIONES = (10, 100, 1000, 10000, 50000)
ENFRENTAMIENTOS_ITERACIONES = (
    ("control", "Voraz vs Voraz", (Voraz, Voraz)),
    ("voraz_vs_aleatoria", "Voraz vs Aleatoria", (Voraz, Aleatoria)),
)
COLUMNAS_ITERACIONES = (
    "enfrentamiento",
    "partidas",
    "prob_victoria_j1",
    "ic95_prob_j1",
    "media_j1",
    "desviacion_j1",
    "ic95_media_j1",
    "media_j2",
    "desviacion_j2",
    "ic95_media_j2",
)

COLUMNAS_RESUMEN = (
    "enfrentamiento",
    "partidas",
    "empates",
    "posicion",
    "nombre",
    "victorias",
    "prob_victoria",
    "media",
    "desviacion",
    "ic95_media",
    "minimo",
    "maximo",
    "prob_bono_superior",
    "yahtzees_por_partida",
)


def _cortes(partidas):
    """Tamaños de muestra donde se mide la convergencia, incluido el total."""
    cortes = [n for n in CORTES_BASE if n < partidas]
    return cortes + [partidas]


def ejecutar_enfrentamientos(partidas, partidas_montecarlo, semilla):
    """Simula los cuatro enfrentamientos y devuelve todo lo necesario."""
    experimentos = {}
    for indice, (clave, titulo, clases, lento) in enumerate(ENFRENTAMIENTOS):
        estrategias = tuple(clase() for clase in clases)
        cantidad = partidas_montecarlo if lento else partidas
        print(f"Simulando {titulo} ({cantidad} partidas)...", flush=True)
        resultados = simular(estrategias, cantidad, semilla + indice)
        experimentos[clave] = {
            "titulo": titulo,
            "estrategias": estrategias,
            "resultados": resultados,
            "resumen": resumir(resultados, estrategias),
            "curva": convergencia(resultados, 0, _cortes(cantidad)),
        }
    return experimentos


def ejecutar_iteraciones(tamanos, semilla):
    """Corre cada enfrentamiento de control con N partidas para cada N de `tamanos`.

    Los dos enfrentamientos usan la misma semilla. Se simula una sola vez el
    N más grande y se toman las primeras N partidas, que son las mismas que
    daría una corrida de N partidas con esa semilla.
    """
    iteraciones = {}
    for clave, titulo, clases in ENFRENTAMIENTOS_ITERACIONES:
        estrategias = tuple(clase() for clase in clases)
        print(f"Analizando iteraciones de {titulo}...", flush=True)
        resultados = simular(estrategias, max(tamanos), semilla)
        iteraciones[clave] = {
            "titulo": titulo,
            "estrategias": estrategias,
            "filas": analisis_iteraciones(resultados, estrategias, tamanos),
        }
    return iteraciones


def estadisticas_por_estrategia(experimentos):
    """Puntaje promedio de cada estrategia juntando todos sus enfrentamientos.

    Como los jugadores no interactúan, una estrategia puntúa igual sin
    importar el rival, y se pueden juntar sus partidas en una sola muestra.
    """
    puntajes = {}
    for experimento in experimentos.values():
        for i, estrategia in enumerate(experimento["estrategias"]):
            muestra = puntajes.setdefault(estrategia.nombre, [])
            muestra.extend(r.puntajes[i] for r in experimento["resultados"])
    filas = [
        (nombre, len(m), mean(m), Z_95 * stdev(m) / sqrt(len(m)))
        for nombre, m in puntajes.items()
    ]
    return sorted(filas, key=lambda fila: fila[2])


def prueba_uniformidad(cantidad, semilla):
    """Prueba chi-cuadrado: ¿los dados simulados son uniformes en 1..6?"""
    conteo = Counter(lanzar(cantidad, crear_generador(semilla)))
    esperado = cantidad / 6
    chi2 = sum((conteo[cara] - esperado) ** 2 / esperado for cara in range(1, 7))
    return {
        "cantidad": cantidad,
        "observados": [conteo[cara] for cara in range(1, 7)],
        "esperado": esperado,
        "chi2": chi2,
        "pasa": chi2 < CHI2_CRITICO,
    }


def guardar_resumen_csv(experimentos, ruta):
    """Una fila por jugador y enfrentamiento."""
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS_RESUMEN)
        escritor.writeheader()
        for clave, experimento in experimentos.items():
            resumen = experimento["resumen"]
            for posicion, jugador in enumerate(resumen["jugadores"], start=1):
                fila = {
                    "enfrentamiento": clave,
                    "partidas": resumen["partidas"],
                    "empates": resumen["empates"],
                    "posicion": posicion,
                }
                for campo, valor in jugador.items():
                    fila[campo] = round(valor, 4) if isinstance(valor, float) else valor
                escritor.writerow(fila)


def guardar_iteraciones_csv(iteraciones, ruta):
    """Una fila por enfrentamiento y tamaño de muestra."""
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS_ITERACIONES)
        escritor.writeheader()
        for clave, iteracion in iteraciones.items():
            for fila in iteracion["filas"]:
                escritor.writerow(
                    {"enfrentamiento": clave}
                    | {campo: round(valor, 4) for campo, valor in fila.items()}
                )


def formatear_iteraciones(iteraciones, semilla):
    """Tabla de texto con la estabilización de las estimaciones al crecer N."""
    lineas = [f"Ley de los grandes números (semilla {semilla} en ambos)"]
    for iteracion in iteraciones.values():
        uno, dos = (e.nombre for e in iteracion["estrategias"])
        lineas.append(f"  {iteracion['titulo']} (J1 {uno}, J2 {dos})")
        lineas.append(
            "         N | P(gana J1)      | media J1        | desv J1"
            " | media J2        | desv J2"
        )
        for fila in iteracion["filas"]:
            lineas.append(
                f"    {fila['partidas']:>6} | {fila['prob_victoria_j1']:6.1%}"
                f" ± {fila['ic95_prob_j1']:5.1%}"
                f" | {fila['media_j1']:6.1f} ± {fila['ic95_media_j1']:5.1f}"
                f" | {fila['desviacion_j1']:7.1f}"
                f" | {fila['media_j2']:6.1f} ± {fila['ic95_media_j2']:5.1f}"
                f" | {fila['desviacion_j2']:7.1f}"
            )
    return lineas


def formatear_reporte(experimentos, estadisticas, uniformidad, iteraciones=None):
    """Texto con todos los resultados, listo para leer o pegar en el informe."""
    lineas = ["RESULTADOS DE LA SIMULACIÓN", ""]
    for experimento in experimentos.values():
        resumen = experimento["resumen"]
        lineas.append(f"{experimento['titulo']} ({resumen['partidas']} partidas)")
        for i, jugador in enumerate(resumen["jugadores"], start=1):
            lineas.append(
                f"  J{i} {jugador['nombre']:<11} gana {jugador['prob_victoria']:6.1%}"
                f" | media {jugador['media']:6.1f} ± {jugador['ic95_media']:.1f}"
                f" | bono sup. {jugador['prob_bono_superior']:5.1%}"
                f" | Yahtzees/partida {jugador['yahtzees_por_partida']:.3f}"
            )
        lineas.append(f"  Empates: {resumen['empates']}")
        lineas.append("")
    lineas.append("Puntaje promedio por estrategia (todas sus partidas juntas)")
    for nombre, cantidad, media, error in estadisticas:
        lineas.append(f"  {nombre:<11} {media:6.1f} ± {error:.1f}  (n = {cantidad})")
    lineas.append("")
    lineas.append(
        f"Prueba de uniformidad del dado ({uniformidad['cantidad']} lanzamientos)"
    )
    lineas.append(f"  Observados caras 1..6: {uniformidad['observados']}")
    lineas.append(
        f"  Chi-cuadrado = {uniformidad['chi2']:.2f} (crítico {CHI2_CRITICO}) -> "
        + ("no se rechaza la uniformidad" if uniformidad["pasa"] else "se rechaza")
    )
    if iteraciones:
        lineas.append("")
        lineas.extend(formatear_iteraciones(iteraciones["datos"], iteraciones["semilla"]))
    return "\n".join(lineas)


def ejecutar(
    salida, partidas, partidas_montecarlo, semilla, tamanos=TAMANOS_ITERACIONES
):
    """Corre todo y guarda tablas, gráficas y reporte en `salida`."""
    carpeta = Path(salida)
    carpeta.mkdir(parents=True, exist_ok=True)
    experimentos = ejecutar_enfrentamientos(partidas, partidas_montecarlo, semilla)
    estadisticas = estadisticas_por_estrategia(experimentos)
    uniformidad = prueba_uniformidad(60000, semilla)
    iteraciones = ejecutar_iteraciones(tamanos, semilla)

    guardar_resumen_csv(experimentos, carpeta / "resumen_enfrentamientos.csv")
    graficar_histogramas(experimentos, carpeta / "histogramas_puntajes.png")
    graficar_convergencia(experimentos, carpeta / "convergencia_victoria.png")
    graficar_medias(estadisticas, carpeta / "puntaje_promedio.png")
    guardar_iteraciones_csv(iteraciones, carpeta / "ley_grandes_numeros.csv")
    graficar_iteraciones(iteraciones, carpeta / "ley_grandes_numeros.png")

    reporte = formatear_reporte(
        experimentos,
        estadisticas,
        uniformidad,
        {"datos": iteraciones, "semilla": semilla},
    )
    (carpeta / "reporte.txt").write_text(reporte + "\n", encoding="utf-8")
    return reporte


def main():
    """Punto de entrada de la línea de comandos."""
    parser = argparse.ArgumentParser(description="Experimentos de Yahtzee")
    parser.add_argument("--partidas", type=int, default=10000)
    parser.add_argument("--partidas-montecarlo", type=int, default=500)
    parser.add_argument("--semilla", type=int, default=2026)
    parser.add_argument("--salida", default="resultados")
    parser.add_argument(
        "--iteraciones",
        type=int,
        nargs="+",
        default=list(TAMANOS_ITERACIONES),
        help="tamaños N del análisis de la ley de los grandes números",
    )
    argumentos = parser.parse_args()
    print(
        ejecutar(
            argumentos.salida,
            argumentos.partidas,
            argumentos.partidas_montecarlo,
            argumentos.semilla,
            argumentos.iteraciones,
        )
    )


if __name__ == "__main__":
    main()
