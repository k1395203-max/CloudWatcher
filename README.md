# CloudWatcher
### AI-Powered Cloud Monitoring and Anomaly Detection

CloudWatcher is a student mini-project that demonstrates a cloud-monitoring and incident-investigation workflow. It analyses CPU-utilisation metrics, identifies unusual patterns using machine-learning methods, and generates investigation guidance through a dashboard.

> **Important:** The current version uses **Moto to simulate AWS CloudWatch locally**. It does not connect to a live AWS account, create EC2 instances, or monitor real cloud infrastructure.

## Features

- **Two data sources:** a labelled demo dataset and locally simulated CloudWatch metrics.
- **CloudWatch-style workflow:** sends metric data with Boto3 `PutMetricData` and retrieves it with `GetMetricStatistics` through Moto.
- **Anomaly detection:** Threshold-based detection, Z-score, and Isolation Forest.
- **Evaluation:** Precision, Recall, F1-score, and evaluation details for labelled test data.
- **AI-assisted investigation:** Gemini API explanations when available, with a built-in evidence-based fallback.
- **Dashboard:** CPU metrics, time-series visualisation, anomaly indicators, investigation guidance, and metric table.
- **CSV export:** download the analysed metric data.

## Architecture

```text
Demo CPU data
     |
     +-----------------------------+
     |                             |
     v                             v
Demo dataset                Moto CloudWatch simulator
                                   ^
                                   | Boto3
                                   |
                            PutMetricData /
                         GetMetricStatistics
     |                             |
     +--------------+--------------+
                    |
                    v
             CPU metric readings
                    |
                    v
          Anomaly detection methods
       Threshold | Z-score | Isolation Forest
                    |
                    v
       Evaluation on labelled demo data
          Precision | Recall | F1-score
                    |
                    v
          Investigation explanation
        Gemini API or built-in fallback
                    |
                    v
             Streamlit dashboard
          Charts | Findings | CSV export
```

## Technology stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Dashboard | Streamlit |
| Data processing | pandas, NumPy |
| Visualisation | Plotly |
| Machine learning | scikit-learn |
| AWS API interaction | Boto3 |
| Local AWS service simulation | Moto (CloudWatch) |
| AI explanation | Google Gemini API (optional) |

## Run locally

### 1. Requirements

- Python 3.10 or later
- Git (optional)
- A Gemini API key only if you want to use Gemini explanations

No AWS account, EC2 instance, AWS access key, or AWS payment method is needed for the Moto simulation.

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure Gemini (optional)

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your_api_key_here"
```

Keep this file private. Do not commit it to GitHub. The built-in explanation fallback can be used when Gemini is not configured or temporarily unavailable.

### 5. Start the dashboard

```powershell
python -m streamlit run app.py
```

Open the local URL shown in the terminal, usually `http://localhost:8501`.

## How to use

1. Open the dashboard.
2. Choose **Demo dataset** or **Simulated AWS CloudWatch (Moto)**.
3. If using Moto, click **Load simulated CloudWatch metrics**.
4. Select Threshold, Z-score, or Isolation Forest.
5. Review the CPU chart, flagged readings, and evaluation metrics where labelled data is available.
6. Generate or review the investigation explanation.
7. Expand the metric table and download the CSV if required.

## Understanding the results

- **Precision:** Of the readings flagged by the detector, the proportion that were labelled anomalies.
- **Recall:** Of the labelled anomalies, the proportion detected by the detector.
- **F1-score:** The harmonic mean of precision and recall.
- **Flagged reading:** A point that the selected detector considers unusual. It is an investigation lead, not proof of a failure.

Evaluation scores apply to the controlled, labelled demo data. They should not be interpreted as real-world production performance.

## Limitations

- Moto simulates CloudWatch API behaviour locally; it is not live AWS monitoring.
- The application currently analyses CPU-utilisation sample data, not a complete set of production infrastructure metrics.
- CPU anomalies alone cannot establish root cause. Logs, application traces, memory, network, and disk metrics would be needed for deeper diagnosis.
- Gemini explanations depend on API availability and quota. The built-in fallback is available when Gemini cannot respond.
- The current application is a prototype intended for learning and demonstration, not production incident response.

## Future enhancements

- Add additional metrics such as memory, disk I/O, and network traffic.
- Support real AWS CloudWatch through an explicitly configured AWS account in a future version.
- Add configurable alert rules and time windows.
- Store historical investigations and compare incidents.
- Add authentication and role-based access before wider deployment.
- Improve model evaluation with larger, independently labelled datasets.

## Project status

**Mini-project MVP:** local dashboard with Moto-based CloudWatch simulation, anomaly detection, evaluation, investigation guidance, and CSV export.

## Security

Never commit API keys, `.streamlit/secrets.toml`, `.env` files, or local virtual environments. Use the hosting provider's secret-management feature if the application is deployed.
## Dashboard Preview

### Main Dashboard
![CloudWatcher Dashboard](screenshots/dashboard.png)

## Dashboard Preview

### Main Dashboard
![CloudWatcher Dashboard](screenshots/dashboard.png)

### Algorithm Comparison
![Algorithm Comparison](screenshots/algorithm-comparison.png)

### AI-Assisted Investigation
![Investigation Explanation](screenshots/investigation.png)

### Algorithm Comparison
![Algorithm Comparison](screenshots/algorithm-comparison.png)

### AI-Assisted Investigation
![Investigation Explanation](screenshots/investigation.png)
