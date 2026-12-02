import numpy as np
import rasterio
from pyproj import Transformer


def perfil_entre(arquivo, ponto_A, ponto_B, passo=10):
    """Amostra o terreno ao longo da linha reta entre dois pontos.

    Mesmo método de Altimetria/altimetria_teste4_secao.py: os pontos são
    espaçados igualmente em UTM (metros) e convertidos de volta para graus.

    Parâmetros:
        arquivo: caminho do raster de relevo (GeoTIFF em SIRGAS 2000, EPSG:4674)
        ponto_A, ponto_B: (latitude, longitude) em graus
        passo: espaçamento aproximado entre as amostras (m)

    Retorna:
        distancia_km: distância de cada amostra até o ponto A (km)
        cota: altitude do terreno em cada amostra (m), array mascarado
    """
    # Conversão entre graus (SIRGAS 2000) e metros (SIRGAS 2000 / UTM 23S)
    para_utm = Transformer.from_crs("EPSG:4674", "EPSG:31983", always_xy=True)
    para_geo = Transformer.from_crs("EPSG:31983", "EPSG:4674", always_xy=True)

    (lat0, lon0), (lat1, lon1) = ponto_A, ponto_B
    x0, y0 = para_utm.transform(lon0, lat0)
    x1, y1 = para_utm.transform(lon1, lat1)

    distancia_total = np.hypot(x1 - x0, y1 - y0)
    n = max(2, int(distancia_total / passo) + 1)

    x = np.linspace(x0, x1, n)
    y = np.linspace(y0, y1, n)
    lon, lat = para_geo.transform(x, y)

    with rasterio.open(arquivo) as src:
        limites = src.bounds
        for la, lo in (ponto_A, ponto_B):
            if not (limites.left <= lo <= limites.right and limites.bottom <= la <= limites.top):
                raise ValueError(f"Ponto ({la}, {lo}) fora da área do raster: {limites}")
        amostras = list(src.sample(zip(lon, lat), masked=True))

    cota = np.ma.array([p[0] for p in amostras],
                       mask=[np.ma.is_masked(p[0]) for p in amostras])
    distancia_km = np.linspace(0, distancia_total, n) / 1000
    return distancia_km, cota
