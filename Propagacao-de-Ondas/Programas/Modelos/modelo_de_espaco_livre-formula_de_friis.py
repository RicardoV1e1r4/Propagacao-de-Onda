import numpy as np
import matplotlib.pyplot as plt


def modelo_espaco_livre(Pt=1, Gt=10, Gr=1e-12, f=1800e6, r=3e2, c=3e8, pontos=800, mostrar=True):
    """Calcula a potência recebida no espaço livre pela fórmula de Friis.

    O transmissor fica na origem de uma área quadrada de lado 2r.

    Parâmetros:
        Pt: potência transmitida (linear)
        Gt: ganho da antena transmissora (linear)
        Gr: ganho da antena receptora (linear)
        f: frequência (Hz)
        r: metade do lado da área (m)
        c: velocidade da onda (m/s)
        pontos: quantidade de pontos da malha em cada eixo
        mostrar: se True, exibe o mapa de potência

    Retorna:
        X, Y: malha de coordenadas (m)
        Pr: potência recebida, forma direta (é a exibida no gráfico)
        Pr_db: potência recebida, calculada pela perda de percurso em dB
    """
    pi = np.pi

    # 1. Criar a malha de pontos (X e Y) vista de cima
    x = np.linspace(-r, r, pontos)
    y = np.linspace(-r, r, pontos)
    X, Y = np.meshgrid(x, y)

    # 2. Calcular a potência recebida (0.001 evita a divisão por zero na origem)
    ponto = np.sqrt(X**2 + Y**2) + 0.001
    Pr = 10*np.log(Pt * Gt * Gr * ((c/f)/(4*pi*ponto))**2)

    L0_db = 20 * (np.log10(4*pi) + np.log10(ponto) - np.log10(c/f))
    Pr_db = 10 * (np.log10(Pt) + np.log10(Gt) + np.log10(Gr)) - L0_db

    if mostrar:
        # 3. Configurar o gráfico
        plt.figure(figsize=(8, 6))

        # Usar 'contourf' para criar os contornos de cores preenchidos
        # O mapa de cores 'viridis' ou 'plasma' é ótimo para intensidade de altura
        grafico = plt.contourf(X, Y, Pr, levels=50, cmap='plasma')

        # Adicionar uma barra de cores lateral para servir de legenda da potência
        barra_cores = plt.colorbar(grafico)
        barra_cores.set_label('Potência ($dB$)', fontsize=12)

        # Customizações do mapa
        plt.title('Modelo de espaço livre', fontsize=14)
        plt.xlabel('Eixo X', fontsize=12)
        plt.ylabel('Eixo Y', fontsize=12)
        plt.grid(True, linestyle='--', alpha=0.5)

        # Exibir a imagem
        plt.show()

    return X, Y, Pr, Pr_db


if __name__ == "__main__":
    modelo_espaco_livre()
