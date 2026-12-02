import numpy as np

def atenuacao_chuva(f, d, R, alphaH, alphaV, kH, kV, theta=0, tau=45):
    """
    Calcula a atenuação por chuva excedida em 0,01% do tempo.

    Usa a ITU-R P.838-3 (atenuação específica) e a ITU-R P.530-19
    (distância efetiva, eq. 32 e 33).

    Parâmetros:
        f: frequência (GHz)
        d: comprimento do enlace (km)
        R: taxa de precipitação excedida em 0,01% do tempo, R0,01 (mm/h)
        alphaH: expoente alfa para polarização horizontal (adimensional)
        alphaV: expoente alfa para polarização vertical (adimensional)
        kH: coeficiente k para polarização horizontal
        kV: coeficiente k para polarização vertical
        theta: ângulo de elevação do enlace (graus)
        tau: inclinação da polarização em relação à horizontal (graus):
            0 = H, 90 = V, 45 = slant

    Retorna:
        gamma: atenuação específica (dB/km)
        r: fator de distância (adimensional)
        A: atenuação no enlace (dB)
    """
    theta = np.radians(theta)
    tau = np.radians(tau)
    fator = np.cos(theta)**2 * np.cos(2 * tau)

    # P.838-3, eq. 4 e 5 (alfa é ponderado por k)
    k = (kH + kV + (kH - kV) * fator) / 2
    alpha = (kH * alphaH + kV * alphaV + (kH * alphaH - kV * alphaV) * fator) / (2 * k)

    # Atenuação específica (P.838-3, eq. 1)
    gamma = k * R**alpha  # dB/km

    # Fator de distância (P.530-19, eq. 32), com os limites de validade da norma
    f_r = max(f, 6)    # f não menor que 6 GHz
    d_r = min(d, 30)   # d não maior que 30 km
    R_r = max(R, 3)    # R não menor que 3 mm/h

    rA = 0.477 * d_r**0.633 * R_r**(0.073 * alpha) * f_r**0.123
    rB = 10.579 * (1 - np.exp(-0.024 * d_r))
    r = 1 / (rA - rB)

    # Atenuação excedida em 0,01% do tempo (P.530-19, eq. 33)
    A = gamma * d * r  # dB

    return gamma, r, A


if __name__ == "__main__":
    # Salto 1: 5,2 GHz, 13,62 km, R0,01 = 73,7 mm/h (P.837-7)
    # Coeficientes em 5,2 GHz pelas equações 2 e 3 da P.838-3
    for nome, tau in (("slant 45°", 45), ("H", 0), ("V", 90)):
        gamma, r, A = atenuacao_chuva(f=5.2, d=13.62, R=73.7,
                                      alphaH=1.6815, alphaV=1.5647,
                                      kH=0.0002724, kV=0.0002607,
                                      theta=0, tau=tau)
        print(f"{nome}: gamma = {gamma:.3f} dB/km | r = {r:.3f} | A(0,01%) = {A:.2f} dB")
