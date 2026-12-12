import os
import logging
from datetime import datetime, timedelta, timezone

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("cloudwatcher")

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_score, recall_score, f1_score


# -----------------------------------------------------------------------------
# Page setup and configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="CloudWatcher",
    page_icon="☁️",
    layout="wide",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
      [data-testid="stMetric"] {
        background: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.18);
        padding: 14px 16px;
        border-radius: 12px;
      }
      div[data-testid="stAlert"] {border-radius: 10px;}
      h1 {letter-spacing: -0.03em;}
    </style>
    """,
    unsafe_allow_html=True,
)
logger.info("CloudWatcher application started")
st.title("☁️ CloudWatcher")
st.caption("Cloud telemetry • Anomaly detection • AI-assisted investigation")
st.info(
    "This project demonstrates cloud-monitoring workflows with a local Moto "
    "CloudWatch simulation. It does not connect to live AWS infrastructure."
)


# -----------------------------------------------------------------------------
# Secrets and data sources
# -----------------------------------------------------------------------------
def get_secret(name, default=None):
    """Read a value from Streamlit secrets, then fall back to environment vars."""
    try:
        value = st.secrets.get(name, default)
        if value:
            return value
    except Exception:  # nosec B110
        pass
    return os.getenv(name, default)


def demo_data():
    """Return a deterministic sample dataset containing a labelled CPU spike."""
    rng = np.random.default_rng(17)
    times = pd.date_range(
        end=pd.Timestamp.now().floor("5min"),
        periods=72,
        freq="5min",
    )
    values = np.clip(rng.normal(34, 4, len(times)), 18, 48)
    labels = np.zeros(len(times), dtype=int)
    values[48:53] = [72, 84, 96, 91, 78]
    labels[48:53] = 1
    return pd.DataFrame(
        {"timestamp": times, "cpu": values, "actual_anomaly": labels}
    )


def aws_data(region, instance_id, hours):
    """Fetch EC2 CPU utilisation from CloudWatch."""
    import boto3

    end = datetime.now(timezone.utc)
    start = end - timedelta(hours=int(hours))

    access_key = get_secret("AWS_ACCESS_KEY_ID")
    secret_key = get_secret("AWS_SECRET_ACCESS_KEY")
    session_token = get_secret("AWS_SESSION_TOKEN")

    client_kwargs = {"region_name": region}
    if access_key and secret_key:
        client_kwargs["aws_access_key_id"] = access_key
        client_kwargs["aws_secret_access_key"] = secret_key
        if session_token:
            client_kwargs["aws_session_token"] = session_token

    cloudwatch = boto3.client("cloudwatch", **client_kwargs)
    response = cloudwatch.get_metric_statistics(
        Namespace="AWS/EC2",
        MetricName="CPUUtilization",
        Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
        StartTime=start,
        EndTime=end,
        Period=300,
        Statistics=["Average"],
    )

    points = response.get("Datapoints", [])
    if not points:
        return pd.DataFrame(columns=["timestamp", "cpu"])

    result = pd.DataFrame(
        [{"timestamp": point["Timestamp"], "cpu": point["Average"]}
         for point in points]
    )
    return result.sort_values("timestamp").reset_index(drop=True)


def moto_cloudwatch_data():
    """Publish and retrieve synthetic EC2 CPU metrics through Moto's CloudWatch API.

    Moto is a local AWS-service simulator. No AWS account, credentials, or billing
    are involved. The returned data is explicitly labelled as simulated.
    """
    try:
        import boto3
        from moto import mock_aws
    except ImportError as error:
        raise RuntimeError(
            "Moto is not installed. Run: pip install 'moto[cloudwatch]'"
        ) from error

    sample = demo_data()
    region = "ap-south-1"
    instance_id = "i-cloudwatcher-demo"

    # Create a temporary in-memory AWS-compatible environment for this request.
    with mock_aws():
        cloudwatch = boto3.client(
            "cloudwatch",
            region_name=region,
            aws_access_key_id="testing",
           aws_secret_access_key="testing",  # nosec B106
        )

        metric_data = []
        for row in sample.itertuples(index=False):
            metric_data.append({
                "MetricName": "CPUUtilization",
                "Dimensions": [{"Name": "InstanceId", "Value": instance_id}],
                "Timestamp": pd.Timestamp(row.timestamp).to_pydatetime(),
                "Value": float(row.cpu),
                "Unit": "Percent",
            })

        # CloudWatch PutMetricData accepts at most 1000 metrics per request.
        for start in range(0, len(metric_data), 1000):
            cloudwatch.put_metric_data(
                Namespace="AWS/EC2",
                MetricData=metric_data[start:start + 1000],
            )

        response = cloudwatch.get_metric_statistics(
            Namespace="AWS/EC2",
            MetricName="CPUUtilization",
            Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
            StartTime=pd.Timestamp(sample["timestamp"].min()).to_pydatetime()
                      - timedelta(minutes=1),
            EndTime=pd.Timestamp(sample["timestamp"].max()).to_pydatetime()
                    + timedelta(minutes=1),
            Period=300,
            Statistics=["Average"],
        )

    points = response.get("Datapoints", [])
    if not points:
        raise RuntimeError(
            "Moto CloudWatch returned no datapoints. Check the Moto installation."
        )

    result = pd.DataFrame([
        {"timestamp": point["Timestamp"], "cpu": point["Average"]}
        for point in points
    ]).sort_values("timestamp").reset_index(drop=True)

    # Match Moto's returned CloudWatch datapoint timestamps to the original
    # labelled samples. Normalize both sides to UTC first because Moto/AWS-style
    # responses may be timezone-aware while the generated sample timestamps
    # are timezone-naive. Use nearest 5-minute sample to tolerate period-boundary
    # timestamp alignment performed by GetMetricStatistics.
    sample_labels = sample[["timestamp", "actual_anomaly"]].copy()
    sample_labels["timestamp"] = pd.to_datetime(
        sample_labels["timestamp"], utc=True
    )
    result["timestamp"] = pd.to_datetime(result["timestamp"], utc=True)

    result = pd.merge_asof(
        result.sort_values("timestamp"),
        sample_labels.sort_values("timestamp"),
        on="timestamp",
        direction="nearest",
        tolerance=pd.Timedelta("150s"),
    )
    if result["actual_anomaly"].isna().any():
        raise RuntimeError(
            "Some simulated CloudWatch timestamps could not be matched to "
            "the labelled sample data. Reload the metrics and try again."
        )
    result["actual_anomaly"] = result["actual_anomaly"].astype(int)
    return result.reset_index(drop=True)


# -----------------------------------------------------------------------------
# Anomaly detection
# -----------------------------------------------------------------------------
def detect(df, method, threshold):
    result = df.copy()
    cpu = pd.to_numeric(result["cpu"], errors="coerce")

    if cpu.isna().any():
        result = result.loc[cpu.notna()].copy()
        cpu = pd.to_numeric(result["cpu"], errors="coerce")

    if method == "Threshold":
        result["anomaly"] = (cpu >= threshold).astype(int)
    elif method == "Z-score":
        mean = cpu.mean()
        std = cpu.std(ddof=0)
        z_score = (cpu - mean) / (std if std > 0 else 1)
        result["anomaly"] = (z_score.abs() >= 2.0).astype(int)
    else:
        model = IsolationForest(contamination=0.08, random_state=42)
        result["anomaly"] = (
            model.fit_predict(cpu.to_frame()) == -1
        ).astype(int)

    return result.reset_index(drop=True)


def compare_detectors(df, threshold):
    """Evaluate all configured detectors on the same labelled dataset."""
    if "actual_anomaly" not in df.columns:
        return pd.DataFrame()

    actual = pd.to_numeric(df["actual_anomaly"], errors="coerce").fillna(0).astype(int)
    rows = []
    for detector_name in ["Threshold", "Z-score", "Isolation Forest"]:
        predictions = detect(df, detector_name, threshold)["anomaly"].astype(int)
        rows.append({
            "Algorithm": detector_name,
            "Flagged readings": int(predictions.sum()),
            "Precision": precision_score(actual, predictions, zero_division=0),
            "Recall": recall_score(actual, predictions, zero_division=0),
            "F1 score": f1_score(actual, predictions, zero_division=0),
        })
    return pd.DataFrame(rows)


# -----------------------------------------------------------------------------
# AI explanation and evidence-based fallback
# -----------------------------------------------------------------------------
def fallback_text(latest, peak, average, count, flagged):
    if count:
        timestamps = ", ".join(
            str(value) for value in flagged["timestamp"].tail(5).tolist()
        ) or "none"
        return (
            "### What was observed\n\n"
            f"The selected window contains **{count} flagged reading(s)**. "
            f"The latest CPU reading is **{latest:.1f}%**, the average is "
            f"**{average:.1f}%**, and the peak is **{peak:.1f}%**.\n\n"
            f"Flagged timestamps (up to five): {timestamps}.\n\n"
            "### Possible explanations (not confirmed)\n\n"
            "- Increased application workload or incoming requests.\n"
            "- A resource-intensive background process.\n"
            "- A temporary workload spike.\n\n"
            "### What to check next\n\n"
            "- Compare request volume and application logs around the flagged timestamps.\n"
            "- Inspect processes running on the instance.\n"
            "- Compare with the same time period on previous days.\n\n"
            "### What cannot be concluded\n\n"
            "CPU metrics alone cannot establish the root cause. Check logs and "
            "process-level data before deciding on remediation."
        )

    return (
        "### What was observed\n\n"
        "No readings were flagged by the selected detector. "
        f"Latest CPU is **{latest:.1f}%** and the window average is "
        f"**{average:.1f}%**.\n\n"
        "### What to check next\n\n"
        "Continue monitoring and compare with historical behaviour. "
        "No anomaly does not guarantee that every part of the application is healthy."
    )


def explanation(df, flagged, provider, model_name):
    latest = float(df["cpu"].iloc[-1])
    peak = float(df["cpu"].max())
    average = float(df["cpu"].mean())
    flagged_count = int(df["anomaly"].sum())

    fallback = fallback_text(
        latest, peak, average, flagged_count, flagged
    )

    if provider != "Gemini":
        return fallback, None

    api_key = get_secret("GEMINI_API_KEY")
    if not api_key:
        return fallback, "Gemini API key not found. Showing the built-in explanation."

    flagged_timestamps = ", ".join(
        str(value) for value in flagged["timestamp"].tail(5).tolist()
    ) or "none"

    prompt = f"""You are a cautious cloud incident investigation assistant.
