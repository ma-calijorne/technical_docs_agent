"""Build a base64 tar.gz package for ADK Agent Runtime Terraform deployment.

This script is designed to be used as a Terraform external data source.
"""
import base64
import io
import json
import sys
import tarfile
from pathlib import Path


def main():
    query = json.load(sys.stdin)
    project_root = Path(query.get("project_root", ".")).resolve()
    agent_dir = project_root / "agents" / "technical_doc_agent"
    requirements = agent_dir / "requirements.txt"

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for path in sorted(agent_dir.rglob("*.py")):
            arcname = Path("technical_doc_agent") / path.relative_to(agent_dir)
            tar.add(path, arcname=str(arcname))
        tar.add(requirements, arcname="requirements.txt")

    encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
    json.dump({"base64": encoded}, sys.stdout)


if __name__ == "__main__":
    main()
