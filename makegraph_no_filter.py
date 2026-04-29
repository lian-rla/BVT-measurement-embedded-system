import matplotlib.pyplot as plt
import numpy as np

# Load log data
red = []
with open("./red.log", "r") as f:
    for r in f:
        red.append(int(r))

ir = []
with open("./ir.log", "r") as f:
    for r in f:
        ir.append(int(r))

ir_array = np.array(ir)
apg = np.diff(ir_array, n=2)  # 2차 도함수

# Plot data without filtering
fig, ax = plt.subplots(2, 1, figsize=(10, 12))

# Plot for raw PPG data
x_ir = np.arange(len(ir_array))
ax[0].plot(x_ir, ir_array, c="orange", label="Raw PPG Data")
ax[0].set_title("Raw PPG Data")
ax[0].legend(loc="best")

# Plot for raw APG data
x_apg = np.arange(len(apg))
ax[1].plot(x_apg, apg, c="green", label="Raw APG Data")
ax[1].set_title("Raw APG Data")
ax[1].legend(loc="best")


#x축 조절
ax[0].set_xlim(100, 500)
ax[1].set_xlim(100, 500)

# y축 조절
ax[0].set_ylim(170000, 190000)
ax[1].set_ylim(-500, 500)


# Adjust layout and display plots
plt.tight_layout()
plt.show()
