# Flight Delay Prediction in U.S. Domestic Flights (Big Data + ML)

[![Made with Python](https://img.shields.io/badge/Python-3.x-blue.svg)]()
[![Apache Spark](https://img.shields.io/badge/Apache%20Spark-MLlib-orange.svg)]()
[![CRISP–DM](https://img.shields.io/badge/Methodology-CRISP--DM-success.svg)]()

Scalable **Machine Learning project** to predict whether a flight will arrive **more than 15 minutes late**. The full pipeline follows the **CRISP–DM methodology**, using **distributed processing with Apache Spark**, and is evaluated with robust metrics (ROC AUC / PR AUC / F1). 💥

---

## 🔍 Problem & Objective

* **Type**: Binary classification (delay > 15 minutes).
* **Motivation**: Flight delays affect passengers, airlines, and airports with **multi-million dollar costs**. A predictive model can help in **planning and mitigation**.

---

## 🧱 Data & Scale

* **Volume**: \~**12 GB** and **100M+ records** with \~**29 columns** (date, airline, origin/destination, delay times, status, etc.).
* **Big Data Challenge**: heavy cleaning and need for distributed computing → **Spark** (executed in Google Colab).

> ⚠️ Full datasets **are not included** in the repo due to size/license. **Scripts** and **plots** are provided for analysis and context.

---

## 🧪 Methodology

* **CRISP–DM**: *Business Understanding → Data Understanding → Data Preparation → Modeling → Evaluation → Deployment*.
* **EDA**: analysis by month, weekday, and hour; delay histograms, distance vs delay, and heatmaps. (See `plots/` folder).

---

## ⚙️ Tech Stack

* **Apache Spark (MLlib)** for data preparation and modeling.
* **Python** (Pandas/Matplotlib for EDA) and **Google Colab** for scalable execution.

---

## 🧠 Model

* **Algorithm**: Logistic Regression (PySpark MLlib).
* **Features (examples)**: `Month`, `DayOfWeek`, `ScheduledHour`, `Distance`, `DepDelay`, `UniqueCarrier`, and top routes encoded (pipeline with *StringIndexer* + *OneHotEncoder*).
* **Output**: probability of delay >15 min + label based on optimal threshold.

---

## ✅ Results

* **ROC AUC**: **0.889**
* **PR AUC**: **0.781**
* **Optimal threshold**: **0.2427** for best balance
* **F1-score**: **0.7074** at that threshold

Predictions are **exported to CSV**, and the model is **saved for later re-use**.

---

## 📁 Repository Structure

```
.
├── src/                    # Project scripts and utilities
├── plots/                  # EDA and results visualizations
├── Modelo_prediccion.ipynb # Spark model notebook (Colab)
├── 03_*                    # Data preparation scripts (Spark and non-Spark)
├── check_*                 # Data verification scripts
└── README.md
```

> This repository includes `plots/`, `src/`, and `Modelo_prediccion.ipynb` to showcase the complete workflow.
