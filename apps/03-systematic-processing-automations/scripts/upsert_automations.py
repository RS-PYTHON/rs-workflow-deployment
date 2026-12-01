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

"""
Create or update a Prefect automation from each JSON file of the automations directory.

In the JSON files, the identifier of a deployment is written as a placeholder with the name of the deployment:
  ${deployment_id:<flow name>/<deployment name>}, e.g. "deployment_id": "${deployment_id:process-l0/Process L0}"
All the placeholders are resolved before any automation is changed, so that a missing deployment does not leave the
automations partially updated.

Prefect does not enforce unique automation names and "prefect automation create" always creates a new one, so the
automations are matched by name: an existing automation is updated in place (same ID), a new one is created, and the
other automations with the same name (duplicates created by the previous installations) are deleted.

Requires PREFECT_API_URL.
"""

import asyncio
import re
from pathlib import Path

from prefect.client.orchestration import PrefectClient, get_client
from prefect.events.schemas.automations import AutomationCore

# Directory of the automation JSON files, mounted from a ConfigMap in the job
AUTOMATIONS_DIR = "/opt/prefect/automations"

# Placeholder of a deployment ID, the group is the "<flow name>/<deployment name>" name of the deployment
PLACEHOLDER_REGEX = re.compile(r"\$\{deployment_id:([^}]+)\}")


async def read_automations(client: PrefectClient, automations_dir: Path) -> list[AutomationCore]:
    """Read the automation JSON files, with their deployment ID placeholders resolved."""
    contents = [file.read_text(encoding="utf-8") for file in sorted(automations_dir.glob("*.json"))]
    if not contents:
        raise FileNotFoundError(f"No automation JSON file found in {automations_dir}")

    deployment_ids = {}
    for deployment_name in sorted({name for content in contents for name in PLACEHOLDER_REGEX.findall(content)}):
        # Raises ObjectNotFound if the deployment does not exist
        deployment_ids[deployment_name] = str((await client.read_deployment_by_name(deployment_name)).id)
        print(f"Deployment {deployment_name!r}: {deployment_ids[deployment_name]}")

    return [
        AutomationCore.model_validate_json(PLACEHOLDER_REGEX.sub(lambda match: deployment_ids[match[1]], content))
        for content in contents
    ]


async def upsert_automation(client: PrefectClient, automation: AutomationCore) -> None:
    """Create or update the automation, and delete the other automations with the same name."""
    # Sorted by update date, most recent first
    existing = await client.read_automations_by_name(automation.name)
    if not existing:
        automation_id = await client.create_automation(automation)
        print(f"Created automation {automation.name!r} with id {automation_id}")
        return

    # Not client.update_automation(), that sends the owner_resource field rejected by the update API
    response = await client.request(
        "PUT",
        "/automations/{id}",
        path_params={"id": existing[0].id},
        json=automation.model_dump(mode="json", exclude={"owner_resource"}),
    )
    response.raise_for_status()
    print(f"Updated automation {automation.name!r} with id {existing[0].id}")

    for duplicate in existing[1:]:
        await client.delete_automation(duplicate.id)
        print(f"Deleted duplicate automation {automation.name!r} with id {duplicate.id}")


async def upsert_automations(automations_dir: Path) -> None:
    """Create or update the automation of each JSON file of the directory."""
    async with get_client() as client:
        for automation in await read_automations(client, automations_dir):
            await upsert_automation(client, automation)


def main(automations_dir: str = AUTOMATIONS_DIR) -> None:
    """Create or update the automations of the automations_dir directory."""
    asyncio.run(upsert_automations(Path(automations_dir)))


if __name__ == "__main__":
    main()
