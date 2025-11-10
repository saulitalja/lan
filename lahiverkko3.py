import numpy as np
import matplotlib.pyplot as plt

# Laitemäärät (esim. verkon koko)
devices = np.linspace(10, 1000, 100)

# Mallit
linear = 0.1 * devices                     # normaali broadcastin kasvu
sublinear = 0.05 * np.sqrt(devices) * 10   # ARP-cachet vähentävät
exponential = 0.001 * np.exp(devices / 200)  # broadcast storm

# Piirretään graafi
plt.figure(figsize=(10, 6))
plt.plot(devices, linear, 'g-', label="Lineaarinen (normaali verkko)")
plt.plot(devices, sublinear, 'y--', label="Sub-lineaarinen (ARP cache)")
plt.plot(devices, exponential, 'r-', label="Eksponentiaalinen (broadcast storm)")

plt.title("Broadcast-viestien määrä vs. laitemäärä lähiverkossa")
plt.xlabel("Laitteiden määrä verkossa")
plt.ylabel("Broadcast-viestien määrä / s (suhteellinen)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
