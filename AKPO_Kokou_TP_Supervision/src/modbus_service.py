from pyModbusTCP.client import ModbusClient
import logging

class ModbusService:
    """
    Couche de communication robuste pour Modbus TCP.
    Isole la bibliothèque pyModbusTCP du reste de l'application.
    """
    def __init__(self, host="127.0.0.1", port=9502, unit_id=1):
        self.client = ModbusClient(
            host=host,
            port=port,
            unit_id=unit_id,
            auto_open=True,
            auto_close=False,
            timeout=2.0
        )
        self.connected = False
        
    def connecter(self):
        if not self.client.is_open:
            self.connected = self.client.open()
        else:
            self.connected = True
        return self.connected

    def deconnecter(self):
        self.client.close()
        self.connected = False

    def lire_bit(self, adresse):
        """Lit un Coil."""
        result = self.client.read_coils(adresse, 1)
        if result is None:
            self.connected = False
            return None
        self.connected = True
        return result[0]

    def lire_registre(self, adresse):
        """Lit un Holding Register."""
        result = self.client.read_holding_registers(adresse, 1)
        if result is None:
            self.connected = False
            return None
        self.connected = True
        return result[0]

    def ecrire_bit(self, adresse, valeur):
        """Écrit un Coil."""
        success = self.client.write_single_coil(adresse, bool(valeur))
        if not success:
            self.connected = False
        return success

    def ecrire_registre(self, adresse, valeur):
        """Écrit un Holding Register."""
        success = self.client.write_single_register(adresse, int(valeur))
        if not success:
            self.connected = False
        return success

    def is_connected(self):
        return self.client.is_open and self.connected