Use ONLY the evidence below. Do not invent logs, processes, traffic, deployments,
network events, or infrastructure details. Do not claim a root cause is confirmed.
Clearly label every possible cause as a hypothesis.
Use these sections: What was observed; Possible explanations (hypotheses);
What to check next; What cannot be concluded from these metrics.
If there is no anomaly, say so.

Evidence:
Metric: EC2 CPU utilization.
Latest reading: {latest:.1f}%.
Average in selected window: {average:.1f}%.
Peak: {peak:.1f}%.
Flagged points: {flagged_count}.
Flagged timestamps (maximum five): {flagged_timestamps}.
"""

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        generated_text = getattr(response, "text", None)
        if generated_text and generated_text.strip():
            return generated_text, None
        return fallback, "Gemini returned an empty response. Showing the built-in explanation."
    except Exception as error:
        return fallback, (
            f"Gemini request failed ({type(error).__name__}: {error}). "
            "Showing the built-in evidence-based explanation instead."
        )


# -----------------------------------------------------------------------------
# Sidebar controls
# -----------------------------------------------------------------------------
with st.sidebar:
    st.header("Data source")
    source = st.radio("Choose source", ["Demo dataset", "Simulated AWS CloudWatch (Moto)"])

    method = st.selectbox(
        "Anomaly detection method",
        ["Z-score", "Threshold", "Isolation Forest"],
    )
    threshold = st.slider("CPU threshold (%)", 50, 100, 80)

    st.divider()
    ai_provider = st.selectbox(
        "Explanation engine",
        ["Built-in evidence-based explanation", "Gemini API"],
        index=0,
    )
    gemini_model = st.text_input(
        "Gemini model",
        value="gemini-3.5-flash-lite",
        help="Use a model enabled for your Gemini API key.",
    )


# -----------------------------------------------------------------------------
# Load selected data source
# -----------------------------------------------------------------------------
if source == "Demo dataset":
    raw = demo_data()
    st.info(
        "Demo dataset: controlled sample CPU readings with known anomaly labels. "
        "No AWS account or cloud resources are used."
    )
else:
    st.subheader("Simulated AWS CloudWatch")
    st.info(
        "This mode uses Boto3 against Moto, a local AWS service simulator. "
        "It exercises CloudWatch-style PutMetricData and GetMetricStatistics calls "
        "without contacting AWS or creating billable resources."
    )
    if st.button("Load simulated CloudWatch metrics", type="primary"):
        try:
            with st.spinner("Publishing and retrieving metrics through simulated CloudWatch..."):
                st.session_state["moto_df"] = moto_cloudwatch_data()
            st.session_state["moto_loaded"] = True
        except Exception as error:
            st.error(f"Could not load simulated CloudWatch metrics: {error}")
            st.stop()

    if not st.session_state.get("moto_loaded"):
        st.warning("Click 'Load simulated CloudWatch metrics' to start the local simulation.")
        st.stop()

    raw = st.session_state["moto_df"]


# -----------------------------------------------------------------------------
# Analyse and display metrics
# -----------------------------------------------------------------------------
if raw.empty or len(raw) < 3:
    st.warning(
        "Not enough metric readings to analyse. Collect more data or use Demo dataset."
    )
    st.stop()

analysed = detect(raw, method, threshold)
if analysed.empty:
    st.warning("No valid CPU readings are available for analysis.")
    st.stop()

flagged = analysed[analysed["anomaly"] == 1]
latest = float(analysed["cpu"].iloc[-1])
average = float(analysed["cpu"].mean())
peak = float(analysed["cpu"].max())

metric1, metric2, metric3, metric4 = st.columns(4)
metric1.metric("Latest CPU", f"{latest:.1f}%")
metric2.metric("Window average", f"{average:.1f}%")
metric3.metric("Peak CPU", f"{peak:.1f}%")
metric4.metric("Flagged readings", str(len(flagged)))

st.subheader("CPU utilization over time")
fig = px.line(
    analysed,
    x="timestamp",
    y="cpu",
    markers=True,
    title="CPU utilization",
)
if not flagged.empty:
    fig.add_scatter(
        x=flagged["timestamp"],
        y=flagged["cpu"],
        mode="markers",
        marker={"size": 11, "symbol": "x"},
        name="Detected anomaly",
    )
st.plotly_chart(fig, width="stretch")

st.subheader("Anomaly investigation")
if not flagged.empty:
    st.error(
        f"{len(flagged)} reading(s) flagged by {method}. "
        "A flag is an investigation lead, not proof of failure."
    )
else:
    st.success(f"No anomaly flagged by {method} in this window.")

if "actual_anomaly" in analysed.columns:
    actual = analysed["actual_anomaly"].astype(int)
    predicted = analysed["anomaly"].astype(int)
    precision = precision_score(actual, predicted, zero_division=0)
    recall = recall_score(actual, predicted, zero_division=0)
    f1 = f1_score(actual, predicted, zero_division=0)

    st.subheader("Detection evaluation (labelled demo data)")
    eval1, eval2, eval3 = st.columns(3)
    eval1.metric("Precision", f"{precision:.2f}")
    eval2.metric("Recall", f"{recall:.2f}")
    eval3.metric("F1 score", f"{f1:.2f}")
    true_positive = int(((actual == 1) & (predicted == 1)).sum())
    false_positive = int(((actual == 0) & (predicted == 1)).sum())
    false_negative = int(((actual == 1) & (predicted == 0)).sum())
    with st.expander("View evaluation details"):
        detail1, detail2, detail3 = st.columns(3)
        detail1.metric("True positives", true_positive)
        detail2.metric("False positives", false_positive)
        detail3.metric("Missed anomalies", false_negative)
    st.caption(
        "These scores apply only to the controlled simulated dataset—not to live AWS incidents."
    )

    st.subheader("Algorithm comparison")
    comparison = compare_detectors(analysed, threshold)
    if not comparison.empty:
        best_row = comparison.sort_values("F1 score", ascending=False).iloc[0]
        st.caption(
            f"Best F1 score on this labelled sample: **{best_row['Algorithm']}** "
            f"({best_row['F1 score']:.2f}). This is a comparison on controlled data, "
            "not a guarantee of production performance."
        )
        comp_left, comp_right = st.columns([1, 1.2])
        with comp_left:
            st.dataframe(
                comparison.style.format({
                    "Precision": "{:.2f}", "Recall": "{:.2f}", "F1 score": "{:.2f}"
                }),
                hide_index=True,
                width="stretch",
            )
        with comp_right:
            comparison_long = comparison.melt(
                id_vars="Algorithm",
                value_vars=["Precision", "Recall", "F1 score"],
                var_name="Metric",
                value_name="Score",
            )
            comparison_fig = px.bar(
                comparison_long,
                x="Algorithm",
                y="Score",
                color="Metric",
                barmode="group",
                range_y=[0, 1],
                title="Detection quality by algorithm",
            )
            comparison_fig.update_layout(
                legend_title_text="",
                margin=dict(l=10, r=10, t=50, b=10),
            )
            st.plotly_chart(comparison_fig, width="stretch")


# -----------------------------------------------------------------------------
# Generate investigation report
# -----------------------------------------------------------------------------
st.subheader("AI-assisted explanation")
if st.button("Generate investigation explanation", type="primary", key="generate_investigation_explanation"):
    selected_provider = "Gemini" if ai_provider == "Gemini API" else "Built-in"
    with st.spinner("Generating investigation explanation..."):
        report, warning = explanation(
            analysed,
            flagged,
            selected_provider,
            gemini_model.strip(),
        )
    if warning:
        st.warning(warning)
    st.markdown(report)


# -----------------------------------------------------------------------------
# Metric table and CSV export
# -----------------------------------------------------------------------------
with st.expander("View metric data"):
    st.dataframe(analysed, width="stretch")
    csv_data = analysed.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download analysed metrics (CSV)",
        csv_data,
        file_name="cloudwatcher_metrics.csv",
        mime="text/csv",
    )

st.caption(
    "CloudWatcher: Moto simulates CloudWatch locally; it is not a live AWS connection. "
    "CPU metrics alone cannot prove root cause, and no infrastructure changes are made."
)