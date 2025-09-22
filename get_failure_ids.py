#!/usr/bin/env python3
"""
Simple script to get the IDs of the last 50 workflow failures.
"""

from src.circleci_client import CircleCIClient
import os
from dotenv import load_dotenv

def main():
    # Load environment variables
    load_dotenv()

    # Get project slug from environment
    project_slug = os.getenv('CIRCLE_CI_PROJECT_SLUG')

    if not project_slug:
        print("Error: CIRCLE_CI_PROJECT_SLUG not found in environment variables")
        print("Make sure you have set it in your .env file")
        return

    print(f"Getting failure IDs for project: {project_slug}")
    print("-" * 50)

    try:
        # Initialize client
        client = CircleCIClient()

        # Get recent failures
        failures = client.get_recent_failures(
            project_slug=project_slug,
            max_failures=50
        )

        if not failures:
            print("No failures found!")
            return

        print(f"Found {len(failures)} failures:\n")

        # Display failure IDs and basic info
        for i, failure in enumerate(failures, 1):
            print(f"{i:2d}. Workflow ID: {failure['workflow_id']}")
            print(f"    Pipeline ID: {failure['pipeline_id']}")
            print(f"    Workflow: {failure['workflow_name']}")
            print(f"    Status: {failure['status']}")
            print(f"    Branch: {failure['branch']}")
            print(f"    Failed: {failure['stopped_at']}")
            print()

    except Exception as e:
        print(f"Error: {e}")
        if "401" in str(e):
            print("Check your CIRCLE_CI_API_TOKEN is correct")
        elif "404" in str(e):
            print("Check your CIRCLE_CI_PROJECT_SLUG is correct")

if __name__ == "__main__":
    main()