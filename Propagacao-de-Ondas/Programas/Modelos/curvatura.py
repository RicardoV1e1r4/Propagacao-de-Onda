from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

from zonas_de_Fresnel import zonas_de_fresnel
from difracao import parametro_v, perda_difracao
from perfil_terreno import perfil_entre


def abaulamento(d1, d2, k=4/3):
    """Elevação aparente do terreno pela curvatura da Terra (m).

    Delta_h = d1 * d2 / (12,75 * k), com d1 e d2 em km.
    O 12,75 vem de 2 * 6375 km / 1000 (diâmetro da Terra, resultado em metros).
    """
    return np.asarray(d1) * np.asarray(d2) / (12.75 * k)


def analisar_perfil(distancia_km, cota, z_A, z_B, f, k=4/3):
    """Folga da 1ª zona de Fresnel ao longo de todo o perfil.

    Parâmetros:
        distancia_km: distância de cada ponto do perfil até a antena A (km)
        cota: altitude do terreno em cada ponto (m)
        z_A, z_B: altitude das antenas, solo + mastro (m)
        f: frequência (MHz)
        k: fator k da Terra equivalente

    Retorna um dicionário com os arrays do perfil e o índice do ponto crítico
    (menor folga/R1, sem contar as extremidades).
    """
    d = distancia_km[-1]
    d1 = distancia_km
    d2 = d - distancia_km

    dh = abaulamento(d1, d2, k)
    terreno = cota + dh                       # terreno com a curvatura somada
    visada = z_A + (z_B - z_A) * d1 / d       # linha de visada reta (m)
    R1 = zonas_de_fresnel(f, d1, d2, 1)[0]
    folga = visada - terreno

    razao = np.full(len(d1), np.inf)          # nas antenas R1 = 0
    razao[1:-1] = folga[1:-1] / R1[1:-1]
    i = int(np.argmin(razao))

    return dict(d1=d1, d2=d2, dh=dh, terreno=terreno, visada=visada,
                R1=R1, folga=folga, razao=razao, critico=i)


def auditar_salto(nome, arquivo, ponto_A, ponto_B, h_A, h_B, f):
    """Imprime a auditoria 4 (e a 3, no ponto crítico) para k = 4/3 e k = 2/3."""
    dist, cota = perfil_entre(arquivo, ponto_A, ponto_B)
    if np.ma.count_masked(cota):
        raise ValueError(f"{nome}: há pontos sem dado no raster")
    cota = np.asarray(cota, dtype=float)
    z_A, z_B = cota[0] + h_A, cota[-1] + h_B
    d = dist[-1]

    print(f"\n=== {nome} ===")
    print(f"d = {d:.3f} km | solo A = {cota[0]:.1f} m, mastro {h_A} m | "
          f"solo B = {cota[-1]:.1f} m, mastro {h_B} m | f = {f} MHz")
    print(f"Abaulamento no meio do enlace: k = 4/3 -> {abaulamento(d/2, d/2, 4/3):.2f} m, "
          f"k = 2/3 -> {abaulamento(d/2, d/2, 2/3):.2f} m")

    resultados = {}
    for rotulo, k in (("4/3", 4/3), ("2/3", 2/3)):
        p = analisar_perfil(dist, cota, z_A, z_B, f, k)
        i = p["critico"]
        v = parametro_v(-p["folga"][i], f, p["d1"][i], p["d2"][i])
        Ld = perda_difracao(v)
        abaixo = int(np.sum(p["folga"][1:-1] < 0.6 * p["R1"][1:-1]))
        atende = p["folga"][i] >= 0.6 * p["R1"][i]
        print(f"k = {rotulo}: ponto crítico em d1 = {p['d1'][i]:.3f} km, d2 = {p['d2'][i]:.3f} km | "
              f"cota {cota[i]:.1f} m + Δh {p['dh'][i]:.2f} m | visada {p['visada'][i]:.1f} m")
        print(f"           R1 = {p['R1'][i]:.2f} m | folga = {p['folga'][i]:.2f} m = "
              f"{p['razao'][i]:.2f}·R1 | v = {v:+.2f} | Ld = {Ld:.2f} dB | "
              f"pontos < 0,6·R1: {abaixo} -> {'ATENDE' if atende else 'NÃO ATENDE'}")

        # Obstáculo no meio do percurso (fora dos 5% junto a cada antena),
        # comparável ao obstáculo crítico indicado pelo perfil do UISP
        meio = (p["d1"] > 0.05 * d) & (p["d2"] > 0.05 * d)
        j = int(np.flatnonzero(meio)[np.argmin(p["razao"][meio])])
        vj = parametro_v(-p["folga"][j], f, p["d1"][j], p["d2"][j])
        print(f"           meio do percurso: d1 = {p['d1'][j]:.3f} km | cota {cota[j]:.1f} m + "
              f"Δh {p['dh'][j]:.2f} m | R1 = {p['R1'][j]:.2f} m | folga = {p['folga'][j]:.2f} m = "
              f"{p['razao'][j]:.2f}·R1 | v = {vj:+.2f} | Ld = {perda_difracao(vj):.2f} dB")
        resultados[rotulo] = p
    return dist, cota, resultados


def plotar(nome, dist, resultados, ax):
    """Perfil com terreno + curvatura, visada e 1ª zona de Fresnel."""
    p = resultados["4/3"]
    ax.fill_between(dist, p["terreno"], p["terreno"].min() - 20, color="sienna", alpha=0.3)
    ax.plot(dist, p["terreno"], c="sienna", label="Terreno + curvatura (k = 4/3)")
    ax.plot(dist, resultados["2/3"]["terreno"], c="sienna", ls=":", label="Terreno + curvatura (k = 2/3)")
    ax.plot(dist, p["visada"], c="tab:blue", label="Linha de visada")
    ax.plot(dist, p["visada"] - p["R1"], c="tab:blue", ls="--", lw=0.8, label="1ª zona de Fresnel")
    ax.plot(dist, p["visada"] + p["R1"], c="tab:blue", ls="--", lw=0.8)
    ax.plot(dist, p["visada"] - 0.6 * p["R1"], c="tab:red", ls=":", lw=0.8, label="0,6·R1")
    i = p["critico"]
    ax.scatter(dist[i], p["terreno"][i], c="red", zorder=3, label="Ponto crítico")
    ax.set_title(nome)
    ax.set_xlabel("Distância (km)")
    ax.set_ylabel("Altitude (m)")
    ax.grid(True)
    ax.legend(fontsize=8)


if __name__ == "__main__":
    pasta = Path(__file__).resolve().parent
    raster = pasta / ".." / "Altimetria" / "Relevos" / "rasters_ANADEM" / "output_be.tif"

    POP = (-22.512, -43.1784)
    repetidora = (-22.46363441300227, -43.05750120397744)
    vale = (-22.38845754705268, -43.08938730512281)

    # (nome, A, B, mastro A, mastro B, frequência em MHz)
    saltos = [
        ("Salto 1: CEFET -> repetidora", POP, repetidora, 50, 10, 5200),   # POP: 46 m no projeto final
        ("Salto 2: repetidora -> vale", repetidora, vale, 60, 12.1, 5800),  # frequência a confirmar
    ]

    fig, eixos = plt.subplots(len(saltos), 1, figsize=(12, 5 * len(saltos)))
    for (nome, A, B, hA, hB, f), ax in zip(saltos, eixos):
        dist, cota, res = auditar_salto(nome, raster, A, B, hA, hB, f)
        plotar(nome, dist, res, ax)
    fig.tight_layout()
    fig.savefig(pasta / "perfis_curvatura.png", dpi=150)
    plt.show()
