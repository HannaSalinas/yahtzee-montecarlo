"""Pruebas de los experimentos y sus archivos de salida."""

from yahtzee.experimentos import (
    _cortes,
    ejecutar,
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
    reporte = ejecutar(tmp_path, partidas=30, partidas_montecarlo=3, semilla=1)
    for nombre in (
        "resumen_enfrentamientos.csv",
        "histogramas_puntajes.png",
        "convergencia_victoria.png",
        "puntaje_promedio.png",
        "reporte.txt",
    ):
        assert (tmp_path / nombre).exists()
    assert "Control: Voraz vs Voraz" in reporte
    filas = (tmp_path / "resumen_enfrentamientos.csv").read_text().splitlines()
    assert len(filas) == 1 + 4 * 2
