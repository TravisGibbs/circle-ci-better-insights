import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
import pandas as pd
from .models import ProjectInsights, WorkflowMetrics, JobMetrics, FlakyTest


class DataStorage:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        # Create subdirectories
        (self.data_dir / "raw").mkdir(exist_ok=True)
        (self.data_dir / "processed").mkdir(exist_ok=True)
        (self.data_dir / "exports").mkdir(exist_ok=True)

    def save_project_insights(self, insights: ProjectInsights) -> str:
        """Save project insights to JSON file."""
        timestamp = insights.retrieved_at.strftime("%Y%m%d_%H%M%S")
        filename = f"{insights.project_slug.replace('/', '_')}_{timestamp}.json"
        filepath = self.data_dir / "raw" / filename

        # Convert to dict for JSON serialization
        data = {
            "project_slug": insights.project_slug,
            "org_slug": insights.org_slug,
            "retrieved_at": insights.retrieved_at.isoformat(),
            "workflows": [self._workflow_to_dict(w) for w in insights.workflows]
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)

        return str(filepath)

    def save_workflow_jobs(self, project_slug: str, workflow_name: str,
                          jobs: List[JobMetrics], timestamp: Optional[datetime] = None) -> str:
        """Save workflow job metrics to JSON file."""
        if timestamp is None:
            timestamp = datetime.now()

        timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S")
        filename = f"{project_slug.replace('/', '_')}_{workflow_name}_{timestamp_str}_jobs.json"
        filepath = self.data_dir / "raw" / filename

        data = {
            "project_slug": project_slug,
            "workflow_name": workflow_name,
            "retrieved_at": timestamp.isoformat(),
            "jobs": [self._job_to_dict(j) for j in jobs]
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)

        return str(filepath)

    def save_flaky_tests(self, project_slug: str, flaky_tests: List[FlakyTest],
                        timestamp: Optional[datetime] = None) -> str:
        """Save flaky tests to JSON file."""
        if timestamp is None:
            timestamp = datetime.now()

        timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S")
        filename = f"{project_slug.replace('/', '_')}_{timestamp_str}_flaky_tests.json"
        filepath = self.data_dir / "raw" / filename

        data = {
            "project_slug": project_slug,
            "retrieved_at": timestamp.isoformat(),
            "flaky_tests": [test.dict() for test in flaky_tests]
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)

        return str(filepath)

    def save_recent_failures(self, project_slug: str, failures: List[Dict[str, Any]],
                           timestamp: Optional[datetime] = None) -> str:
        """Save recent failure data to JSON file."""
        if timestamp is None:
            timestamp = datetime.now()

        timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S")
        filename = f"{project_slug.replace('/', '_')}_{timestamp_str}_failures.json"
        filepath = self.data_dir / "raw" / filename

        data = {
            "project_slug": project_slug,
            "retrieved_at": timestamp.isoformat(),
            "failure_count": len(failures),
            "failures": failures
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)

        return str(filepath)

    def load_project_insights(self, filepath: str) -> ProjectInsights:
        """Load project insights from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)

        workflows = []
        for w_data in data['workflows']:
            workflow = self._dict_to_workflow(w_data)
            workflows.append(workflow)

        return ProjectInsights(
            project_slug=data['project_slug'],
            org_slug=data['org_slug'],
            workflows=workflows,
            retrieved_at=datetime.fromisoformat(data['retrieved_at'])
        )

    def export_to_csv(self, project_slug: str, output_type: str = "workflows") -> str:
        """Export data to CSV format."""
        if output_type == "workflows":
            return self._export_workflows_to_csv(project_slug)
        elif output_type == "jobs":
            return self._export_jobs_to_csv(project_slug)
        elif output_type == "flaky_tests":
            return self._export_flaky_tests_to_csv(project_slug)
        elif output_type == "failures":
            return self._export_failures_to_csv(project_slug)
        else:
            raise ValueError(f"Invalid output_type: {output_type}")

    def _export_workflows_to_csv(self, project_slug: str) -> str:
        """Export workflow data to CSV."""
        pattern = f"{project_slug.replace('/', '_')}_*.json"
        files = list((self.data_dir / "raw").glob(pattern))

        if not files:
            raise FileNotFoundError(f"No data files found for project: {project_slug}")

        all_workflows = []
        for file in files:
            insights = self.load_project_insights(str(file))
            for workflow in insights.workflows:
                workflow_dict = self._workflow_to_dict(workflow)
                workflow_dict['retrieved_at'] = insights.retrieved_at.isoformat()
                all_workflows.append(workflow_dict)

        df = pd.json_normalize(all_workflows)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project_slug.replace('/', '_')}_workflows_{timestamp}.csv"
        filepath = self.data_dir / "exports" / filename

        df.to_csv(filepath, index=False)
        return str(filepath)

    def _export_jobs_to_csv(self, project_slug: str) -> str:
        """Export job data to CSV."""
        pattern = f"{project_slug.replace('/', '_')}_*_jobs.json"
        files = list((self.data_dir / "raw").glob(pattern))

        if not files:
            raise FileNotFoundError(f"No job data files found for project: {project_slug}")

        all_jobs = []
        for file in files:
            with open(file, 'r') as f:
                data = json.load(f)

            for job in data['jobs']:
                job['project_slug'] = data['project_slug']
                job['workflow_name'] = data['workflow_name']
                job['retrieved_at'] = data['retrieved_at']
                all_jobs.append(job)

        df = pd.json_normalize(all_jobs)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project_slug.replace('/', '_')}_jobs_{timestamp}.csv"
        filepath = self.data_dir / "exports" / filename

        df.to_csv(filepath, index=False)
        return str(filepath)

    def _export_flaky_tests_to_csv(self, project_slug: str) -> str:
        """Export flaky tests data to CSV."""
        pattern = f"{project_slug.replace('/', '_')}_*_flaky_tests.json"
        files = list((self.data_dir / "raw").glob(pattern))

        if not files:
            raise FileNotFoundError(f"No flaky tests data files found for project: {project_slug}")

        all_tests = []
        for file in files:
            with open(file, 'r') as f:
                data = json.load(f)

            for test in data['flaky_tests']:
                test['project_slug'] = data['project_slug']
                test['retrieved_at'] = data['retrieved_at']
                all_tests.append(test)

        df = pd.json_normalize(all_tests)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project_slug.replace('/', '_')}_flaky_tests_{timestamp}.csv"
        filepath = self.data_dir / "exports" / filename

        df.to_csv(filepath, index=False)
        return str(filepath)

    def _export_failures_to_csv(self, project_slug: str) -> str:
        """Export failure data to CSV."""
        pattern = f"{project_slug.replace('/', '_')}_*_failures.json"
        files = list((self.data_dir / "raw").glob(pattern))

        if not files:
            raise FileNotFoundError(f"No failure data files found for project: {project_slug}")

        all_failures = []
        for file in files:
            with open(file, 'r') as f:
                data = json.load(f)

            for failure in data['failures']:
                failure['project_slug'] = data['project_slug']
                failure['retrieved_at'] = data['retrieved_at']
                all_failures.append(failure)

        df = pd.json_normalize(all_failures)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project_slug.replace('/', '_')}_failures_{timestamp}.csv"
        filepath = self.data_dir / "exports" / filename

        df.to_csv(filepath, index=False)
        return str(filepath)

    def get_historical_data(self, project_slug: str) -> List[ProjectInsights]:
        """Get all historical data for a project."""
        pattern = f"{project_slug.replace('/', '_')}_*.json"
        files = list((self.data_dir / "raw").glob(pattern))

        insights_list = []
        for file in sorted(files):
            try:
                insights = self.load_project_insights(str(file))
                insights_list.append(insights)
            except Exception as e:
                print(f"Error loading file {file}: {e}")

        return insights_list

    def _workflow_to_dict(self, workflow: WorkflowMetrics) -> Dict[str, Any]:
        """Convert WorkflowMetrics to dictionary."""
        return {
            "name": workflow.name,
            "window_start": workflow.window_start.isoformat(),
            "window_end": workflow.window_end.isoformat(),
            "success_rate": workflow.success_rate,
            "total_runs": workflow.total_runs,
            "successful_runs": workflow.successful_runs,
            "failed_runs": workflow.failed_runs,
            "throughput": workflow.throughput,
            "mttr": workflow.mttr,
            "total_credits_used": workflow.total_credits_used,
            "duration_metrics": workflow.duration_metrics.dict()
        }

    def _job_to_dict(self, job: JobMetrics) -> Dict[str, Any]:
        """Convert JobMetrics to dictionary."""
        return {
            "name": job.name,
            "window_start": job.window_start.isoformat(),
            "window_end": job.window_end.isoformat(),
            "success_rate": job.success_rate,
            "total_runs": job.total_runs,
            "successful_runs": job.successful_runs,
            "failed_runs": job.failed_runs,
            "total_credits_used": job.total_credits_used,
            "duration_metrics": job.duration_metrics.dict()
        }

    def _dict_to_workflow(self, data: Dict[str, Any]) -> WorkflowMetrics:
        """Convert dictionary to WorkflowMetrics."""
        from .models import DurationMetrics

        duration_data = data['duration_metrics']
        duration_metrics = DurationMetrics(
            min=duration_data['min'],
            max=duration_data['max'],
            median=duration_data['median'],
            mean=duration_data['mean'],
            p95=duration_data['p95'],
            standard_deviation=duration_data['standard_deviation']
        )

        return WorkflowMetrics(
            name=data['name'],
            window_start=datetime.fromisoformat(data['window_start']),
            window_end=datetime.fromisoformat(data['window_end']),
            metrics=data.get('metrics', {}),
            success_rate=data['success_rate'],
            total_runs=data['total_runs'],
            successful_runs=data['successful_runs'],
            failed_runs=data['failed_runs'],
            throughput=data['throughput'],
            mttr=data['mttr'],
            total_credits_used=data['total_credits_used'],
            duration_metrics=duration_metrics
        )