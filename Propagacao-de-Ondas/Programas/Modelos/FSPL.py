import numpy as np


def modelo_espaco_livre(Pt, Gt, Gr, f, d, c=3e8, em_db=False):
    """Calcula a potência recebida no espaço livre pela fórmula de Friis.

    O cálculo é feito em linha reta entre o transmissor e o receptor.

    Parâmetros:
        Pt: potência transmitida (W, ou dBW/dBm se em_db=True)
        Gt: ganho da antena transmissora (linear, ou dBi se em_db=True)
        Gr: ganho da antena receptora (linear, ou dBi se em_db=True)
        f: frequência (MHz), sem a potência de 10 (ex.: 1800 para 1800 MHz)
        d: distância ao transmissor (km); um valor ou um array de valores > 0
        c: velocidade da onda (m/s)
        em_db: se True, Pt, Gt e Gr são recebidos em dB; se False, em linear

    Retorna:
        Pr_db: potência recebida, com o mesmo formato de d. Em dBW se
            em_db=False; se em_db=True, na mesma unidade de Pt (dBW ou dBm)
    """
    d = np.asarray(d, dtype=float)
    if np.any(d <= 0):
        raise ValueError("A distância d deve ser maior que zero.")

    # Converter MHz para Hz e km para m
    f_hz = f * 1e6
    d_m = d * 1e3

    # Converter as entradas para dB, se necessário
    if not em_db:
        Pt = 10 * np.log10(Pt)
        Gt = 10 * np.log10(Gt)
        Gr = 10 * np.log10(Gr)

    # Perda de percurso no espaço livre (dB)
    L0_db = 20 * np.log10(4 * np.pi * d_m * f_hz / c)

    return Pt + Gt + Gr - L0_db


if __name__ == "__main__":
    Pr_db = modelo_espaco_livre(Pt=1, Gt=10, Gr=10, f=1800, d=0.3)
    print(f"Potência recebida: {Pr_db:.2f} dBW")
