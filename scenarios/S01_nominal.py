from collectors.logs import save_text
from collectors.traffic import ping_in_container
from collectors.wireshark import capture_pcap

name = "S01_nominal"
description = "Scénario nominal : capture PCAP puis ping vers l'UE"


def run(context):
    pcap_name = "S01_nominal.pcap"
    result_name = "S01_nominal_ping.log"

    context.capture(pcap_name, duration=15)
    ping_output = ping_in_container(context.ping_container, context.ue_ip, count=4)
    save_text(str(context.log_dir / result_name), ping_output)

    success = "0% packet loss" in ping_output
    message = "Succès nominal" if success else "Perte de paquets détectée" 
    return success, message
