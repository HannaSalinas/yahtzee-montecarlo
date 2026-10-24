"""Pruebas de los experimentos y sus archivos de salida."""

import csv
from math import sqrt

import pytest

from yahtzee.experimentos import (
    _cortes,
    ejecutar,
    ejecutar_iteraciones,
    prueba_uniformidad,
)


def test_cortes_incluyen_el_total():
    """La última medición de la convergencia es con todas las partidas."""
    assert _cortes(1000) == [10, 20, 50, 100, 200, 500, 1000]
    assert _cortes(5) == [5]


def test_uniformidad_del_dado():
    """Los dados simulados no se alejan de la distribución uniforme."""
    resultado = prueba_uniformidad(60000, 2026)
    assert sum(resultado["observados"]) == 60000
    assert resultado["pasa"]


def test_ejecutar_genera_los_archivos(tmp_path):
    """Una corrida pequeña produce tablas, gráficas y reporte."""
    reporte = ejecutar(
        tmp_path, partidas=30, partidas_montecarlo=3, semilla=1, tamanos=(10, 30)
    )
    for nombre in (
        "resumen_enfrentamientos.csv",
        "histogramas_puntajes.png",
        "convergencia_victoria.png",
        "puntaje_promedio.png",
        "ley_grandes_numeros.csv",
        "ley_grandes_numeros.png",
        "reporte.txt",
    ):
        assert (tmp_path / nombre).exists()
    assert "Control: Voraz vs Voraz" in reporte
    assert "Ley de los grandes números" in reporte
    filas = (tmp_path / "resumen_enfrentamientos.csv").read_text().splitlines()
    assert len(filas) == 1 + 4 * 2


def test_csv_de_iteraciones_tiene_una_fila_por_tamano(tmp_path):
    """Dos enfrentamientos por dos tamaños de muestra."""
    ejecutar(tmp_path, partidas=20, partidas_montecarlo=2, semilla=3, tamanos=(5, 20))
    ruta = tmp_path / "ley_grandes_numeros.csv"
    with ruta.open(encoding="utf-8") as archivo:
        filas = list(csv.DictReader(archivo))
    assert [(f["enfrentamiento"], f["partidas"]) for f in filas] == [
        ("control", "5"),
        ("control", "20"),
        ("voraz_vs_aleatoria", "5"),
        ("voraz_vs_aleatoria", "20"),
    ]


def test_el_margen_de_error_baja_con_mas_partidas():
    """El margen es 1.96 * s / √N, así que baja al crecer N."""
    iteraciones = ejecutar_iteraciones((10, 1000), semilla=2026)
    for iteracion in iteraciones.values():
        pocas, muchas = iteracion["filas"]
        for jugador in ("j1", "j2"):
            assert muchas[f"ic95_media_{jugador}"] < pocas[f"ic95_media_{jugador}"]
            for fila in (pocas, muchas):
                assert fila[f"ic95_media_{jugador}"] == pytest.approx(
                    1.96 * fila[f"desviacion_{jugador}"] / sqrt(fila["partidas"])
                )
