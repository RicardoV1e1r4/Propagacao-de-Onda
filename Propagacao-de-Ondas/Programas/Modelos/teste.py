import FSPL as mef
from zonas_de_Fresnel import zonas_de_fresnel
import chuva as mch
import curvatura as mcu

# Parâmetros do salto 1 (CEFET -> repetidora)
EIRP = 53  # Potência efetiva irradiada, Pt + Gt (dBm), valor do UISP em Power: Auto
Gt = 30  # Ganho da antena transmissora (dBi)
Gr = 30  # Ganho da antena receptora (dBi)
Pt = EIRP - Gt  # Potência transmitida (dBm)
f = 5200  # Frequência (MHz) - confirmar no UISP
d = 13.62  # Distância inclinada entre as antenas (km)
Pr_uisp = -42  # Expected Signal do UISP (dBm)

# Auditoria 1: Friis
fspl = -mef.modelo_espaco_livre(0, 0, 0, f, d, em_db=True)
potencia_recebida = mef.modelo_espaco_livre(Pt, Gt, Gr, f, d, em_db=True)

print("--- Auditoria 1: Friis ---")
print(f"Pt = {Pt:.2f} dBm")
print(f"FSPL = {fspl:.2f} dB")
print(f"Potência recebida = {potencia_recebida:.2f} dBm")
print(f"UISP = {Pr_uisp:.2f} dBm")
print(f"Diferença (UISP - analítico) = {Pr_uisp - potencia_recebida:.2f} dB")

# Auditoria 2: Fresnel no obstáculo crítico (dados do perfil do KMZ)
d1, d2 = 2.707, 10.828  # Distâncias horizontais até o obstáculo (km)
solo_A, h_A = 825.8, 50  # Cota do solo e altura da antena no POP (m)
solo_B, h_B = 2199.5, 10  # Cota do solo e altura da antena na repetidora (m)
cota_obstaculo = 1050.0  # Cota do obstáculo (m)

R1 = zonas_de_fresnel(f, d1, d2, 1)[0]

print("\n--- Auditoria 2: Fresnel ---")
print(f"R1 = {R1:.2f} m (0,6*R1 = {0.6 * R1:.2f} m)")
print("Critério 0,6*R1:", "ATENDE" if folga >= 0.6 * R1 else "NÃO ATENDE")

# Auditoria 3: Difração no obstáculo crítico

# Auditoria 5: Atenuação por chuva
alphaH, alphaV = 1.6815, 1.5647  # Exponentes alfa (ITU-R P.838-3)
kH, kV = 0.0002724, 0.0002607
theta, tau = 5.57, 45  # Ângulo de elevação e inclinação da polarização (graus)

gamma, r, A = mch.atenuacao_chuva(f=5.2, d=13.62, R=73.7, alphaH=alphaH, alphaV=alphaV, kH=kH, kV=kV, theta=theta, tau=tau)

print("\n--- Auditoria 5: Atenuação por chuva ---")
print(f"gamma = {gamma:.3f} dB/km")
print(f"r = {r:.3f}")
print(f"A(0,01%) = {A:.2f} dB")
