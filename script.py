import subprocess
import time
import os
import threading

# --- CONFIGURATION STRICTE ALIGNÉE SUR VOTRE MAQUETTE ---
RESEAU_DOCKER = "demo-oai-public-net"  
UE_IP = "12.1.1.2"                     
LOG_DIR = "./logs_scenarios"           

os.makedirs(LOG_DIR, exist_ok=True)

def exec_cmd(cmd):
    """Exécute une commande système et retourne sa sortie textuelle nettoyée"""
    try:
        result = subprocess.run(cmd, shell=True, check=True, text=True, capture_output=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        # Capture l'erreur exacte pour le débug
        return f"ERREUR EXECUTION: {e.stderr.strip() if e.stderr else e.stdout.strip()}"

def capture_traffic(output_pcap, duration=15):
    """Capture passive des protocoles 5G via Tshark"""
    print(f"[CAPTURE] Initialisation de l'écoute sur {RESEAU_DOCKER}...")
    try:
        net_id = exec_cmd(f"docker network inspect {RESEAU_DOCKER} -f '{{{{.Id}}}}'")[:12]
        interface = f"br-{net_id}"
        
        # tshark sans sudo interne car le script est déjà lancé en sudo
        tshark_cmd = f"tshark -i {interface} -f 'sctp or udp port 2152 or tcp port 8080' -a duration:{duration} -w {output_pcap}"
        subprocess.run(tshark_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[CAPTURE] Session terminée. Fichier généré : {output_pcap}")
    except Exception as e:
        print(f"[CAPTURE ERREUR] Échec de Tshark : {e}")

def executer_scenario_1():
    """Scénario 1 : Validation de la connectivité ICMP du Plan Utilisateur"""
    print("\n" + "="*60)
    print("🚀 SCÉNARIO 1 : Injection de Trafic et Test de Latence (Ping)")
    print("="*60)
    
    pcap_path = os.path.join(LOG_DIR, "scenario_1_nominal.pcap")
    log_path = os.path.join(LOG_DIR, "scenario_1_ping.log")
    
    cap_thread = threading.Thread(target=capture_traffic, args=(pcap_path, 12))
    cap_thread.start()
    
    time.sleep(2)  
    
    print("[TRAFIC] Commande émise depuis oai-ext-dn vers l'UE...")
    # /!\ SUPPRESSION DU -t INTERACTIF ICI POUR LE SCRIPT
    ping_cmd = f"docker exec -i oai-ext-dn ping -c 4 {UE_IP}"
    ping_output = exec_cmd(ping_cmd)
    
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(ping_output)
    
    cap_thread.join()  
    
    if "0% packet loss" in ping_output:
        print("\n✅ DIAGNOSTIC : Succès total du Plan Utilisateur (0% de perte).")
    else:
        print(f"\n❌ DIAGNOSTIC ANOMALIE : Échec du ping ou paquets perdus.\nDétails enregistrés dans {log_path}")

def executer_scenario_2():
    """Scénario 2 : Audit d'état du Cœur de Réseau (Control Plane AMF)"""
    print("\n" + "="*60)
    print("🔍 SCÉNARIO 2 : Analyse d'état du Core Network (AMF Registry)")
    print("="*60)
    
    log_path = os.path.join(LOG_DIR, "scenario_2_core_audit.log")
    
    # Extraction globale des logs AMF
    all_amf_logs = exec_cmd("docker logs oai-amf")
    
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(all_amf_logs)
        
    print("[AUDIT] Extraction des registres AMF effectuée.")
    
    # Recherche sémantique intelligente dans l'historique complet
    if "Connected" in all_amf_logs and "5GMM-REGISTERED" in all_amf_logs:
        print("\n✅ DIAGNOSTIC : Signalisation saine. Historique gNB connecté et UE authentifié validé.")
    else:
        print("\n⚠️ DIAGNOSTIC ANOMALIE : Aucune trace d'UE enregistré trouvée dans les logs AMF.")

if __name__ == "__main__":
    if os.geteuid() != 0:
        print("❌ Erreur : Relancez avec 'sudo'.")
        exit(1)
        
    print("⚡ DÉMARRAGE DU FRAMEWORK DE MONITORING 5G AUTOMATISÉ ⚡")
    executer_scenario_2()  
    executer_scenario_1()  
    
    print("\n" + "="*60)
    print(f"🎉 Exécution terminée. Vérifiez à nouveau le dossier : {LOG_DIR}")
    print("="*60)
