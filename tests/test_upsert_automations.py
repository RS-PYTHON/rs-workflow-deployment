# Copyright 2023-2026 Airbus, CS Group
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Tests of the script that creates or updates the Prefect automations of the systematic processing."""

import importlib.util
import runpy
import sys
import types
import uuid
from pathlib import Path
from json import dumps, loads
from typing import Any

import pytest
import yaml
from ansible_template import render_yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
APP = "03-systematic-processing-automations"
APP_DIR = ROOT_DIR / "apps" / APP
SCRIPT = APP_DIR / "scripts" / "upsert_automations.py"

DEPLOYMENTS = {"flow-a/Deployment A": uuid.uuid4(), "flow-b/Deployment B": uuid.uuid4()}


class FakeAutomationCore:
    """Fake prefect AutomationCore: a JSON object with a name."""

    def __init__(self, data: dict[str, Any]):
        self.data = data
        self.name = data["name"]

    @classmethod
    def model_validate_json(cls, content: str) -> "FakeAutomationCore":
        """Parse the JSON content."""
        return cls(loads(content))

    def model_dump(self, mode: str, exclude: set[str]) -> dict[str, Any]:
        """Return the JSON object, with the owner_resource field that the update API rejects."""
        assert mode == "json"
        return {key: value for key, value in {**self.data, "owner_resource": None}.items() if key not in exclude}


class FakeResponse:  # pylint: disable=too-few-public-methods
    """Fake HTTP response."""

    def raise_for_status(self) -> None:
        """Success."""


class FakeClient:
    """Fake Prefect client with automations in memory, sorted by update date (most recent first)."""

    def __init__(self) -> None:
        self.automations: list[dict[str, Any]] = []

    async def __aenter__(self) -> "FakeClient":
        return self

    async def __aexit__(self, *args: Any) -> None:
        pass

    def add(self, name: str, **fields: Any) -> uuid.UUID:
        """Add an existing automation, more recently updated than the others."""
        automation_id = uuid.uuid4()
        self.automations.insert(0, {"id": automation_id, "name": name, **fields})
        return automation_id

    async def read_deployment_by_name(self, name: str) -> types.SimpleNamespace:
        """Return the deployment, fail if it does not exist."""
        if name not in DEPLOYMENTS:
            raise LookupError(name)
        return types.SimpleNamespace(id=DEPLOYMENTS[name])

    async def read_automations_by_name(self, name: str) -> list[types.SimpleNamespace]:
        """Return the automations with this name, most recently updated first."""
        return [types.SimpleNamespace(**a) for a in self.automations if a["name"] == name]

    async def create_automation(self, automation: FakeAutomationCore) -> uuid.UUID:
        """Create the automation."""
        return self.add(**automation.data)

    async def request(self, method: str, path: str, path_params: dict[str, Any], json: dict[str, Any]) -> FakeResponse:
        """Update the automation (PUT /automations/{id}), rejecting the owner_resource field like the update API."""
        assert (method, path) == ("PUT", "/automations/{id}")
        assert "owner_resource" not in json
        index = next(i for i, a in enumerate(self.automations) if a["id"] == path_params["id"])
        self.automations.pop(index)
        self.automations.insert(0, {"id": path_params["id"], **json})
        return FakeResponse()

    async def delete_automation(self, automation_id: uuid.UUID) -> None:
        """Delete the automation."""
        self.automations = [a for a in self.automations if a["id"] != automation_id]


@pytest.fixture(name="client")
def fixture_client() -> FakeClient:
    """Fake Prefect client."""
    return FakeClient()


@pytest.fixture(name="upsert_automations")
def fixture_upsert_automations(monkeypatch, client):
    """Import the script with fake prefect modules, that use the fake client."""
    orchestration = types.ModuleType("prefect.client.orchestration")
    orchestration.PrefectClient = FakeClient  # type: ignore[attr-defined]
    orchestration.get_client = lambda: client  # type: ignore[attr-defined]
    automations = types.ModuleType("prefect.events.schemas.automations")
    automations.AutomationCore = FakeAutomationCore  # type: ignore[attr-defined]

    for name, module in {
        "prefect": types.ModuleType("prefect"),
        "prefect.client": types.ModuleType("prefect.client"),
        "prefect.client.orchestration": orchestration,
        "prefect.events": types.ModuleType("prefect.events"),
        "prefect.events.schemas": types.ModuleType("prefect.events.schemas"),
        "prefect.events.schemas.automations": automations,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)

    spec = importlib.util.spec_from_file_location("upsert_automations", SCRIPT)
    assert spec
    assert spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_automation(automations_dir: Path, name: str, deployment: str, enabled: bool = True) -> None:
    """Write an automation JSON file that runs the deployment, given by its placeholder."""
    automations_dir.mkdir(exist_ok=True)
    automation = {
        "name": name,
        "enabled": enabled,
        "actions": [{"type": "run-deployment", "deployment_id": f"${{deployment_id:{deployment}}}"}],
    }
    (automations_dir / f"{name}.json").write_text(dumps(automation), encoding="utf-8")


def test_upsert_automations(upsert_automations, client, tmp_path):
    """New automations are created, existing ones are updated in place and their duplicates are deleted."""
    automations_dir = tmp_path / "automations"
    write_automation(automations_dir, "a", "flow-a/Deployment A")
    write_automation(automations_dir, "b", "flow-b/Deployment B", enabled=False)
    write_automation(automations_dir, "c", "flow-a/Deployment A")
    older_b = client.add("b")
    newer_b = client.add("b")
    other = client.add("other")

    upsert_automations.main(str(automations_dir))

    assert sorted(a["name"] for a in client.automations) == ["a", "b", "c", "other"]
    automations = {a["name"]: a for a in client.automations}
    assert automations["b"]["id"] == newer_b != older_b
    assert automations["other"]["id"] == other
    assert not automations["b"]["enabled"]
    deployments = {"a": "flow-a/Deployment A", "b": "flow-b/Deployment B", "c": "flow-a/Deployment A"}
    for name, deployment in deployments.items():
        assert automations[name]["actions"][0]["deployment_id"] == str(DEPLOYMENTS[deployment])

    # A reinstallation updates the same automations
    ids = {a["name"]: a["id"] for a in client.automations}
    upsert_automations.main(str(automations_dir))
    assert {a["name"]: a["id"] for a in client.automations} == ids


def test_missing_deployment(upsert_automations, client, tmp_path):
    """No automation is changed if a deployment is missing."""
    automations_dir = tmp_path / "automations"
    write_automation(automations_dir, "a", "flow-a/Deployment A")
    write_automation(automations_dir, "b", "flow-b/Missing")
    client.add("a", enabled=False)
    before = list(client.automations)

    with pytest.raises(LookupError, match="flow-b/Missing"):
        upsert_automations.main(str(automations_dir))
    assert client.automations == before


def test_no_automation_file(upsert_automations, tmp_path):
    """The job fails if there is no automation JSON file."""
    with pytest.raises(FileNotFoundError, match="No automation JSON file"):
        upsert_automations.main(str(tmp_path))


def test_main(upsert_automations):
    """Run as a script in the job, it reads the automations directory mounted from the ConfigMap."""
    assert upsert_automations.AUTOMATIONS_DIR == "/opt/prefect/automations"
    with pytest.raises(FileNotFoundError, match="/opt/prefect/automations"):
        runpy.run_path(str(SCRIPT), run_name="__main__")


def test_app():
    """The job runs the script, with all the automation JSON files and the script mounted from the ConfigMaps."""
    job = render_yaml(APP_DIR, "job.yaml", app_name=APP)["spec"]["template"]["spec"]
    container = job["containers"][0]
    assert container["command"] == ["python", "/opt/prefect/scripts/upsert_automations.py"]
    mounts = {mount["name"]: mount["mountPath"] for mount in container["volumeMounts"]}
    assert mounts == {"automations": "/opt/prefect/automations", "scripts": "/opt/prefect/scripts"}

    kustomization = yaml.safe_load((APP_DIR / "kustomization.yaml").read_text(encoding="utf-8"))
    configmaps = {
        configmap["name"].replace("{{ app_name }}", APP): sorted(configmap["files"])
        for configmap in kustomization["configMapGenerator"]
    }
    volumes = {volume["name"]: configmaps[volume["configMap"]["name"]] for volume in job["volumes"]}
    assert volumes == {
        "automations": sorted(f"automations/{file.name}" for file in (APP_DIR / "automations").glob("*.json")),
        "scripts": ["scripts/upsert_automations.py"],
    }
