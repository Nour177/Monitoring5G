import os
import config

class BaseTest:
    """Classe abstraite pour standardiser l'écriture de futurs tests"""
    def __init__(self, name):
        self.name = name
        self.log_dir = config.LOG_DIR
        os.makedirs(self.log_dir, exist_ok=True)

    def run(self):
        raise NotImplementedError("Chaque scénario doit implémenter la méthode run()")