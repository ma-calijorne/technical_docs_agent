"""Deploy ADK agent to Vertex AI Agent Engine / Agent Runtime using Python SDK.

Usage:
    export PROJECT_ID="your-project"
    export REGION="us-central1"
    export RETRIEVAL_API_URL="https://...run.app"
    python scripts/deploy_agent_runtime.py
"""
import os
import sys
from pathlib import Path

import vertexai
from vertexai import agent_engines

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from agents.technical_doc_agent.agent import agent_engine  # noqa: E402


def main():
    project_id = os.environ["PROJECT_ID"]
    region = os.getenv("REGION", "us-central1")
    retrieval_api_url = os.environ.get("RETRIEVAL_API_URL", "")

    vertexai.init(project=project_id, location=region)

    remote_agent = agent_engines.create(
        agent_engine,
        display_name=f"technical-document-assistant-{os.getenv('ENV', 'dev')}",
        description="ADK assistant for technical document management.",
        requirements=[
            "google-adk>=1.0.0",
            "google-cloud-aiplatform[agent_engines]>=1.93.0",
            "requests>=2.32.0",
        ],
        env_vars={
            "RETRIEVAL_API_URL": retrieval_api_url,
        },
    )

    print("Agent deployed:")
    print(remote_agent.resource_name)


if __name__ == "__main__":
    main()
