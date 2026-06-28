# 📡 Advanced Cellular Network Simulator

<div align="center">

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green.svg)
![Matplotlib](https://img.shields.io/badge/Visualization-Matplotlib-orange.svg)
![Wireless Networks](https://img.shields.io/badge/Domain-Mobile%20Communication-red.svg)
![License](https://img.shields.io/badge/License-MIT-brightgreen.svg)

**An Interactive Python-Based Cellular Network Planning and Frequency Reuse Simulator**

Visualize wireless cellular networks, analyze signal propagation, evaluate interference, compute SINR, and observe real-time handoff mechanisms.

</div>

---

# 📖 Overview

The **Advanced Cellular Network Simulator** is an educational and analytical desktop application developed using **Python** for studying the core principles of **Mobile Communication Systems (MCS)**.

The simulator models a realistic wireless cellular environment by generating a multi-cell hexagonal topology, assigning reusable frequency channels, simulating mobile user movement, estimating received signal strength, calculating interference, computing SINR, and detecting handoff events.

It provides an interactive graphical interface for understanding how modern cellular networks operate.

---

# 🎯 Objectives

The project aims to simulate major wireless communication concepts including:

- Cellular Network Planning
- Hexagonal Cell Structure
- Frequency Reuse
- Signal Propagation
- Path Loss Modeling
- Received Signal Strength (RSS)
- Co-channel Interference
- SINR Calculation
- Mobile User Mobility
- Base Station Selection
- Automatic Handoff

---

# ✨ Features

## 📡 Cellular Network Generation

- Automatic generation of hexagonal cellular topology
- Configurable number of cellular rings
- Dynamic base station deployment
- Realistic cellular geometry

---

## 📶 Frequency Reuse Planning

Implements frequency reuse using multiple frequency groups.

Example:

```
F1
F2
F3
```

Neighboring cells receive different frequencies to minimize interference while distant cells reuse the same channel.

---

## 🚶 Mobile User Simulation

A virtual mobile subscriber continuously moves across the network.

The simulator updates:

- User Position
- Connected Base Station
- RSS
- SINR
- Handoff Events

in real time.

---

## 📊 Signal Strength Estimation

Received Signal Strength is calculated using a logarithmic path loss model.

```
RSS = Tx Power − Path Loss
```

The simulation considers:

- Transmission Power
- Path Loss Exponent
- Reference Path Loss
- Distance between User and Base Station

---

## 📉 Path Loss Model

The simulator uses the logarithmic propagation model:

```
PL(d)

= PL₀ + 10n log₁₀(d)
```

Where

- PL₀ = Reference Path Loss
- n = Path Loss Exponent
- d = Distance

---

## ⚡ SINR Analysis

Signal-to-Interference-plus-Noise Ratio is calculated using

```
SINR

= Signal Power
  ----------------------------
  Interference + Noise
```

The simulator dynamically evaluates communication quality.

---

## 📡 Co-channel Interference

Interference is generated only from base stations using the **same frequency group**.

This demonstrates one of the most important concepts in cellular communication systems.

---

## 🔄 Automatic Handoff

Whenever another base station provides stronger RSS,

the simulator automatically performs

- Base Station Switching
- Handoff Counting
- Serving Cell Update

---

## 📈 Network Dashboard

Real-time display of

- Current Serving Cell
- RSS
- SINR
- Interference
- Number of Handoffs
- Frequency Group

---

## 🌐 Topology Visualization

Graphical display of

- Hexagonal Cells
- Base Stations
- Mobile User
- Frequency Reuse Pattern
- Serving Cell
- Signal Links

---

# 🏗 Project Architecture

```
                    User Movement
                          │
                          ▼
                 Distance Calculation
                          │
                          ▼
                  Path Loss Estimation
                          │
                          ▼
               Received Signal Strength
                          │
                          ▼
            Best Base Station Selection
                          │
                          ▼
      Interference + Noise Computation
                          │
                          ▼
                 SINR Calculation
                          │
                          ▼
              Handoff Decision Engine
                          │
                          ▼
               Graphical Visualization
```

---

# 🧠 Core Simulation Components

## Cellular Topology

Generates

- Multi-ring cellular network
- Hexagonal layout
- Base station coordinates

---

## Frequency Assignment

Implements

```
F1
F2
F3
```

Frequency reuse algorithm.

---

## Radio Propagation

Uses

- Reference Path Loss
- Distance-dependent attenuation
- Configurable path loss exponent

---

## Mobility Engine

The user moves on a circular trajectory

```
x = r cos θ

y = r sin θ
```

simulating continuous mobility.

---

## RSS Engine

Computes received signal power from every base station.

The strongest signal becomes the serving cell.

---

## Interference Engine

Adds received powers from

only co-channel base stations.

---

## SINR Engine

Evaluates communication quality.

Higher SINR

→ Better connection quality.

---

## Handoff Engine

Switches serving base station whenever

```
RSS(new)

>

RSS(current)
```

---

# ⚙ Default Simulation Parameters

| Parameter | Value |
|------------|--------|
| Cell Radius | 0.8 km |
| Rings | 2 |
| Transmission Power | 43 dBm |
| Noise Floor | -100 dBm |
| Reference Path Loss | 30 dB |
| Path Loss Exponent | 3 |
| Minimum Distance | 0.05 km |
| Frequency Groups | 3 |

---

# 🛠 Technologies Used

- Python
- Tkinter
- Matplotlib
- NumPy
- Dataclasses
- Object-Oriented Programming

---

# 📂 Project Structure

```
Advanced-Cellular-Network-Simulator/

│
├── main.py
├── simulator_core.py
├── README.md
├── requirements.txt
├── .gitignore
└── screenshots/
      └── application.png
```

# 📊 Simulation Outputs

The simulator displays

- Connected Base Station
- RSS (dBm)
- SINR (dB)
- Interference (dBm)
- Frequency Group
- Number of Handoffs
- User Position
- Cellular Topology

---

# 📚 Applications

- Mobile Communication Systems Laboratory
- Wireless Network Education
- Cellular Network Planning
- Frequency Reuse Demonstration
- Signal Propagation Analysis
- Engineering Projects
- Research Demonstrations

---

# 🔮 Future Enhancements

- 5G NR Simulation
- Massive MIMO
- Beamforming
- OFDMA Resource Allocation
- Adaptive Power Control
- Shadow Fading
- Rayleigh/Rician Fading
- LTE Handover Algorithms
- AI-based Cell Selection
- Machine Learning Traffic Prediction

---

# 👩‍💻 Author

**Rudrayani Adichwal**

# 📄 License

This project is released under the MIT License.