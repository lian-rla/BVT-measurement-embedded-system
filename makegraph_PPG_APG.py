
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import gaussian_filter1d

def moving_average(data, window_size):

    return np.convolve(data, np.ones(window_size) / window_size, mode='valid')

# load log data
red = []
with open("./red.log", "r") as f:
    for r in f:
        red.append(int(r))

ir = []
with open("./ir.log", "r") as f:
    for r in f:
        ir.append(int(r))

ir_array = np.array(ir)
apg = np.diff(ir_array, n=2)  # 2차 미분

# ppg 데이터 필터값 조절 (Low-pass filter)
window_size_ir = 7

# APG 데이터 필터값 조절 (Low-pass filter)
window_size_apg = 3
filtered_ir = moving_average(ir_array, window_size_ir)
filtered_apg = moving_average(apg, window_size_apg)

# APG 데이터 필터값 조절(gaussian filter)
gaussian_sigma = 1.5
smoothed_apg = gaussian_filter1d(filtered_apg, sigma = gaussian_sigma)

# x축 값 설정
x_ir_filtered = np.arange(len(filtered_ir))
x_apg_filtered = np.arange(len(filtered_apg))
x_smoothed_apg = np.arange(len(smoothed_apg))

fig, ax = plt.subplots(3, 1, figsize=(10, 12))
if len(ax) < 3:
    raise ValueError("subplots were not created as expectd.")

# PPG 그래프 + Low-pass filter
ax[0].plot(x_ir_filtered, filtered_ir, c="orange", label="PPG")
ax[0].set_title("PPG Data")
ax[0].legend(loc="best")

# Apg 그래프 + Low-pass filter
ax[1].plot(x_apg_filtered, filtered_apg, c="blue", label="Filtered APG")
ax[1].set_title("Low-pass Filtered Apg Data")
ax[1].legend(loc="best")

#Apg gaussian filter 그래프
ax[2].plot(x_smoothed_apg, smoothed_apg, c="green", label="2nd Filtered APG")
ax[2].set_title("2nd Filtered APG Data")
ax[2].legend(loc="best")

#x축 조절
ax[0].set_xlim(100, 500)
ax[1].set_xlim(100, 500)
ax[2].set_xlim(100, 500)

# y축 조절
ax[0].set_ylim(173000, 176000)
ax[1].set_ylim(-170, 170)
ax[2].set_ylim(-170, 170)

plt.tight_layout()
plt.show()
