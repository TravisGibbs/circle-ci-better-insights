import requests
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from .models import (
    WorkflowMetrics,
    JobMetrics,
    ProjectInsights,
    FlakyTest,
    DurationMetrics,
)

load_dotenv()


class CircleCIClient:
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token or os.getenv("CIRCLE_CI_API_TOKEN")
        self.base_url = "https://circleci.com/api/v2"
        self.headers = {
            "Circle-Token": self.api_token,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        if not self.api_token:
            raise ValueError(
                "Circle CI API token is required. Set CIRCLE_CI_API_TOKEN environment variable."
            )

    def _make_request(
        self, endpoint: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{endpoint}"

        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request to {url}: {e}")
            if hasattr(e, "response") and e.response is not None:
                print(f"Response content: {e.response.text}")
            raise

    def get_project_workflows(
        self,
        project_slug: str,
        branch: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[WorkflowMetrics]:
        """Get workflow metrics for a project."""
        params = {}
        if branch:
            params["branch"] = branch
        if start_date:
            params["start-date"] = start_date.isoformat()
        if end_date:
            params["end-date"] = end_date.isoformat()

        endpoint = f"insights/{project_slug}/workflows"
        data = self._make_request(endpoint, params)

        workflows = []
        for item in data.get("items", []):
            metrics = item.get("metrics", {})

            duration_metrics = DurationMetrics(
                min=metrics.get("duration_metrics", {}).get("min", 0),
                max=metrics.get("duration_metrics", {}).get("max", 0),
                median=metrics.get("duration_metrics", {}).get("median", 0),
                mean=metrics.get("duration_metrics", {}).get("mean", 0),
                p95=metrics.get("duration_metrics", {}).get("p95", 0),
                standard_deviation=metrics.get("duration_metrics", {}).get(
                    "standard_deviation", 0.0
                ),
            )

            workflow = WorkflowMetrics(
                name=item.get("name", ""),
                window_start=datetime.fromisoformat(
                    item.get("window_start", "").replace("Z", "+00:00")
                ),
                window_end=datetime.fromisoformat(
                    item.get("window_end", "").replace("Z", "+00:00")
                ),
                metrics=metrics,
                success_rate=metrics.get("success_rate", 0.0),
                total_runs=metrics.get("total_runs", 0),
                successful_runs=metrics.get("successful_runs", 0),
                failed_runs=metrics.get("failed_runs", 0),
                throughput=metrics.get("throughput", 0.0),
                mttr=metrics.get("mttr", 0),
                total_credits_used=metrics.get("total_credits_used", 0),
                duration_metrics=duration_metrics,
            )
            workflows.append(workflow)

        return workflows

    def get_workflow_jobs(
        self,
        project_slug: str,
        workflow_name: str,
        branch: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[JobMetrics]:
        """Get job metrics for a specific workflow."""
        params = {}
        if branch:
            params["branch"] = branch
        if start_date:
            params["start-date"] = start_date.isoformat()
        if end_date:
            params["end-date"] = end_date.isoformat()

        endpoint = f"insights/{project_slug}/workflows/{workflow_name}/jobs"
        data = self._make_request(endpoint, params)

        jobs = []
        for item in data.get("items", []):
            metrics = item.get("metrics", {})

            duration_metrics = DurationMetrics(
                min=metrics.get("duration_metrics", {}).get("min", 0),
                max=metrics.get("duration_metrics", {}).get("max", 0),
                median=metrics.get("duration_metrics", {}).get("median", 0),
                mean=metrics.get("duration_metrics", {}).get("mean", 0),
                p95=metrics.get("duration_metrics", {}).get("p95", 0),
                standard_deviation=metrics.get("duration_metrics", {}).get(
                    "standard_deviation", 0.0
                ),
            )

            job = JobMetrics(
                name=item.get("name", ""),
                window_start=datetime.fromisoformat(
                    item.get("window_start", "").replace("Z", "+00:00")
                ),
                window_end=datetime.fromisoformat(
                    item.get("window_end", "").replace("Z", "+00:00")
                ),
                success_rate=metrics.get("success_rate", 0.0),
                total_runs=metrics.get("total_runs", 0),
                successful_runs=metrics.get("successful_runs", 0),
                failed_runs=metrics.get("failed_runs", 0),
                total_credits_used=metrics.get("total_credits_used", 0),
                duration_metrics=duration_metrics,
            )
            jobs.append(job)

        return jobs

    def get_flaky_tests(self, project_slug: str) -> List[FlakyTest]:
        """Get flaky tests for a project."""
        endpoint = f"insights/{project_slug}/flaky-tests"
        data = self._make_request(endpoint)

        flaky_tests = []
        for item in data.get("flaky-tests", []):
            test = FlakyTest(
                classname=item.get("classname", ""),
                test_name=item.get("test_name", ""),
                job_name=item.get("job_name", ""),
                workflow_name=item.get("workflow_name", ""),
                flaky_runs=item.get("flaky_runs", 0),
                total_runs=item.get("total_runs", 0),
                pipeline_number=item.get("pipeline_number", 0),
            )
            flaky_tests.append(test)

        return flaky_tests

    def get_organization_summary(self, org_slug: str) -> Dict[str, Any]:
        """Get organization-level summary metrics."""
        endpoint = f"insights/{org_slug}/summary"
        return self._make_request(endpoint)

    def get_project_branches(
        self, project_slug: str, workflow_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get branch-level insights for a project."""
        params = {}
        if workflow_name:
            params["workflow-name"] = workflow_name

        endpoint = f"insights/{project_slug}/branches"
        return self._make_request(endpoint)

    def get_time_series_data(
        self,
        project_slug: str,
        workflow_name: str,
        job_name: str,
        granularity: str = "daily",
        branch: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Get time-series data for a specific job."""
        params = {"granularity": granularity}
        if branch:
            params["branch"] = branch
        if start_date:
            params["start-date"] = start_date.isoformat()
        if end_date:
            params["end-date"] = end_date.isoformat()

        # Extract org and project from project_slug (format: vcs/org/project)
        parts = project_slug.split("/")
        if len(parts) != 3:
            raise ValueError(
                f"Invalid project_slug format: {project_slug}. Expected: vcs/org/project"
            )

        vcs, org, project = parts
        endpoint = f"insights/time-series/{vcs}/{org}/{project}/workflows/{workflow_name}/jobs/{job_name}"
        return self._make_request(endpoint, params)

    def get_project_pipelines(
        self,
        project_slug: str,
        branch: Optional[str] = None,
        page_token: Optional[str] = None,
        limit: int = 100,
    ) -> Dict[str, Any]:
        """Get project pipelines with pagination support."""
        params = {}
        if branch:
            params["branch"] = branch
        if page_token:
            params["page-token"] = page_token

        # CircleCI API has a max of 250 per page, default 20
        params["limit"] = min(limit, 250)

        endpoint = f"project/{project_slug}/pipeline"
        return self._make_request(endpoint, params)

    def get_pipeline_workflows(self, pipeline_id: str) -> Dict[str, Any]:
        """Get workflows for a specific pipeline."""
        endpoint = f"pipeline/{pipeline_id}/workflow"
        return self._make_request(endpoint)

    def get_workflow_details(self, workflow_id: str) -> Dict[str, Any]:
        """Get detailed workflow information including jobs."""
        endpoint = f"workflow/{workflow_id}"
        return self._make_request(endpoint)

    def get_workflow_jobs(self, workflow_id: str) -> Dict[str, Any]:
        """Get all jobs for a specific workflow."""
        endpoint = f"workflow/{workflow_id}/job"
        return self._make_request(endpoint)

    def get_recent_failures(
        self, project_slug: str, branch: Optional[str] = None, max_failures: int = 50
    ) -> List[Dict[str, Any]]:
        """Get the most recent workflow failures, going beyond insights API limits."""
        failures = []
        page_token = None
        total_checked = 0
        max_pages = 20  # Safety limit to prevent infinite loops
        pages_checked = 0

        while len(failures) < max_failures and pages_checked < max_pages:
            # Get pipelines
            pipeline_data = self.get_project_pipelines(
                project_slug, branch=branch, page_token=page_token, limit=100
            )

            pipelines = pipeline_data.get("items", [])
            if not pipelines:
                break

            for pipeline in pipelines:
                if len(failures) >= max_failures:
                    break

                total_checked += 1
                pipeline_id = pipeline.get("id")

                # Get workflows for this pipeline
                try:
                    workflow_data = self.get_pipeline_workflows(pipeline_id)
                    workflows = workflow_data.get("items", [])

                    for workflow in workflows:
                        if len(failures) >= max_failures:
                            break

                        status = workflow.get("status")
                        if status in ["failed", "error", "canceled"]:
                            # Get detailed workflow info
                            workflow_details = self.get_workflow_details(
                                workflow.get("id")
                            )

                            failure_info = {
                                "pipeline_id": pipeline_id,
                                "pipeline_number": pipeline.get("pipeline_number"),
                                "workflow_id": workflow.get("id"),
                                "workflow_name": workflow.get("name"),
                                "status": status,
                                "created_at": workflow.get("created_at"),
                                "stopped_at": workflow.get("stopped_at"),
                                "pipeline_vcs": pipeline.get("vcs", {}).get(
                                    "provider_name"
                                ),
                                "branch": pipeline.get("vcs", {}).get("branch"),
                                "commit_sha": pipeline.get("vcs", {}).get("revision"),
                                "commit_subject": pipeline.get("vcs", {})
                                .get("commit", {})
                                .get("subject"),
                                "trigger_type": pipeline.get("trigger", {}).get("type"),
                                "actor": pipeline.get("trigger", {})
                                .get("actor", {})
                                .get("login"),
                                "project_slug": project_slug,
                            }
                            failures.append(failure_info)

                except Exception as e:
                    print(f"Error processing pipeline {pipeline_id}: {e}")
                    continue

            # Check for next page
            page_token = pipeline_data.get("next_page_token")
            if not page_token:
                break

            pages_checked += 1

        print(
            f"Checked {total_checked} pipelines across {pages_checked} pages, found {len(failures)} failures"
        )
        return failures

    def get_project_insights(
        self,
        project_slug: str,
        org_slug: Optional[str] = None,
        branch: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> ProjectInsights:
        """Get comprehensive project insights including workflows and jobs."""
        if not org_slug:
            # Extract org from project_slug if not provided
            parts = project_slug.split("/")
            if len(parts) >= 2:
                org_slug = parts[1]
            else:
                raise ValueError(
                    "org_slug is required or project_slug must be in format vcs/org/project"
                )

        workflows = self.get_project_workflows(
            project_slug, branch, start_date, end_date
        )

        insights = ProjectInsights(
            project_slug=project_slug,
            org_slug=org_slug,
            workflows=workflows,
            retrieved_at=datetime.now(),
        )

        return insights
