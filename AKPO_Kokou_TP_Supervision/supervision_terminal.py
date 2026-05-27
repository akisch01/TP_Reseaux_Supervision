import time
import sys
import os
import threading
from src.modbus_service import ModbusService
from src.etat_procede import EtatProcede

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

class TerminalSupervision:
    def __init__(self):
        self.modbus = ModbusService()
        self.state = EtatProcede()
        self.running = True
        self.is_typing = False # Empêche le refresh pendant la saisie

    def display_loop(self):
        while self.running:
            if not self.is_typing:
                self.state.lire_etat(self.modbus)
                data = self.state.data
                clear_screen()
                print("====================================================")
                print(f" SUPERVISION TERMINALE (DIAGNOSTIC) - {time.strftime('%H:%M:%S')}")
                print("====================================================")
                print(f" Statut LIAISON   : {'[OK]' if data['communication_ok'] else '[DEFAUT]'}")
                print(f" Phase Actuelle   : {data['phase']}")
                print("----------------------------------------------------")
                print(f" Niveau Cuve      : {data['niveau']} / 10000 ({data['niveau_pct']:.1f}%)")
                print(f" Pompes           : P1={int(data['p1'])} | P2={int(data['p2'])} | P3={int(data['p3'])}")
                print(f" Débits actuels   : D1={data['debit_1']} | D2={data['debit_2']} | D3={data['debit_3']}")
                print("----------------------------------------------------")
                print(" Alarmes actives  :")
                if not data['alarmes']: print("  > Système Nominal")
                for alarme in data['alarmes']: print(f"  [!] {alarme}")
                print("====================================================")
                print(" COMMANDES : [M] Marche | [A] Arrêt Urgence | [R] Reset | [D] Débits | [Q] Quitter")
                print(" > ", end="", flush=True)
            time.sleep(1.0)

    def run(self):
        if not self.modbus.connecter():
            print("ERREUR : L'automate (simulateur) est injoignable sur 127.0.0.1:9502")
            return

        # Lancer l'affichage en arrière-plan
        threading.Thread(target=self.display_loop, daemon=True).start()

        try:
            while self.running:
                cmd = input().upper()
                if cmd == 'M': 
                    self.modbus.ecrire_bit(201, True)
                elif cmd == 'A': 
                    self.modbus.ecrire_bit(202, True)
                elif cmd == 'R': 
                    self.modbus.ecrire_bit(202, False)
                elif cmd == 'D':
                    self.is_typing = True
                    try:
                        print("\n--- Modification des Consignes ---")
                        d1 = input("Nouveau débit D1 (Orange) [0-500] : ")
                        d2 = input("Nouveau débit D2 (Pomme)  [0-500] : ")
                        d3 = input("Nouveau débit D3 (Sortie) [0-500] : ")
                        
                        # Validation via le modèle d'état (Centralisation de la logique)
                        if self.state.valider_debit(d1) and self.state.valider_debit(d2) and self.state.valider_debit(d3):
                            self.modbus.ecrire_registre(11, int(d1))
                            self.modbus.ecrire_registre(12, int(d2))
                            self.modbus.ecrire_registre(13, int(d3))
                            print(">> Consignes envoyées avec succès.")
                        else:
                            print(">> ERREUR : Valeurs refusées (voir alarmes).")
                        time.sleep(1)
                    except Exception as e:
                        print(f">> Erreur de saisie : {e}")
                    self.is_typing = False
                elif cmd == 'Q': 
                    self.running = False
        except KeyboardInterrupt:
            self.running = False
        finally:
            self.modbus.deconnecter()
            print("\nSupervision arrêtée.")

if __name__ == "__main__":
    app = TerminalSupervision()
    app.run()
