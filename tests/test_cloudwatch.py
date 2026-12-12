
import pandas as pd
from app import demo_data, detect, compare_detectors, moto_cloudwatch_data


def test_demo_data():
    df = demo_data()

    assert not df.empty
    assert {"timestamp", "cpu", "actual_anomaly"}.issubset(df.columns)
    assert len(df) == 72


def test_threshold_detection():
    df = pd.DataFrame({"cpu": [30, 60, 90]})

    result = detect(df, "Threshold", 80)

    assert result["anomaly"].tolist() == [0, 0, 1]


def test_zscore_detection():
    df = pd.DataFrame({"cpu": [30, 31, 32, 33, 34, 100]})

    result = detect(df, "Z-score", 80)

    assert result["anomaly"].iloc[-1] == 1


def test_detector_comparison():
    df = demo_data()

    result = compare_detectors(df, 80)

    assert len(result) == 3
    assert {"Algorithm", "Precision", "Recall", "F1 score"}.issubset(result.columns)


def test_moto_cloudwatch():
    df = moto_cloudwatch_data()

    assert not df.empty
    assert {"timestamp", "cpu", "actual_anomaly"}.issubset(df.columns)
    assert pd.api.types.is_numeric_dtype(df["cpu"])
    assert df["timestamp"].is_monotonic_increasing
