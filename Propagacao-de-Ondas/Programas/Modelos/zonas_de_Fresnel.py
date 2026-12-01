import numpy as np


def zonas_de_fresnel(frequencia, distancia1, distancia2, n_zonas):
    """
    Calcula o raio das zonas de Fresnel para uma determinada frequência e distâncias.

    A fórmula é uma aproximação, válida quando distancia1 e distancia2 são bem
    maiores que o raio da zona. Não é precisa muito perto das antenas.

    Parâmetros:
        frequencia: Frequência da onda (MHz), maior que zero
        distancia1: Distância do transmissor ao ponto de interesse (km);
            um valor ou um array de valores >= 0
        distancia2: Distância do ponto de interesse ao receptor (km);
            um valor ou um array de valores >= 0
        n_zonas: Número de zonas de Fresnel a serem calculadas (inteiro >= 1)

    Retorna:
        raios_zonas: Lista com os raios das zonas de Fresnel (m)
    """
    # Converter MHz para Hz e km para m
    frequencia_hz = np.asarray(frequencia, dtype=float) * 1e6
    d1 = np.asarray(distancia1, dtype=float) * 1e3
    d2 = np.asarray(distancia2, dtype=float) * 1e3

    # Validar as entradas (o "not np.all" também rejeita nan)
    if not np.all(frequencia_hz > 0):
        raise ValueError("A frequência deve ser maior que zero.")
    if not (np.all(d1 >= 0) and np.all(d2 >= 0)):
        raise ValueError("As distâncias não podem ser negativas.")
    if not np.all(d1 + d2 > 0):
        raise ValueError("A distância total deve ser maior que zero.")
    if not isinstance(n_zonas, (int, np.integer)) or n_zonas < 1:
        raise ValueError("n_zonas deve ser um número inteiro maior ou igual a 1.")

    c = 3e8  # Velocidade da luz (m/s)
    lambda_ = c / frequencia_hz  # Comprimento de onda (m)

    raios_zonas = []
    for n in range(1, n_zonas + 1):
        raio = np.sqrt((n * lambda_ * d1 * d2) / (d1 + d2))
        raios_zonas.append(raio)

    return raios_zonas
