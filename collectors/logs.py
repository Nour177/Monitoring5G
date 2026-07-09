import os
from collectors.docker import get_container_logs


def save_text(output_path, content):
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)


def collect_container_logs(container_name, output_path):
    logs = get_container_logs(container_name)
    save_text(output_path, logs)
    return output_path
