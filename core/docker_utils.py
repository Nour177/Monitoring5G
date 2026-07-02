import subprocess

def exec_cmd(cmd):
    """Exécute une commande système"""
    try:
        result = subprocess.run(cmd, shell=True, check=True, text=True, capture_output=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return f"ERROR: {e.stderr.strip() if e.stderr else e.stdout.strip()}"

def get_container_logs(container_name):
    return exec_cmd(f"docker logs {container_name}")

def exec_in_container(container_name, command):
    return exec_cmd(f"docker exec -i {container_name} {command}")