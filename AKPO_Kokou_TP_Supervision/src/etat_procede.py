import time
from src.alarm_manager import AlarmManager

class EtatProcede:
    """
    Modèle d'état du procédé industriel (Section 20).
    """
    
    # Adresses Modbus
    ADR_FORC_MAR = 201
    ADR_FORC_ARR = 202
    ADR_SUP_CYC_R = 300
    ADR_SUP_CYC_V = 301
    ADR_SUP_CYC_M = 302
    ADR_SUP_CONV1 = 303
    ADR_SUP_CONV2 = 304
    ADR_SUP_CONV3 = 305
    ADR_DEBIT_1 = 11
    ADR_DEBIT_2 = 12
    ADR_DEBIT_3 = 13
    ADR_SUP_NIV_C = 30

    def __init__(self):
        self.data = {
            "communication_ok": False,
            "systeme": False,
            "remplissage": False,
            "embouteillage": False,
            "p1": False,
            "p2": False,
            "p3": False,
            "niveau": 0,
            "niveau_pct": 0.0,
            "debit_1": 0,
            "debit_2": 0,
            "debit_3": 0,
            "phase": "INCONNU",
            "alarmes": []
        }
        self.alarms = AlarmManager()
        
    def lire_etat(self, modbus_service):
        """Lit toutes les variables et retourne l'état structuré (Section 10)."""
        if not modbus_service.is_connected():
            self.data["communication_ok"] = False
            self.data["phase"] = "COMMUNICATION_PERDUE"
            self.data["alarmes"] = ["Perte de communication Modbus"]
            return self.data

        # Lecture des variables
        s_m = modbus_service.lire_bit(self.ADR_SUP_CYC_M)
        s_r = modbus_service.lire_bit(self.ADR_SUP_CYC_R)
        s_v = modbus_service.lire_bit(self.ADR_SUP_CYC_V)
        p1 = modbus_service.lire_bit(self.ADR_SUP_CONV1)
        p2 = modbus_service.lire_bit(self.ADR_SUP_CONV2)
        p3 = modbus_service.lire_bit(self.ADR_SUP_CONV3)
        au = modbus_service.lire_bit(self.ADR_FORC_ARR)
        
        d1 = modbus_service.lire_registre(self.ADR_DEBIT_1)
        d2 = modbus_service.lire_registre(self.ADR_DEBIT_2)
        d3 = modbus_service.lire_registre(self.ADR_DEBIT_3)
        niv = modbus_service.lire_registre(self.ADR_SUP_NIV_C)
        
        if None in [s_m, s_r, s_v, p1, p2, p3, d1, d2, d3, niv, au]:
            self.data["communication_ok"] = False
            return self.data

        self.data["communication_ok"] = True
        self.data["systeme"] = s_m
        self.data["remplissage"] = s_r
        self.data["embouteillage"] = s_v
        self.data["p1"] = p1
        self.data["p2"] = p2
        self.data["p3"] = p3
        self.data["au_actif"] = au
        self.data["debit_1"] = d1
        self.data["debit_2"] = d2
        self.data["debit_3"] = d3
        self.data["niveau"] = niv
        self.data["niveau_pct"] = (niv / 10000.0) * 100.0
        
        self.data["phase"] = self.determiner_phase(self.data)
        self.data["alarmes"] = self.alarms.verifier_alarmes(self.data, self.data["alarmes"])
        
        return self.data

    def determiner_phase(self, etat):
        if not etat.get("communication_ok"): return "COMMUNICATION_PERDUE"
        if etat.get("au_actif"): return "ARRET_URGENCE"
        
        s_m = etat.get("systeme")
        s_r = etat.get("remplissage")
        s_v = etat.get("embouteillage")
        
        if s_r and s_v: return "ETAT_INCOHERENT"
        if not s_m: return "ARRET"
        if s_r: return "REMPLISSAGE/MELANGE"
        if s_v: return "EMBOUTEILLAGE"
        return "ATTENTE"

    def valider_debit(self, valeur):
        return self.alarms.valider_debit(valeur, self.data["alarmes"])
