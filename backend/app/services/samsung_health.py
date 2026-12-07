import csv
import io
import math
from dataclasses import dataclass
from datetime import UTC, datetime

START_TIME_COLUMN = "com.samsung.health.heart_rate.start_time"
TIME_OFFSET_COLUMN = "com.samsung.health.heart_rate.time_offset"
HEART_RATE_COLUMN = "com.samsung.health.heart_rate.heart_rate"
SOURCE_NAME = "Samsung Health"


class HealthDataCsvError(ValueError):
    pass


@dataclass(frozen=True)
class ParsedHealthMetric:
    metric_type: str
    measured_at: datetime
    value: float
    source: str


def parse_samsung_health_csv(raw_csv: bytes) -> list[ParsedHealthMetric]:
    try:
        text = raw_csv.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HealthDataCsvError("CSV must be UTF-8 encoded") from exc

    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        type_row = next(reader)
        headers = [header.strip() for header in next(reader)]
    except StopIteration as exc:
        raise HealthDataCsvError(
            "CSV must contain a metric type row and a header row",
        ) from exc
    except csv.Error as exc:
        raise HealthDataCsvError("CSV format is invalid") from exc

    if not type_row or not type_row[0].strip():
        raise HealthDataCsvError("CSV metric type is missing")

    metric_type = type_row[0].strip().rsplit(".", 1)[-1]
    if metric_type != "heart_rate":
        raise HealthDataCsvError(f"Unsupported metric type: {metric_type}")

    try:
        start_time_index = headers.index(START_TIME_COLUMN)
        time_offset_index = headers.index(TIME_OFFSET_COLUMN)
        heart_rate_index = headers.index(HEART_RATE_COLUMN)
    except ValueError as exc:
        raise HealthDataCsvError("CSV is missing required heart-rate columns") from exc

    metrics: list[ParsedHealthMetric] = []
    try:
        for row in reader:
            try:
                start_time = row[start_time_index].strip()
                time_offset = row[time_offset_index].strip()
                value = float(row[heart_rate_index].strip())
                if not time_offset.startswith("UTC") or len(time_offset) == 3:
                    continue
                measured_at = datetime.fromisoformat(
                    f"{start_time}{time_offset[3:]}",
                ).astimezone(UTC)
                if not math.isfinite(value):
                    continue
            except (IndexError, ValueError):
                continue

            metrics.append(
                ParsedHealthMetric(
                    metric_type=metric_type,
                    measured_at=measured_at,
                    value=value,
                    source=SOURCE_NAME,
                ),
            )
    except csv.Error as exc:
        raise HealthDataCsvError("CSV format is invalid") from exc

    return metrics
