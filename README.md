# CircleCI Better Insights

A Python client and storage system for retrieving and analyzing CircleCI metrics using the CircleCI Insights API.

## Features

- **Workflow Metrics**: Get aggregated workflow performance data
- **Job Metrics**: Retrieve detailed job-level insights
- **Flaky Tests**: Identify and track flaky test patterns
- **Time Series Data**: Historical performance trends
- **Data Storage**: Local JSON storage with CSV export capabilities
- **Organization Insights**: High-level organizational metrics

## Environment Variables

Copy `.env.example` to `.env` and set the following variables:

### Required
```bash
# Your CircleCI API token (get from CircleCI dashboard > Personal API Tokens)
CIRCLE_CI_API_TOKEN=your_circle_ci_api_token_here

# Your organization slug (the name that appears in CircleCI URLs)
CIRCLE_CI_ORG_SLUG=your_org_slug_here

# Project slug format: vcs/organization/project (e.g., gh/myorg/myproject)
CIRCLE_CI_PROJECT_SLUG=gh/your-org/your-project
```

### Optional
```bash
# Alternative project ID format for specific use cases
CIRCLE_CI_PROJECT_ID=gh/your-org/your-project
```

## Getting Your Configuration Values

1. **API Token**:
   - Go to CircleCI Dashboard → User Settings → Personal API Tokens
   - Create a new token with appropriate permissions

2. **Organization Slug**:
   - Look at your CircleCI URL: `https://app.circleci.com/pipelines/{vcs}/{org_slug}/{project}`
   - The `org_slug` is your organization name

3. **Project Slug**:
   - Format: `{vcs}/{organization}/{project_name}`
   - VCS options: `gh` (GitHub), `bb` (Bitbucket)
   - Example: `gh/facebook/react` or `bb/mycompany/myproject`

## Data Limitations

**Insights API**: Provides aggregated metrics with limitations:
- **Aggregated metrics** (success rates, total runs, durations)
- **250 workflow runs maximum** within the last 90 days
- **Daily refresh cycles** (may not include last 24 hours)

**Individual Run Data**: Now supported via pipeline endpoints:
- **Recent failures**: Get last 50+ individual workflow failures
- **Full pipeline history**: Access runs beyond 90-day insights limit
- **Detailed failure info**: Commit details, actors, timestamps, failure reasons

## Quick Start

### Aggregated Metrics (Insights API)
```python
from src.circleci_client import CircleCIClient
from src.storage import DataStorage

client = CircleCIClient()
storage = DataStorage()

# Get project insights
insights = client.get_project_insights("gh/your-org/your-project")
storage.save_project_insights(insights)

# Export to CSV
csv_file = storage.export_to_csv("gh/your-org/your-project", "workflows")
```

### Individual Failure Data (Pipeline API)
```python
# Get last 50 workflow failures (goes beyond 90-day limit)
failures = client.get_recent_failures("gh/your-org/your-project", max_failures=50)

# Save and export failures
storage.save_recent_failures("gh/your-org/your-project", failures)
csv_file = storage.export_to_csv("gh/your-org/your-project", "failures")

# Each failure includes: pipeline_id, workflow_name, status, branch,
# commit_sha, commit_subject, actor, timestamps, etc.
```

### Example Script
Run `python example_get_failures.py` to see a complete example of fetching and analyzing recent failures.

## Data Structure

The system collects:
- **Workflow metrics**: Success rates, run counts, duration statistics
- **Job metrics**: Per-job performance and resource usage
- **Flaky tests**: Test reliability patterns
- **Duration metrics**: Min, max, median, mean, p95, standard deviation
- **Resource usage**: Credit consumption and throughput

## Storage

Data is stored in:
- `data/raw/`: Original JSON responses
- `data/processed/`: Processed data files
- `data/exports/`: CSV exports for analysis

## Dependencies

Install required packages:
```bash
pip install -r requirements.txt
```

Main dependencies:
- `requests`: API communication
- `pandas`: Data processing and CSV export
- `pydantic`: Data validation and models
- `python-dotenv`: Environment variable management