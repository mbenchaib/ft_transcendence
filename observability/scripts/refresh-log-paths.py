#!/usr/bin/env python3

from pathlib import Path
import subprocess

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

CONTAINERS = {
    "NGINX": "nginx",
    "BACKEND": "backend",
}

def get_log_locations(service):
    container = subprocess.check_output(
        ["docker", "compose", "ps", "-q", service],
        cwd=ENV_FILE.parent,
        text=True,
    ).strip()

    if not container or "\n" in container:
        raise RuntimeError(
            f"Expected exactly one container for service: {service}"
        )

    details = subprocess.check_output(
        [
            "docker",
            "inspect",
            "--format",
            "{{.Id}}|{{.State.Running}}|{{.HostConfig.LogConfig.Type}}|{{.LogPath}}",
            container,
        ],
        text=True,
    ).strip()

    container_id, running, driver, path = details.split("|", 3)

    if running != "true":
        raise RuntimeError(f"Container not running: {service}")

    if driver != "json-file":
        raise RuntimeError(f"Unexpected logging driver: {service}")

    expected_dir = Path(path).parent
    expected_file = expected_dir / f"{container_id}-json.log"

    if (
        not Path(path).is_absolute()
        or expected_dir.name != container_id
        or Path(path) != expected_file
    ):
        raise RuntimeError(f"Unexpected Docker log path: {service}")

    return str(expected_file), str(expected_dir)
def main():
    updates = {}

    for name, container in CONTAINERS.items():
        log_file, log_dir = get_log_locations(container)

        updates[f"{name}_DOCKER_LOG"] = log_file
        updates[f"{name}_DOCKER_LOG_DIR"] = log_dir

    lines = ENV_FILE.read_text().splitlines()

    old_values = {}
    kept_lines = []

    for line in lines:
        if "=" in line:
            key, value = line.split("=", 1)

            if key in updates:
                old_values[key] = value
                continue

        kept_lines.append(line)

    for key, value in updates.items():
        kept_lines.append(f"{key}={value}")

    changed = any(
        old_values.get(key) != value
        for key, value in updates.items()
    )

    if changed:
        temp = ENV_FILE.with_name(".env.tmp")
        temp.write_text("\n".join(kept_lines) + "\n")
        temp.chmod(0o600)
        temp.replace(ENV_FILE)

    print(f"LOG_PATHS_CHANGED={'yes' if changed else 'no'}")

    for key in updates:
        print(f"{key}=VERIFIED")


if __name__ == "__main__":
    main()
