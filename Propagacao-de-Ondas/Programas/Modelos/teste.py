import matplotlib.pyplot as plt
import numpy as np
import FSPL as mef

# Parâmetros do modelo
Pt = 1  # Potência transmitida (W)
Gt = 53  # Ganho da antena transmissora (linear)
Gr = 53  # Ganho da antena receptora (linear)
f = 5.2  # Frequência (MHz)
d = 13.62  # Distância (km)

potencia_recebida = mef.modelo_espaco_livre(Pt, Gt, Gr, f, d, em_db=False)

print("Potência recebida (dBW):", potencia_recebida)
