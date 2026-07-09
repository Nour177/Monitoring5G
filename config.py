import os

BASE_DIR = os.path.dirname(__file__)
LOG_DIR = os.path.join(BASE_DIR, "logs_scenarios")
DATA_DIR = os.path.join(BASE_DIR, "data")
SCENARIO_FILE = os.path.join(BASE_DIR, "scenarios.yaml")
DEFAULT_COMPOSE_DIR = BASE_DIR
DEFAULT_NETWORK = "demo-oai-public-net"
DEFAULT_UE_IP = "12.1.1.2"
DEFAULT_CAPTURE_FILTER = "sctp or udp port 2152 or tcp port 8080"

os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)