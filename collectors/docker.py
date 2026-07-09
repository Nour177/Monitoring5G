import os
import shlex
import shutil
import subprocess
from pathlib import Path


def exec_cmd(cmd, cwd=None):
    if isinstance(cmd, str):
        cmd = shlex.split(cmd)
    result = subprocess.run(cmd, cwd=cwd, check=True, text=True, capture_output=True)
    return result.stdout.strip()


def compose_command():
    if shutil.which("docker"):
        return ["docker", "compose"]
    return ["docker-compose"]


def compose_up(compose_dir, compose_files):
    compose_dir = os.path.expanduser(compose_dir)
    args = compose_command() + ["up", "-d"]
    for compose_file in compose_files:
        args.extend(["-f", str(Path(compose_dir) / compose_file)])
    return exec_cmd(args, cwd=compose_dir)


def compose_down(compose_dir, compose_files):
    compose_dir = os.path.expanduser(compose_dir)
    args = compose_command() + ["down"]
    for compose_file in compose_files:
        args.extend(["-f", str(Path(compose_dir) / compose_file)])
    return exec_cmd(args, cwd=compose_dir)


def get_container_logs(container_name):
    return exec_cmd(["docker", "logs", container_name])


def exec_in_container(container_name, command):
    return exec_cmd(["docker", "exec", "-i", container_name, "sh", "-c", command])


def get_network_interface(network_name):
    output = exec_cmd(["docker", "network", "inspect", network_name, "-f", "{{.Id}}"])
    if not output:
        raise RuntimeError("Impossible de trouver le réseau Docker : {}".format(network_name))
    return "br-{}".format(output[:12])
