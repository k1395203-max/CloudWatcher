
# CloudWatcher
### AI-Assisted Cloud Monitoring and Anomaly Detection

CloudWatcher is a Python-based monitoring prototype that demonstrates CPU metric analysis, anomaly detection, algorithm comparison and AI-assisted investigation through an interactive Streamlit dashboard.

## Features

- Demo CPU telemetry and simulated AWS CloudWatch data using Moto.
- Threshold, Z-score and Isolation Forest anomaly detection.
- Precision, Recall and F1-score comparison.
- Interactive Plotly visualizations.
- Optional Gemini-powered investigation explanations.
- Built-in evidence-based explanation fallback.
- CSV export of analysed metrics.
- Docker and Docker Compose containerization.
- Automated testing and security checks using GitHub Actions.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Dashboard | Streamlit |
| Data processing | Pandas, NumPy |
| Visualization | Plotly |
| Machine Learning | Scikit-learn |
| Cloud SDK | Boto3 |
| Cloud simulation | Moto |
| AI integration | Google Gemini API |
| Testing | Pytest |
| Security | Bandit, pip-audit, Gitleaks |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Hosting | Streamlit Community Cloud |

## Architecture

```text
Demo Dataset / Moto CloudWatch
              |
         Boto3 Interface
              |
       Data Processing
        Pandas / NumPy
              |
      Anomaly Detection
   Threshold / Z-score /
      Isolation Forest
              |
       Evaluation
      Precision / Recall
          / F1
              |
      Explanation Engine
       Gemini / Fallback
              |
       Streamlit Dashboard
          Plotly Charts
              |
          CSV Export
```

## Run Locally

1. Clone the repository:

```bash
git clone https://github.com/k1395203-max/CloudWatcher.git
cd CloudWatcher
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Start the application:

```bash
python -m streamlit run app.py
```

Open `http://localhost:8501`.

## Gemini Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key
```

Keep this file private and never commit it to GitHub.

Gemini is optional. The built-in explanation engine remains available without an API key.

## Run with Docker

Build and start:

```bash
docker compose up -d --build
```

Check container health:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs --tail 40
```

Monitor resource usage:

```bash
docker stats
```

Stop the application:

```bash
docker compose down
```

## Testing

Run automated tests:

```bash
python -m pytest tests/ -v
```

## Security Checks

Run Bandit:

```bash
python -m bandit -r app.py
```

Audit dependencies:

```bash
python -m pip_audit -r requirements.txt
```

Scan Git history for secrets using Gitleaks:

```bash
gitleaks git .
```

GitHub Actions automatically runs the configured tests and security checks on pushes and pull requests to `main`.

## Deployment

The application is deployed through Streamlit Community Cloud and its source code is maintained on GitHub.

Docker provides a separate local containerized deployment workflow.

## Important Limitation

The CloudWatch integration uses Moto to simulate AWS CloudWatch locally. This project does not connect to live AWS infrastructure or monitor real EC2 instances.

The anomaly explanations provide investigation guidance and do not establish the actual root cause.

## Future Enhancements

- Live AWS CloudWatch integration.
- Additional infrastructure metrics.
- Historical monitoring and alerting.
- Expanded anomaly detection and evaluation.

## Repository

GitHub: https://github.com/k1395203-max/CloudWatcher
