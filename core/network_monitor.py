import subprocess
import os
import config
from core.docker_utils import exec_cmd

def capture_traffic(output_pcap, duration=15):
    """Gère la capture de paquets réseau de manière isolée"""
    try:
        net_id = exec_cmd(f"docker network inspect {config.RESEAU_DOCKER} -f '{{{{.Id}}}}'")[:12]
        interface = f"br-{net_id}"
        
        tshark_cmd = f"tshark -i {interface} -f '{config.TSHARK_FILTER}' -a duration:{duration} -w {output_pcap}"
        subprocess.run(tshark_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"[CAPTURE ERROR] {e}")