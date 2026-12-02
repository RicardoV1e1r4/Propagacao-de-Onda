# -*- coding: utf-8 -*-
"""
Created on Sun Sep 27 15:00:03 2026

@author: Ricardo Alexandre
"""

import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt
import numpy as np
from pyproj import Transformer

# 1. Caminho para o seu arquivo TIFF de relevo
caminho_arquivo = "Arquivos dos relevos/ANADEM/output_be.tif"
'''
# (montado a partir da pasta deste script, para funcionar de onde quer que ele seja executado)
pasta_script = Path(__file__).resolve().parent
caminho_arquivo = pasta_script / "Arquivos dos relevos" / "ANADEM" / "output_be.tif"
'''

#1.1 Posição das antenas
posicao_antenas = [(-22.5121, -43.1784), (-22.4636, -43.0575)]  # Exemplo de coordenadas

# 2. Abrir o arquivo usando o Rasterio
with rasterio.open(caminho_arquivo) as src:
    # Ler a primeira banda (geralmente arquivos de relevo possuem apenas 1 banda com as altitudes)
    dados_relevo = src.read(1)

    # Limites geográficos do raster, em graus (lidos do próprio arquivo)
    limites = src.bounds
    
    # Mostrar metadados básicos no terminal (Opcional)
    print(f"Dimensões do terreno: {src.width}x{src.height} pixels")
    print(f"Sistema de Coordenadas (CRS): {src.crs}")
    print(f"Altitude Mínima: {dados_relevo.min()}m")
    print(f"Altitude Máxima: {dados_relevo.max()}m")

# Em graus, 1° de longitude é menor que 1° de latitude (fator cos(latitude)).
# Este aspecto corrige a proporção para que o terreno não apareça distorcido.
latitude_media = (limites.bottom + limites.top) / 2
aspecto = 1 / np.cos(np.radians(latitude_media))

# 2.1 Seção do terreno entre as duas antenas
# Verifica se as antenas estão dentro da área coberta pelo raster
for lat, lon in posicao_antenas:
    if not (limites.left <= lon <= limites.right and limites.bottom <= lat <= limites.top):
        raise SystemExit(f"Antena ({lat}, {lon}) fora da área do raster: {limites}")

# Conversão entre graus (SIRGAS 2000) e metros (SIRGAS 2000 / UTM 23S)
para_utm = Transformer.from_crs("EPSG:4674", "EPSG:31983", always_xy=True)
para_geo = Transformer.from_crs("EPSG:31983", "EPSG:4674", always_xy=True)

(lat0, lon0), (lat1, lon1) = posicao_antenas
x0, y0 = para_utm.transform(lon0, lat0)
x1, y1 = para_utm.transform(lon1, lat1)

# Distância total da seção em metros
distancia_total = np.hypot(x1 - x0, y1 - y0)

# Número de pontos amostrados ao longo da seção (um a cada 10 m, aproximadamente)
n = max(2, int(distancia_total / 10) + 1)

# Gerar pontos igualmente espaçados em UTM e voltar para longitude e latitude
x = np.linspace(x0, x1, n)
y = np.linspace(y0, y1, n)
lon_secao, lat_secao = para_geo.transform(x, y)
distancia_km = np.linspace(0, distancia_total, n) / 1000

# Amostrar as elevações ao longo da seção (pontos sem dado ficam mascarados)
with rasterio.open(caminho_arquivo) as src:
    amostras = src.sample(zip(lon_secao, lat_secao), masked=True)
    elevacao = np.ma.array([p[0] for p in amostras])

print(f"Distância entre as antenas: {distancia_total / 1000:.2f} km")
print(f"Altitude mínima na seção: {elevacao.min():.1f} m")
print(f"Altitude máxima na seção: {elevacao.max():.1f} m")

# 3. Imprimir/Visualizar o relevo na tela
plt.figure(figsize=(10, 8))
# Usamos o mapa de cores 'terrain' que é ideal para topografia
img = plt.imshow(dados_relevo,
                 cmap='terrain',
                 extent=[limites.left, limites.right, limites.bottom, limites.top],
                 origin='upper',  # a primeira linha do raster é a borda norte
                 aspect=aspecto)

plt.scatter([lon for lat, lon in posicao_antenas],
            [lat for lat, lon in posicao_antenas],
            c='red', marker='o', s=50, label='Posição das Antenas')

plt.plot(lon_secao, lat_secao, c='blue', linestyle='--', label='Seção entre Antenas')

# Mostra os valores completos nos eixos, sem notação de offset
plt.ticklabel_format(useOffset=False, style='plain')

# Adiciona uma barra lateral para indicar a escala de altitude
plt.colorbar(img, label='Altitude (metros)')

plt.title('Visualização do Relevo do Terreno')
plt.xlabel('Longitude (°)')
plt.ylabel('Latitude (°)')
plt.legend()

# 4. Vista da seção: perfil de elevação ao longo da linha entre as antenas
plt.figure(figsize=(12, 5))
plt.fill_between(distancia_km, elevacao, elevacao.min(), color='sienna', alpha=0.3)
plt.plot(distancia_km, elevacao, c='sienna', linewidth=1.5, label='Terreno')
plt.scatter(distancia_km[[0, -1]], elevacao[[0, -1]],
            c='red', s=50, zorder=3, label='Posição das Antenas (nível do solo)')
for nome, i in (('Antena 1', 0), ('Antena 2', -1)):
    plt.annotate(nome, (distancia_km[i], elevacao[i]), xytext=(0, 10),
                 textcoords='offset points', ha='center')

plt.margins(y=0.12)  # folga para os rótulos das antenas
plt.title('Vista da Seção do Terreno entre as Antenas')
plt.xlabel('Distância (km)')
plt.ylabel('Altitude (metros)')
plt.grid(True)
plt.legend()
plt.tight_layout()

# Exibe a janela com o gráfico impresso
plt.show()
