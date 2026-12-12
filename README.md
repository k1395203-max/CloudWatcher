# CloudWatcher

### Cloud Telemetry | Anomaly Detection | AI-Assisted Investigation

CloudWatcher is a Streamlit-based monitoring prototype that demonstrates cloud-monitoring workflows using sample CPU telemetry, anomaly-detection techniques, algorithm comparison, and AI-assisted investigation explanations.

It provides an interactive dashboard to inspect CPU utilisation, identify unusual readings, compare detection methods, and generate investigation-style explanations based on the selected data.

> **Important:** The CloudWatch integration in this project is a local simulation using Moto. The application does not connect to live AWS infrastructure or monitor real EC2 instances. The demo dataset uses controlled sample CPU readings with known anomaly labels.

---

## Table of Contents

1. Project Overview
2. Problem Statement
3. Key Features
4. Application Screenshots
5. System Workflow
6. Anomaly Detection Methods
7. Technology Stack
8. Installation and Setup
9. Running with Docker
10. Testing and Security
11. AI-Assisted Investigation
12. Deployment
13. Project Structure
14. Current Scope and Limitations
15. Future Enhancements

---

## 1. Project Overview

CloudWatcher demonstrates how monitoring data can be analysed through an interactive dashboard.

Users can select a data source, choose an anomaly-detection method, configure a CPU threshold, review performance metrics, compare detection algorithms, and generate AI-assisted investigation explanations.

The project combines monitoring visualisation, anomaly detection, algorithm evaluation, and AI-assisted analysis with software-engineering practices such as automated testing, containerisation, continuous integration, logging, and security scanning.

## 2. Problem Statement

Unusual resource utilisation can indicate unexpected workload behaviour or potential performance issues.

Analysing raw metric readings manually can make it difficult to identify unusual patterns and investigate their possible causes.

CloudWatcher demonstrates a monitoring workflow that helps users:

- Visualise CPU utilisation over time.
- Identify unusual CPU readings.
- Compare different anomaly-detection algorithms.
- Evaluate detection performance using standard metrics.
- Generate investigation explanations and recommended checks.

## 3. Key Features

### Interactive Monitoring Dashboard

- Demo dataset containing controlled CPU readings.
- Local simulated CloudWatch data source using Moto.
- Latest CPU utilisation.
- Average CPU utilisation within the selected window.
- Peak CPU utilisation.
- Number of flagged readings.
- CPU utilisation visualisation over time.
- Configurable CPU threshold.

### Anomaly Detection

CloudWatcher implements three anomaly-detection approaches:

- Threshold-based detection.
- Z-score detection.
- Isolation Forest.

The selected algorithm identifies unusual readings and highlights potential anomalies in the dashboard.

### Algorithm Comparison

The application compares the performance of the three detection methods using:

- Number of flagged readings.
- Precision.
- Recall.
- F1-score.

The results are displayed using a comparison table and visual chart.

### AI-Assisted Investigation

- Optional Gemini API integration.
- Built-in evidence-based explanation engine.
- Structured investigation explanations.
- Identification of observed metric behaviour.
- Possible explanations for unusual readings.
- Suggested checks for further investigation.

### Software Engineering Improvements

- Docker containerisation.
- Docker Compose configuration.
- Automated testing using Pytest.
- Continuous integration using GitHub Actions.
- Code security scanning using Bandit.
- Dependency vulnerability checking using pip-audit.
- Secret detection using Gitleaks.
- Application logging.
- Docker container health checks.
- Updated project documentation.

## 4. Application Screenshots

### Main Dashboard

The main dashboard provides data-source selection, anomaly-detection controls, CPU summary metrics, and a CPU utilisation graph.

![CloudWatcher Dashboard](assets/dashboard-overview.png)

### Algorithm Comparison

The comparison section displays the performance of Threshold, Z-score, and Isolation Forest using flagged readings, precision, recall, and F1-score.

![Algorithm Comparison](assets/algorithm-comparison.png)

### AI-Assisted Investigation

The investigation section generates explanations based on observed readings, possible causes, and recommended checks.

These explanations support investigation and should not be treated as confirmation of an actual infrastructure incident.

![AI-Assisted Investigation](assets/ai-investigation.png)

## 5. System Workflow

The application follows this general workflow:

```text
Demo Dataset / Moto Simulation
              |
              v
       CPU Metric Readings
              |
              v
      Anomaly Detection
              |
              v
       Flagged Readings
              |
       +------+------+
       |             |
       v             v
Algorithm         Investigation
Comparison        Explanation
       |             |
       +------+------+
              |
              v
      Streamlit Dashboard
```

The data source provides CPU readings, the selected detection algorithm identifies unusual observations, and the comparison module evaluates the available methods against labelled sample data.

## 6. Anomaly Detection Methods

| Algorithm | Description |
|---|---|
| Threshold | Flags CPU readings that exceed the configured threshold. |
| Z-score | Identifies readings that are statistically distant from the sample mean. |
| Isolation Forest | Uses an unsupervised machine-learning approach to identify observations that are easier to isolate from the remaining data. |

### Evaluation Metrics

**Precision:** Measures how many of the flagged readings were actual labelled anomalies.

**Recall:** Measures how many of the actual labelled anomalies were successfully identified.

**F1-score:** Represents the harmonic mean of precision and recall.

