import os
import shlex
import shutil
import subprocess
from collectors.docker import get_network_interface


def capture_pcap(output_path, network_name, capture_filter, duration=15):
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    interface = get_network_interface(network_name)

    if shutil.which("tshark"):
        command = [
            "tshark",
            "-i",
            interface,
            "-f",
            capture_filter,
            "-a",
            f"duration:{duration}",
            "-w",
            output_path,
        ]
    elif shutil.which("tcpdump"):
        command = [
            "tcpdump",
            "-i",
            interface,
            capture_filter,
            "-w",
            output_path,
        ]
    else:
        raise RuntimeError("Ni tshark ni tcpdump n'est installé sur ce système.")

    subprocess.run(command, check=True)
