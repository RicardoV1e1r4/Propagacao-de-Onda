import FSPL as mef
from zonas_de_Fresnel import zonas_de_fresnel

# Parâmetros do salto 1 (CEFET -> repetidora)
EIRP = 53  # Potência efetiva irradiada, Pt + Gt (dBm), valor do UISP em Power: Auto
Gt = 34  # Ganho da antena transmissora (dBi)
Gr = 34  # Ganho da antena receptora (dBi)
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
k = 4 / 3  # Fator k da Terra equivalente

z_A, z_B = solo_A + h_A, solo_B + h_B
visada = z_A + (z_B - z_A) * d1 / (d1 + d2)  # Altura da visada (m)
curvatura = d1 * d2 / (12.75 * k)  # Elevação por curvatura da Terra (m)
folga = visada - (cota_obstaculo + curvatura)
R1 = zonas_de_fresnel(f, d1, d2, 1)[0]

print("\n--- Auditoria 2: Fresnel ---")
print(f"R1 = {R1:.2f} m (0,6*R1 = {0.6 * R1:.2f} m)")
print(f"Curvatura (k = 4/3) = {curvatura:.2f} m")
print(f"Folga = {folga:.2f} m ({folga / R1:.2f}*R1)")
print("Critério 0,6*R1:", "ATENDE" if folga >= 0.6 * R1 else "NÃO ATENDE")
