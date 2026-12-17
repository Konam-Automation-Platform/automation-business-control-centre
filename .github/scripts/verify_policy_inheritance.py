#!/usr/bin/env python3
"""Validate a project manifest against the current KONAM and KAP policy catalogs."""
import argparse
import json
import os
import re
import sys
from pathlib import Path

ACTIVE_STATUSES = {
    "approved_baseline",
    "approved_model",
    "approved_baseline_limits_open",
    "strategic_baseline",
    "initial_implementation_baseline",
    "effective",
}

def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValueError(f"Cannot read valid JSON from {path}: {exc}") from exc

def document_metadata(path: Path):
    if not path.is_file():
        raise ValueError(f"Authoritative policy document is missing: {path}")
    text = path.read_text(encoding="utf-8")
    id_match = re.search(r"\*\*Document ID:\*\*\s*([^\s]+)", text)
    version_match = re.search(r"\*\*Version:\*\*\s*([^\s]+)", text)
    if not id_match or not version_match:
        # Strategic frameworks may use a Framework metadata field instead of Document ID.
        id_match = re.search(r"\*\*Framework:\*\*\s*([^\s]+)", text)
        version_match = re.search(r"\*\*Version:\*\*\s*([^\s]+)", text)
    return (id_match.group(1).strip() if id_match else None,
            version_match.group(1).strip() if version_match else None)

def catalog_map(catalog_path: Path, root: Path, expected_catalog_id: str):
    catalog = load_json(catalog_path)
    if catalog.get("schema_version") != 1:
        raise ValueError(f"Unsupported schema_version in {catalog_path}")
    if catalog.get("catalog_id") != expected_catalog_id:
        raise ValueError(f"Unexpected catalog ID in {catalog_path}")
    result = {}
    for entry in catalog.get("policies", []):
        policy_id = entry.get("id")
        if not policy_id or policy_id in result:
            raise ValueError(f"Missing or duplicate policy ID in {catalog_path}: {policy_id}")
        path = root / entry.get("authoritative_path", "")
        doc_id, doc_version = document_metadata(path)
        expected_doc_id = entry.get("document_metadata_id", policy_id)
        if doc_id and doc_id != expected_doc_id:
            raise ValueError(f"{policy_id}: document declares ID {doc_id}; catalog expects {expected_doc_id} at {path}")
        if doc_version and doc_version != str(entry.get("version")):
            raise ValueError(f"{policy_id}: catalog version {entry.get('version')} != document version {doc_version}")
        if entry.get("required_for_projects") and entry.get("status") not in ACTIVE_STATUSES:
            raise ValueError(f"{policy_id}: required policy has non-active status {entry.get('status')}")
        result[policy_id] = entry
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--parent-catalog", required=True)
    parser.add_argument("--parent-root", required=True)
    parser.add_argument("--structure-catalog", required=True)
    parser.add_argument("--structure-root", required=True)
    parser.add_argument("--expected-repository", required=True)
    args = parser.parse_args()

    manifest = load_json(Path(args.manifest))
    if manifest.get("schema_version") != 1:
        raise ValueError("Unsupported project manifest schema_version")
    project = manifest.get("project", {})
    if project.get("repository", "").lower() != args.expected_repository.lower():
        raise ValueError(
            f"Manifest repository '{project.get('repository')}' does not match "
            f"GitHub repository '{args.expected_repository}'"
        )

    parent = catalog_map(Path(args.parent_catalog), Path(args.parent_root), "KONAM-POLICY-CATALOG")
    structure = catalog_map(Path(args.structure_catalog), Path(args.structure_root), "KAP-POLICY-CATALOG")
    available = {**parent, **structure}
    required = {
        policy_id: entry for policy_id, entry in available.items()
        if entry.get("required_for_projects") is True
    }

    manifest_entries = manifest.get("inherited_policies", [])
    declared = {}
    for entry in manifest_entries:
        policy_id = entry.get("id")
        if not policy_id or policy_id in declared:
            raise ValueError(f"Missing or duplicate inherited policy ID: {policy_id}")
        declared[policy_id] = str(entry.get("version"))

    missing = sorted(set(required) - set(declared))
    unknown = sorted(set(declared) - set(available))
    stale = sorted(
        policy_id for policy_id, entry in declared.items()
        if policy_id in available and entry != str(available[policy_id].get("version"))
    )
    if missing or unknown or stale:
        if missing:
            print("Missing required policies: " + ", ".join(missing))
        if unknown:
            print("Unknown policy IDs: " + ", ".join(unknown))
        if stale:
            print("Outdated policy versions: " + ", ".join(stale))
        return 1

    docs = manifest.get("governance_documents", {})
    for key in ("project_governance", "inherited_policies"):
        value = docs.get(key)
        if not value or not Path(value).is_file():
            raise ValueError(f"Required governance document '{key}' is missing: {value}")

    print(f"Policy inheritance verified for {args.expected_repository}.")
    print(f"Validated {len(declared)} inherited policies against current KONAM and KAP catalogs.")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"POLICY INHERITANCE CHECK FAILED: {exc}", file=sys.stderr)
        sys.exit(2)
