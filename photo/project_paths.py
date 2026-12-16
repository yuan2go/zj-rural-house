"""Resolve both source photo/ and staged build/photo/ without a version literal."""
import json
from pathlib import Path

parent = Path(__file__).resolve().parent.parent
source = parent if (parent / "spec.json").is_file() else parent.parent
version = json.loads((source / "spec.json").read_bytes())["version"]
root = parent / version if source != parent else source
