import os
import shlex
import shutil
import subprocess
from core.docker_utils import get_network_interface


def capture_traffic(output_pcap, network_name, capture_filter, duration=15):
    os.makedirs(os.path.dirname(output_pcap) or ".", exist_ok=True)
    interface = get_network_interface(network_name)

    if shutil.which("tshark"):
        command = f"tshark -i {shlex.quote(interface)} -f {shlex.quote(capture_filter)} -a duration:{duration} -w {shlex.quote(output_pcap)}"
    elif shutil.which("tcpdump"):
        command = f"tcpdump -i {shlex.quote(interface)} {shlex.quote(capture_filter)} -w {shlex.quote(output_pcap)}"
    else:
        raise RuntimeError("Ni tshark ni tcpdump n'est installé sur ce système.")

    subprocess.run(command, shell=True, check=True)
