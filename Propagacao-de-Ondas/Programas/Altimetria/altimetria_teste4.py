# -*- coding: utf-8 -*-
"""
Created on Sun Sep 27 15:00:03 2026

@author: Ricardo Alexandre
"""

import rasterio
from rasterio.plot import show
import matplotlib.pyplot as plt
import numpy as np

# 1. Caminho para o seu arquivo TIFF de relevo
caminho_arquivo = "../Programas/Relevos/rasters_ANADEM/output_be.tif"

#1.1 Posição das antenas
posicao_antenas = [(-22.512, -43.1784), (-22.4382, -43.1206)]  # Exemplo de coordenadas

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

# Mostra os valores completos nos eixos, sem notação de offset
plt.ticklabel_format(useOffset=False, style='plain')

# Adiciona uma barra lateral para indicar a escala de altitude
plt.colorbar(img, label='Altitude (metros)')

plt.title('Visualização do Relevo do Terreno')
plt.xlabel('Longitude (°)')
plt.ylabel('Latitude (°)')

# Exibe a janela com o gráfico impresso
plt.show()
