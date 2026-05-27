import time

class AlarmManager:
    """
    Gestionnaire des alarmes du système de supervision (Section 20).
    """
    def __init__(self):
        self.last_niveau = 0
        self.last_check_time = time.time()
        self.blocked_timer = 0

    def valider_debit(self, valeur, alarmes_actuelles):
        """Validation stricte selon Page 11 du sujet."""
        try:
            val = int(valeur)
            if val < 0 or val > 500:
                if "Valeur utilisateur refusée (Hors plage 0-500)" not in alarmes_actuelles:
                    alarmes_actuelles.append("Valeur utilisateur refusée (Hors plage 0-500)")
                return False
            return True
        except ValueError:
            if "Valeur utilisateur refusée (Entier attendu)" not in alarmes_actuelles:
                alarmes_actuelles.append("Valeur utilisateur refusée (Entier attendu)")
            return False

    def verifier_alarmes(self, etat, alarmes_actuelles):
        """Calcule les alarmes actives à partir de l'état (Section 16 & 17)."""
        alarmes = []
        
        # 1. Arrêt d'urgence
        if etat.get("au_actif"):
            alarmes.append("Arrêt d'urgence actif")
            
        # 2. Incohérence de phase
        if etat.get("phase") == "ETAT_INCOHERENT":
            alarmes.append("Conflit : deux phases actives")
            
        # 3. Débits hors plage (Automate)
        for i in range(1, 4):
            if etat.get(f"debit_{i}", 0) > 500:
                alarmes.append(f"Débit {i} hors plage (>500)")
        
        # 4. Pompe active incohérente avec la phase
        if etat.get("phase") == "REMPLISSAGE/MELANGE" and etat.get("p3"):
            alarmes.append("Pompe P3 active pendant remplissage")
        if etat.get("phase") == "EMBOUTEILLAGE" and (etat.get("p1") or etat.get("p2")):
            alarmes.append("Pompe P1/P2 active pendant embouteillage")
        
        # 5. Niveau bloqué (Alarme temporelle Page 13)
        now = time.time()
        dt = now - self.last_check_time
        if etat.get("systeme") and etat.get("phase") in ["REMPLISSAGE/MELANGE", "EMBOUTEILLAGE"]:
            if abs(etat.get("niveau", 0) - self.last_niveau) < 2:
                self.blocked_timer += dt
            else:
                self.blocked_timer = 0
        else:
            self.blocked_timer = 0
            
        if self.blocked_timer > 5.0:
            alarmes.append("Niveau bloqué (défaut pompe/capteur)")
            
        self.last_niveau = etat.get("niveau", 0)
        self.last_check_time = now
        
        # Conserver les alarmes persistantes (comme les refus de saisie)
        for old_alm in alarmes_actuelles:
            if "Valeur utilisateur" in old_alm and old_alm not in alarmes:
                alarmes.append(old_alm)

        return alarmes
