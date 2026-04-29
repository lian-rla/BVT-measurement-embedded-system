
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import gaussian_filter1d

def moving_average(data, window_size):
    return np.convolve(data, np.ones(window_size) / window_size, mode='valid')

# 주어진 조건과 오차 범위를 기준으로 b와 d 지점 식별
def identify_b_d_by_cycles(smoothed_apg, x_values, cycle_length, error_margin):
    b_points = []
    d_points = []

    for cycle_start in range(0, len(smoothed_apg), cycle_length):
        cycle_end = min(cycle_start + cycle_length + error_margin, len(smoothed_apg))
        cycle_data = smoothed_apg[max(0, cycle_start - error_margin):cycle_end]
        cycle_x = x_values[max(0, cycle_start - error_margin):cycle_end]

        # b 지점 식별 : 가장 큰 음의 변화
        if len(cycle_data) < 2:
            continue

        gradient = np.diff(cycle_data)
        largest_drop_start = np.argmin(gradient)  # 음의 기울기가 가장 큰 지점
        b_index_within_cycle = largest_drop_start + np.argmin(cycle_data[largest_drop_start:])
        b_index = max(0, cycle_start - error_margin) + b_index_within_cycle
        b_value = smoothed_apg[b_index]
        b_points.append((b_index, b_value))

        # d 지점 식별: b 이후 첫 번째 기울기 변화가 음수에서 양수로 바뀌는 지점
        for i in range(b_index_within_cycle + 1, len(gradient)):
            if gradient[i] > 0 and gradient[i - 1] <= 0:
                d_index_within_cycle = i
                d_index = max(0, cycle_start - error_margin) + d_index_within_cycle
                d_value = smoothed_apg[d_index]
                d_points.append((d_index, d_value))
                break

    return b_points, d_points

# b와 d 점 사이의 기울기와 그 평균 계산
def calculate_slopes_and_average(b_points, d_points, start_index):
    slopes = []
    for b, d in zip(b_points, d_points):
        if b[0] >= start_index and d[0] > b[0]:  # 100번째 이후에 사이클이 시작되는지 확인
            slope = (d[1] - b[1]) / (d[0] - b[0])
            slopes.append(slope)

    # 불완전한 사이클(b 또는 d가 누락된 경우)을 필터링
    complete_slopes = [slope for b, d, slope in zip(b_points, d_points, slopes) if b and d]

    average_slope = np.mean(complete_slopes) if complete_slopes else 0
    return complete_slopes, average_slope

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

# ppg 데이터 필터값 조절 (Low-pass filter)
window_size_ir = 7
filtered_ir = moving_average(ir_array, window_size_ir)

# APG 데이터 필터값 조절 (Low-pass filter + gaussian filter)
window_size_apg = 3  
filtered_apg = moving_average(apg, window_size_apg)
gaussian_sigma = 1.5  
smoothed_apg = gaussian_filter1d(filtered_apg, sigma=gaussian_sigma)

# 정의된 조건을 기반으로 b와 d 지점 식별
cycle_length = 20  # 데이터 주기 : 20
error_margin = 5  # 주기 오차범위 : +-5
x_smoothed_apg = np.arange(len(smoothed_apg))
b_points, d_points = identify_b_d_by_cycles(smoothed_apg, x_smoothed_apg, cycle_length, error_margin)

# 100번째 데이터 지점부터 기울기와 그 평균을 계산
start_index = 100
slopes, average_slope = calculate_slopes_and_average(b_points, d_points, start_index)
print(f"Average slope from index : {average_slope:.3f}")

# Plot data
fig, ax = plt.subplots(2, 1, figsize=(10, 12))

# Plot for PPG (a[0])
x_ir_filtered = np.arange(len(filtered_ir))
ax[0].plot(x_ir_filtered, filtered_ir, c="orange", label="PPG Data")
ax[0].set_title("PPG Data")
ax[0].legend(loc="best")

# Plot for APG Data with b and d Points (a[2])
ax[1].plot(x_smoothed_apg, smoothed_apg, c="green", label="APG Data")
if b_points:
    b_index, b_value = b_points[0]  # Use the first b point for label
    ax[1].scatter(b_index, b_value, color='blue', label='b (peak)', zorder=5)
if d_points:
    d_index, d_value = d_points[0]  # Use the first d point for label
    ax[1].scatter(d_index, d_value, color='red', label='d (Peak)', zorder=5)
ax[1].scatter([b[0] for b in b_points], [b[1] for b in b_points], color='blue', zorder=5)
ax[1].scatter([d[0] for d in d_points], [d[1] for d in d_points], color='red', zorder=5)
ax[1].annotate(f"AVI(Arterial Stiffness): {(average_slope*10):.3f}", xy=(0.7, 0.9), xycoords="axes fraction", fontsize=12, color="red")
ax[1].set_title("APG Data with b and d Points")
ax[1].legend(loc="best")

#x축 조절
ax[0].set_xlim(100, 500)
ax[1].set_xlim(100, 500)

# y축 조절
ax[0].set_ylim(140000, 160000)
ax[1].set_ylim(-900, 900)


# Adjust layout and display plots
plt.tight_layout()
plt.show()