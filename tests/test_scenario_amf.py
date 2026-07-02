import os
import config
from tests.base_test import BaseTest
from core.docker_utils import get_container_logs

class TestScenarioAMF(BaseTest):
    def __init__(self):
        super().__init__("Audit Core Network (AMF)")

    def run(self):
        log_path = os.path.join(self.log_dir, "scenario_amf_audit.log")
        logs = get_container_logs("oai-amf")
        
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(logs)
            
        if "Connected" in logs and "5GMM-REGISTERED" in logs:
            return True, "Signalisation saine. gNB connecté et UE authentifié."
        return False, "Aucune trace d'UE enregistré dans l'AMF."