from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime
from pydantic import BaseModel


class DurationMetrics(BaseModel):
    min: int
    max: int
    median: int
    mean: int
    p95: int
    standard_deviation: float


class WorkflowMetrics(BaseModel):
    name: str
    window_start: datetime
    window_end: datetime
    metrics: Dict[str, Any]
    success_rate: float
    total_runs: int
    successful_runs: int
    failed_runs: int
    throughput: float
    mttr: int  # Mean time to recovery in seconds
    total_credits_used: int
    duration_metrics: DurationMetrics


class JobMetrics(BaseModel):
    name: str
    window_start: datetime
    window_end: datetime
    success_rate: float
    total_runs: int
    successful_runs: int
    failed_runs: int
    total_credits_used: int
    duration_metrics: DurationMetrics


class ProjectInsights(BaseModel):
    project_slug: str
    org_slug: str
    workflows: List[WorkflowMetrics]
    retrieved_at: datetime


class FlakyTest(BaseModel):
    classname: str
    test_name: str
    job_name: str
    workflow_name: str
    flaky_runs: int
    total_runs: int
    pipeline_number: int


class TimeSeriesDataPoint(BaseModel):
    timestamp: datetime
    success_rate: float
    throughput: float
    duration_metrics: DurationMetrics
    total_credits_used: int