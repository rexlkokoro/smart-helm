# 🪖 Smart-Helm: Underground Worker Gas Safety System

> An IoT-based Smart Helmet designed to detect Methane (CH₄) and Carbon
> Monoxide (CO) in underground mining environments and alert workers in
> real time.
<img width="941" height="388" alt="Screenshot 2026-02-28 104159" src="https://github.com/user-attachments/assets/610cef8e-1eb3-415b-b6fb-402e60d788b9" />
<img width="938" height="280" alt="Screenshot 2026-02-28 104235" src="https://github.com/user-attachments/assets/af7cf47f-664f-4d9b-aa8b-1b058308c7f0" />
<img width="934" height="430" alt="Screenshot 2026-02-28 104355" src="https://github.com/user-attachments/assets/31caba8b-0e23-4a78-9441-738a9a430d9f" />
<img width="1599" height="899" alt="image" src="https://github.com/user-attachments/assets/8a223c59-4827-4bab-97aa-a70526cc32b8" />

------------------------------------------------------------------------

## 🏆 Hackathon Project Overview

Smart-Helm is a personal atmospheric monitoring system built for
underground workers.\
Instead of duplicating existing structural monitoring systems, this
project focuses on **individual worker safety** by detecting invisible
and deadly gases before they reach dangerous levels.

### 🚨 Problem Statement

Underground mines face major risks from: - Methane (CH₄) explosions -
Carbon Monoxide (CO) poisoning - Poor ventilation and confined
atmospheres

Traditional systems monitor the environment globally.\
Smart-Helm ensures **each worker has personal gas-level awareness**.

------------------------------------------------------------------------

## 🚀 Key Features

✔ Methane (CH₄) Detection\
✔ Carbon Monoxide (CO) Detection\
✔ Real-Time Gas Monitoring\
✔ Threshold-Based Alert System\
✔ Buzzer + Visual LED Alerts\
✔ Serial Data Logging to PC\
✔ Expandable for WiFi / Surface Relay

------------------------------------------------------------------------

## 🧠 Why This Is a Strong Industrial Solution

1.  Focuses on the real underground threat: toxic gases\
2.  Reduces false positives (no motion-based noise)\
3.  Lower power consumption\
4.  Simpler and more reliable hardware\
5.  Works even with limited underground signal\
6.  Prevents methane explosion risks\
7.  Prevents carbon monoxide poisoning\
8.  Personal safety instead of only area monitoring\
9.  Scalable for industrial IoT systems\
10. Direct life-saving application

------------------------------------------------------------------------

## 🛠️ Hardware Components

-   ESP8266 / ESP32 Microcontroller\
-   MQ Gas Sensor (Methane & CO detection)\
-   Buzzer\
-   LED Indicator\
-   5V Power Supply / Battery\
-   Connecting Wires\
-   Helmet enclosure

------------------------------------------------------------------------

## 🔌 Circuit Connections

### MQ Gas Sensor → ESP

  MQ Sensor Pin   ESP Pin
  --------------- ------------------------
  VCC             5V
  GND             GND
  A0 (Analog)     A0
  D0 (Optional)   Digital Pin (optional)

------------------------------------------------------------------------

### Buzzer → ESP

  Buzzer Pin   ESP Pin
  ------------ --------------
  Positive     D5 (example)
  Negative     GND

------------------------------------------------------------------------

### LED → ESP

  LED Pin       ESP Pin
  ------------- ---------------------
  Anode (+)     D6 (example)
  Cathode (-)   GND (with resistor)

------------------------------------------------------------------------

## ⚙️ How It Works

1.  MQ sensor continuously samples air quality\
2.  ESP reads analog gas concentration\
3.  Gas level is compared with safety threshold\
4.  If threshold exceeded:
    -   Buzzer activates\
    -   LED turns on\
    -   Serial monitor logs alert\
5.  Data can be extended to cloud / surface monitoring system

------------------------------------------------------------------------

## 🖥️ Installation Guide

### 1️⃣ Clone the Repository

``` bash
git clone https://github.com/rexlkokoro/smart-helm.git
cd smart-helm
```

### 2️⃣ Install Required Libraries

Open Arduino IDE and install: - ESP8266 or ESP32 Board Package - Any
required WiFi libraries (if used)

### 3️⃣ Upload Firmware

1.  Connect ESP to PC via USB\
2.  Select correct board & COM port\
3.  Upload the firmware

### 4️⃣ Monitor Data

Open Serial Monitor to observe: - Gas concentration values\
- Alert triggers

------------------------------------------------------------------------

## 🧪 Testing Procedure

1.  Power the helmet\
2.  Observe baseline gas readings\
3.  Introduce test gas source carefully\
4.  Verify alert triggers above threshold\
5.  Confirm buzzer + LED activation

------------------------------------------------------------------------

## 📈 Future Improvements

-   Surface relay communication (LoRa / WiFi mesh)\
-   Cloud dashboard monitoring\
-   SMS emergency alerts\
-   Battery health monitoring\
-   Multi-sensor atmospheric array

------------------------------------------------------------------------

## 🏗️ System Architecture

    [ MQ Gas Sensor ]
            ↓
    [ ESP Microcontroller ]
            ↓
    [ Threshold Logic ]
            ↓
    [ Buzzer / LED Alert ]
            ↓
    [ Optional Data Relay to Surface ]

------------------------------------------------------------------------

## 👥 Team

- NoLemon

------------------------------------------------------------------------

## 📜 License

MIT License

------------------------------------------------------------------------

## 💡 Hackathon Pitch Line

"Smart-Helm protects underground workers from invisible killers by
providing real-time personal gas monitoring where it matters most --- on
the worker."
