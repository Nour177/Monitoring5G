import os
import sys
from tests.test_scenario_amf import TestScenarioAMF
from tests.test_scenario_ping import TestScenarioPing

def main():
    if os.geteuid() != 0:
        print("❌ Erreur : Ce framework nécessite des privilèges root (sudo).")
        sys.exit(1)

    print("⚡ [5G MONITORING FRAMEWORK] Lancement de la suite de tests ⚡")
    
    # Liste des scénarios à exécuter (Facile d'en ajouter de nouveaux ici dans le futur)
    scenarios = [
        TestScenarioAMF(),
        TestScenarioPing()
    ]
    
    for test in scenarios:
        print(f"\n============================================================")
        print(f"🏃 Exécution : {test.name}")
        print(f"============================================================")
        
        success, message = test.run()
        
        if success:
            print(f"✅ RÉSULTAT : SUCCÈS - {message}")
        else:
            print(f"❌ RÉSULTAT : ÉCHEC - {message}")

if __name__ == "__main__":
    main()