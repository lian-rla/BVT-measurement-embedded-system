# PPG 센서를 활용한 동맥경화 검사 시스템

[![Raspberry Pi](https://img.shields.io/badge/-Raspberry%20Pi-A22846?style=for-the-badge&logo=raspberrypi&logoColor=white)](https://github.com/raspberrypi)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://github.com/python/cpython)
[![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)](https://github.com/numpy/numpy)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge&logo=python&logoColor=white)](https://github.com/matplotlib/matplotlib)
[![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white)](https://github.com/scipy/scipy)
[![smbus2](https://img.shields.io/badge/smbus2-3775A9?style=for-the-badge&logo=pypi&logoColor=white)](https://github.com/kplindegaard/smbus2)
[![lgpio](https://img.shields.io/badge/lgpio-A22846?style=for-the-badge&logo=raspberrypi&logoColor=white)](https://github.com/joan2937/lg)

라즈베리 파이와 MAX30102(HW-605) PPG 센서를 이용한 **비침습적 동맥경화 검사 시스템**입니다.  
PPG 신호의 2차 미분인 APG(Acceleration Plethysmography)를 분석하여 AVI(Arterial Velocity Index)를 산출합니다.

---
## 1. 측정 원리 — PPG / VPG / APG

| 신호 | 설명 |
|---|---|
| **PPG** (Photoplethysmography) | 광혈류측정, 혈액의 체적 변화를 광학적으로 측정 |
| **VPG** (Velocity Plethysmography) | PPG의 1차 미분, 혈류 속도 |
| **APG** (Acceleration Plethysmography) | PPG의 2차 미분, 혈류 가속도 |

---

## 2. 하드웨어 구성 (Embedded System)

| 구성 요소 | 사양 |
|---|---|
| 메인보드 | Raspberry Pi |
| PPG 센서 모듈 | HW-605 (MAX30102 내장) |
| 통신 방식 | I2C (SDA/SCL) |
| 인터럽트 핀 | GPIO 4 |

### 배선 연결

![Embedded System Wiring](images/embedded_system.png)

```
HW-605 (MAX30102)    →    Raspberry Pi
VCC                  →    3.3V  (Pin 1)
SDA                  →    GPIO2 (Pin 3, SDA I2C)
SCL                  →    GPIO3 (Pin 5, SCL I2C)
INT                  →    GPIO4 (Pin 7)
GND                  →    Ground (Pin 6)
```

---

## 3. 소프트웨어 요구사항

### 운영체제
- Raspberry Pi OS
- I2C 인터페이스 활성화 필요 (`raspi-config` → Interface Options → I2C)

### Python 패키지 설치

```bash
pip install numpy matplotlib scipy smbus lgpio
```

| 패키지 | 용도 |
|---|---|
| `numpy` | 수치 연산, 배열 처리, 2차 미분 |
| `matplotlib` | PPG/APG 그래프 시각화 |
| `scipy` | 가우시안 필터 (신호 평활화) |
| `smbus` | I2C 통신 |
| `lgpio` | GPIO 인터럽트 제어 |

---

## 4. 파일 구조

```
.
├── max30102.py              # MAX30102 센서 드라이버 (I2C 통신, FIFO 읽기)
├── hrcalc.py                # 심박수(HR) 및 산소포화도(SpO2) 계산 알고리즘
├── hrdump.py                # 센서 데이터 수집 및 로그 저장 (1000 샘플)
├── makegraph(API).py        # APG 분석 + AVI 계산 + 그래프 출력 [메인 분석]
├── makegraph(PPG,APG).py    # PPG/APG 필터링 과정 시각화
├── makegraph(no filter).py  # 원시(Raw) PPG/APG 그래프 출력
├── ir.log                   # 수집된 IR LED 데이터 (hrdump.py 실행 후 생성)
├── red.log                  # 수집된 Red LED 데이터 (hrdump.py 실행 후 생성)
└── README.md
```

---

## 5. 사용 방법

### Step 1 — 데이터 수집

```bash
python hrdump.py
```

1000 샘플을 수집하여 `ir.log`, `red.log` 파일로 저장합니다.  
**측정 조건을 반드시 지켜주세요** (아래 측정 조건 참고).

### Step 2 — 신호 확인 (선택)

필터링 전후 신호를 확인하려면:

```bash
python "makegraph(no filter).py"    # 원시 신호 확인
python "makegraph(PPG,APG).py"      # 필터링 과정 확인
```

### Step 3 — 동맥경화도 분석

```bash
python "makegraph(API).py"
```

PPG 및 APG 그래프를 시각화하고, b점·d점을 자동 검출하여 **AVI** 값을 출력합니다.

---

## 6. 측정 조건

정확한 측정을 위해 아래 조건을 준수해야 합니다.

- **왼쪽 검지 손가락** 사용 (굽힘 X)
- 식사 후 약 **2시간** 경과 후 측정
- 손가락을 **심장과 같은 선상**에 위치
- 측정하는 동안 **움직임 금지**
- 센서에 손가락을 **고정**할 것

---

## 7. 알고리즘 상세

### 신호 처리 파이프라인

```
MAX30102 IR 신호 수집 (FIFO, 1000 샘플)
        ↓
이동평균 필터 (window=7) → 노이즈 제거된 PPG
        ↓
2차 미분 (np.diff, n=2) → Raw APG
        ↓
이동평균 필터 (window=3) → Low-pass Filtered APG
        ↓
가우시안 필터 (σ=1.5) → Smoothed APG
        ↓
b점, d점 검출 (주기=20, 오차범위=±5)
        ↓
b→d 기울기 계산 및 평균 → AVI
```

### 필터 윈도우 크기 산출 근거

PPG 이동평균 윈도우 크기 **7**은 아래 수식에서 도출됩니다:

$$\frac{\text{샘플링 주파수}}{\text{최대 심박수}} = \frac{25 \text{ Hz}}{200 \text{ BPM} / 60} \approx 7$$

### b, d 지점 검출

- **사이클 분할**: 길이 20 샘플, 오차범위 ±5 기준으로 각 심박 사이클 분리
- **b점**: `np.argmin(gradient)` → 음의 기울기가 가장 큰 지점 이후 최솟값
- **d점**: b점 이후 `gradient[i] > 0 and gradient[i-1] <= 0` 조건을 만족하는 첫 지점

### AVI 계산

```
slope = (d값 - b값) / (d인덱스 - b인덱스)
AVI = mean(slopes) × 10
```

불완전한 사이클(b 또는 d가 누락된 경우)은 계산에서 제외됩니다.

---
## 8. MAX30102 센서 설정

| 파라미터 | 설정값 | 설명 |
|---|---|---|
| I2C 주소 | `0x57` | 기본 주소 |
| 모드 | `0x03` | SpO2 모드 (Red + IR) |
| LED 전류 | `0x24` | ~7.2 mA |
| SpO2 설정 | `0x27` | 100 SPS, 18-bit |
| FIFO 설정 | `0x4F` | 평균 8 샘플 |
| 샘플링 주파수 | 25 Hz | — |

---

## 9. 참고 문헌

- Maxim Integrated, *MAX30102 High-Sensitivity Pulse Oximeter and Heart-Rate Sensor* Datasheet
- Takazawa, K. et al., "Assessment of Vasoactive Agents and Vascular Aging by the Second Derivative of Photoplethysmogram Waveform," *Hypertension*, 1998
- Bortolotto, L.A. et al., "Assessment of Vascular Aging and Atherosclerosis in Hypertensive Subjects: Second Derivative of Photoplethysmogram Versus Pulse Wave Velocity," *Am J Hypertens*, 2000
- Ahn, J.M., "New Aging Index Using Signal Features of Both Photoplethysmograms and Acceleration Plethysmograms," *Healthcare Informatics Research*, 23(1):53–59, 2017. DOI: [10.4258/hir.2017.23.1.53](https://doi.org/10.4258/hir.2017.23.1.53)
- FDA 510K Clinical Performance Testing (FibriCheck vs. Kardia)

---