The displayed evaluation results are calculated using controlled labelled sample data and do not guarantee equivalent performance on production telemetry.

## 7. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive dashboard |
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| Plotly | Interactive visualisations |
| Scikit-learn | Machine-learning algorithms |
| Boto3 | AWS SDK interface |
| Moto | Local CloudWatch simulation |
| Gemini API | AI-assisted investigation explanations |
| Pytest | Automated testing |
| Docker | Application containerisation |
| Docker Compose | Container management |
| GitHub Actions | Continuous integration |
| Bandit | Python security scanning |
| pip-audit | Dependency vulnerability scanning |
| Gitleaks | Secret detection |

## 8. Installation and Setup

### Prerequisites

- Python 3.12 recommended.
- Git.
- Visual Studio Code or another code editor.
- Docker Desktop (for Docker execution).

### Step 1: Clone the Repository

```bash
git clone https://github.com/k1395203-max/CloudWatcher.git
cd CloudWatcher
```

### Step 2: Create a Virtual Environment

For Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

For macOS and Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Gemini (Optional)

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

Keep this file private and never commit API credentials to GitHub.

Gemini integration is optional. The built-in explanation engine remains available without an API key.

### Step 5: Run the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal, normally:

```text
http://localhost:8501
```

## 9. Running with Docker

Make sure Docker Desktop is running.

### Build and Start

```bash
docker compose up -d --build
```

### Access the Application

```text
http://localhost:8501
```

### Check Container Status

```bash
docker compose ps
```

### View Application Logs

```bash
docker compose logs -f
```

### Monitor Container Resources

```bash
docker stats --no-stream
```

### Stop the Application

```bash
docker compose down
```

Docker Compose uses the project configuration to build and run the application in a container.

## 10. Testing and Security

CloudWatcher includes automated testing and security checks to improve application reliability.

### Automated Testing

Pytest is used to test important application functionality, including:

- Demo data generation.
- Threshold-based anomaly detection.
- Z-score detection.
- Algorithm comparison.
- Moto CloudWatch simulation.

Run the tests using:

```bash
python -m pytest tests/ -v
```

The latest recorded test execution completed with five passing tests.

### Security Checks

**Bandit**

Scans Python source code for common security issues.

```bash
python -m bandit -r app.py
```

**pip-audit**

Checks installed project dependencies for known vulnerabilities.

```bash
python -m pip_audit -r requirements.txt
```

**Gitleaks**

Scans the repository for accidentally exposed secrets and credentials.

These checks are also integrated into the GitHub Actions workflow.

### Continuous Integration

GitHub Actions automatically runs the configured testing and security workflow when changes are pushed to the main branch or a pull request is created.

This helps identify issues during development before changes are integrated.

## 11. AI-Assisted Investigation

CloudWatcher supports two explanation methods:

**Built-in Evidence-Based Explanation**

Uses the selected readings and calculated values to generate a structured explanation.

**Gemini API**

Uses the configured Gemini model to generate an AI-assisted investigation explanation.

The explanation is organised around:

- What was observed.
- Possible explanations.
- What to check next.

AI-generated explanations are investigative hypotheses based on the supplied data. They are not proof of an actual infrastructure event and should be independently verified.

## 12. Deployment

The application is hosted using Streamlit Community Cloud.

**Live Application:**

https://cloudwatcher-ai.streamlit.app/

**GitHub Repository:**

https://github.com/k1395203-max/CloudWatcher

The hosted Streamlit application and local Docker deployment are separate deployment methods.

Streamlit Community Cloud deploys the application from its connected GitHub repository, while Docker Compose is used to run the application in a container.

## 13. Project Structure

```text
CloudWatcher/
|
|-- .github/
|   |-- workflows/
|       |-- tests.yml
|
|-- assets/
|   |-- dashboard-overview.png
|   |-- algorithm-comparison.png
|   |-- ai-investigation.png
|
|-- tests/
|   |-- test_cloudwatch.py
|
|-- app.py
|-- requirements.txt
|-- requirements-dev.txt
|-- Dockerfile
|-- docker-compose.yml
|-- .dockerignore
|-- .gitignore
|-- README.md
```

## 14. Current Scope and Limitations

- The project uses a demo dataset and a local Moto-based CloudWatch simulation.
- It does not connect to live AWS infrastructure or monitor real EC2 instances.
- CPU readings are sample or simulated telemetry, not measurements from an actual cloud account.
- Algorithm evaluation is based on controlled labelled sample data.
- Gemini explanations may require human verification.
- The current monitoring dashboard primarily focuses on CPU utilisation.

## 15. Future Enhancements

The following features may be considered in future versions:

- Monitoring additional system metrics such as memory, disk, and network utilisation.
- Persistent storage for historical monitoring data.
- Configurable notification and alert delivery.
- Additional datasets for anomaly-detection evaluation.
- A separate backend API using FastAPI.
- Expanded analytical and visualisation capabilities.

These enhancements are not included in the current Phase 2 implementation.

---

## Project Status

**Phase 2 – Final Implementation**

CloudWatcher combines an interactive monitoring prototype with anomaly detection, algorithm comparison, optional AI-assisted investigation, automated testing, continuous integration, security scanning, application logging, containerisation, and technical documentation.

The current implementation represents the final scope of the academic mini-project.

---

**Academic Mini Project**