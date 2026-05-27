import csv
import time
import os

class HistoriqueCSV:
    """
    Enregistreur de données au format CSV pour la supervision (Section 20).
    """
    def __init__(self, filename="historique.csv"):
        self.filename = filename
        self.last_log_time = 0
        self.header = ["time", "phase", "level", "level_pct", "d1", "d2", "d3", "p1", "p2", "p3", "alarms"]
        
        with open(self.filename, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(self.header)

    def enregistrer_historique(self, etat, interval=1.0):
        """Écrire les données dans le CSV selon Section 20."""
        now = time.time()
        if now - self.last_log_time >= interval:
            row = [
                time.strftime("%Y-%m-%d %H:%M:%S"),
                etat.get("phase", ""),
                etat.get("niveau", 0),
                f"{etat.get('niveau_pct', 0.0):.1f}",
                etat.get("debit_1", 0),
                etat.get("debit_2", 0),
                etat.get("debit_3", 0),
                int(etat.get("p1", 0)),
                int(etat.get("p2", 0)),
                int(etat.get("p3", 0)),
                " | ".join(etat.get("alarmes", []))
            ]
            with open(self.filename, mode='a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(row)
            self.last_log_time = now
