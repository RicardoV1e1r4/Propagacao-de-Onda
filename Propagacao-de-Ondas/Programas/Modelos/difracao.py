import numpy as np
from zonas_de_Fresnel import zonas_de_fresnel


def parametro_v(h, f, d1, d2):
    """Parâmetro de difração de Fresnel-Kirchhoff, v.

    v = h * sqrt((2 / lambda) * (1/d1 + 1/d2))

    Como R1 = sqrt(lambda * d1 * d2 / d), a mesma expressão pode ser escrita como
    v = sqrt(2) * h / R1. Por isso a função usa o R1 de zonas_de_Fresnel.py.

    Parâmetros:
        h: altura do topo do obstáculo em relação à linha de visada (m).
            Positiva se o obstáculo fica acima da visada; negativa se fica abaixo
            (nesse caso, h = -folga)
        f: frequência (MHz)
        d1: distância do transmissor ao obstáculo (km)
        d2: distância do obstáculo ao receptor (km)

    Retorna:
        v: parâmetro de difração (adimensional)
    """
    R1 = zonas_de_fresnel(f, d1, d2, 1)[0]
    return np.sqrt(2) * np.asarray(h, dtype=float) / R1


def perda_difracao(v):
    """Perda por difração em gume de faca, Ld (dB), ITU-R P.526.

    Ld = 6,9 + 20*log10( sqrt((v - 0,1)^2 + 1) + v - 0,1 )

    A aproximação vale para v > -0,78 (P.526). Abaixo disso o obstáculo está
    longe da zona de Fresnel e a perda é considerada nula. O enunciado cita
    v > -0,7; entre -0,78 e -0,7 a fórmula dá menos de 0,6 dB.

    Parâmetros:
        v: parâmetro de difração (um valor ou um array)

    Retorna:
        Ld: perda por difração (dB), com o mesmo formato de v
    """
    v = np.asarray(v, dtype=float)
    Ld = 6.9 + 20 * np.log10(np.sqrt((v - 0.1) ** 2 + 1) + v - 0.1)
    return np.where(v > -0.78, Ld, 0.0)


if __name__ == "__main__":
    f = 5200  # MHz - confirmar no UISP

    # (nome, h em m, d1 em km, d2 em km), dados do perfil do KMZ do UISP
    # h = -folga quando o obstáculo está abaixo da visada
    casos = [
        ("Salto 1 (POP 50 m)", -90.82, 2.707, 10.828),
        ("Enlace direto CEFET -> vale", 77.41, 2.137, 14.374),
    ]

    print("--- Auditoria 3: Difração por gume de faca ---")
    for nome, h, d1, d2 in casos:
        R1 = zonas_de_fresnel(f, d1, d2, 1)[0]
        v = parametro_v(h, f, d1, d2)
        Ld = perda_difracao(v)
        situacao = "invade 0,6·R1" if h > -0.6 * R1 else "fora de 0,6·R1"
        print(f"{nome}: h = {h:+.2f} m | R1 = {R1:.2f} m | v = {v:+.3f} | "
              f"Ld = {Ld:.2f} dB ({situacao})")

    # Pontos de referência da curva Ld x v
    for v in (-0.78, -0.7, 0, 1, 2.4):
        print(f"v = {v:+.2f} -> Ld = {perda_difracao(v):.2f} dB")
