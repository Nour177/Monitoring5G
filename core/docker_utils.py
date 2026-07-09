import os
import shlex
import shutil
import subprocess
from pathlib import Path


def exec_cmd(cmd, cwd=None, env=None):
    try:
        result = subprocess.run(cmd, shell=True, check=True, text=True, capture_output=True, cwd=cwd, env=env)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return f"ERROR: {e.stderr.strip() if e.stderr else e.stdout.strip()}"


def compose_command():
    if shutil.which("docker"):
        return "docker compose"
    return "docker-compose"


def compose_up(compose_dir, compose_files):
    compose_dir = os.path.expanduser(compose_dir)
    file_args = " ".join(f"-f {shlex.quote(str(Path(compose_dir) / compose_file))}" for compose_file in compose_files)
    cmd = f"{compose_command()} {file_args} up -d"
    return exec_cmd(cmd, cwd=compose_dir)


def compose_down(compose_dir, compose_files):
    compose_dir = os.path.expanduser(compose_dir)
    file_args = " ".join(f"-f {shlex.quote(str(Path(compose_dir) / compose_file))}" for compose_file in compose_files)
    cmd = f"{compose_command()} {file_args} down"
    return exec_cmd(cmd, cwd=compose_dir)


def get_container_logs(container_name):
    return exec_cmd(f"docker logs {container_name}")


def exec_in_container(container_name, command):
    return exec_cmd(f"docker exec -i {container_name} {command}")


def get_network_interface(network_name):
    network_id = exec_cmd(f"docker network inspect {network_name} -f '{{{{.Id}}}}'")
    if not network_id or network_id.startswith("ERROR"):
        raise RuntimeError(f"Impossible de trouver le réseau Docker : {network_name}")
    return f"br-{network_id[:12]}"
