# 💹 Way2Agribusiness Price Forecasting System

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-145D2D.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-00584C?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![ML-XGBoost](https://img.shields.io/badge/ML-XGBoost-F9A825?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://xgboost.readthedocs.io/)

A state-of-the-art agricultural price forecasting system. This project utilizes **XGBoost** for time-series prediction, served via a high-performance **FastAPI** microservice and integrated into a premium **Django** analytics dashboard.

---

## 🎯 Internship Task Alignment

This repository contains the complete solution for the **"AI Software Developer"** internship task. All 9 requirements have been meticulously addressed:

- **Task 2:** XGBoost Prediction Model implementation with detailed selection rationale.
- **Task 1:** Robust data cleaning (Handling missing values via interpolation & outliers via IQR).
- **Task 3:** Comprehensive model evaluation using **MAE**, **RMSE**, and **MAPE** metrics.
- **Task 4:** Data-driven business response strategies for inventory and pricing.
- **Task 5:** KPI-based effectiveness measurement (ROI, Inventory Turnover).
- **Task 6:** Production-ready deployment architecture using **Django**.
- **Task 7:** Real-time inference integration via **FastAPI** microservices.
- **Task 8:** Multi-platform API integration blueprint (Next.js & React Native).
- **Task 9:** Full MLOps lifecycle (Monitoring, Drift Detection, and Retraining).

> [!TIP]
> View the full technical breakdown in the [internship_task_solution.ipynb](./internship_task_solution.ipynb) notebook.

---

## 🏗️ System Architecture

```mermaid
graph TD
    subgraph "Frontend Layer"
        A[Django Dashboard] -->|REST API| B[FastAPI Inference]
    end
    
    subgraph "Machine Learning Layer"
        B -->|Load Model| C[XGBoost Engine]
        C -->|Prediction| B
    end
    
    subgraph "Data & MLOps"
        D[(Historical Data)] -->|Trains| C
        E[Monitoring Script] -->|Watch| B
        E -->|Drift Detected| F[Retrain Pipeline]
    end

    style A fill:#145D2D,color:#fff
    style B fill:#00584C,color:#fff
    style C fill:#F9A825,color:#000
```

---

## 📸 Interface Preview

<table style="width:100%">
  <tr>
    <th>Django Analytics Dashboard</th>
    <th>FastAPI Inference Engine (Swagger)</th>
  </tr>
  <tr>
    <td><img src="./assets/img/dashboard-preview.png" alt="Django Analytics Dashboard" width="100%"></td>
    <td><img src="./assets/img/api-preview.png" alt="FastAPI Inference Engine (Swagger)" width="100%"></td>
  </tr>
</table>

---

## 🛠️ Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.10+ and `pip` installed.

### 2. Environment Setup
```bash
# Install core dependencies
pip install django httpx fastapi uvicorn joblib statsmodels pandas numpy scikit-learn xgboost
```

### 3. Model Preparation
```bash
cd backend
python export_model.py  # Generates backend/model.pkl
```

### 4. Running the Services
Open two terminal windows:

**Terminal 1 (Backend API):**
```bash
cd backend
uvicorn main:app --reload --port 8001
```

**Terminal 2 (Frontend UI):**
```bash
cd frontend
python manage.py runserver 8000
```

---

## 🚀 API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/predict?months=12` | Returns future price forecast (JSON) |
| `GET` | `/history` | Returns historical price data for charting |
| `GET` | `/` | API Health Check |

---

## 📈 MLOps & Monitoring

The system includes built-in monitoring for **Data Drift** and **Model Performance** using:

- **Statistical Tests:** Kolmogorov-Smirnov test for feature distribution shifts.
- **Log Tracking:** Logging of MAE/RMSE for every live batch.
- **Auto-Retraining:** Triggering scripts to update the model when accuracy falls below the threshold.

---

## 🤝 Contact
**Uttam Kalsariya**  
- 📧 Email: [uttamkalsariya2@gmail.com](mailto:uttamkalsariya2@gmail.com)
- 🐙 GitHub: [@uttam-kalsariya](https://github.com/uttam-kalsariya)
- 💼 LinkedIn: [Uttam Kalsariya](https://www.linkedin.com/in/uttam-kalsariya/)
