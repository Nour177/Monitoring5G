import os
import time
import threading
import config
from tests.base_test import BaseTest
from core.docker_utils import exec_in_container
from core.network_monitor import capture_traffic

class TestScenarioPing(BaseTest):
    def __init__(self):
        super().__init__("User Plane Verification (Ping)")

    def run(self):
        pcap_path = os.path.join(self.log_dir, "scenario_ping_traffic.pcap")
        log_path = os.path.join(self.log_dir, "scenario_ping_result.log")
        
        # Lancement de la capture réseau en tâche de fond
        cap_thread = threading.Thread(target=capture_traffic, args=(pcap_path, 12))
        cap_thread.start()
        
        time.sleep(2) # Attente ouverture socket promiscuous
        
        # Injection du trafic
        ping_output = exec_in_container("oai-ext-dn", f"ping -c 4 {config.UE_IP}")
        
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(ping_output)
            
        cap_thread.join()
        
        # Remplacer la condition de fin par celle-ci :
        if " 0% packet loss" in ping_output:  # Notez l'espace avant le 0
            return True, "Succès du Plan Utilisateur (0% de perte)."
        else:
            return False, f"Perte de paquets détectée (100% de perte ou timeout)."