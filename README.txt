=== README - PROJET DE SUPERVISION INDUSTRIELLE ===
Auteur : AKPO Kokou
École : EILCO - ING1

1. BIBLIOTHÈQUES NÉCESSAIRES
- Python 3.12+
- pyModbusTCP (pip install pyModbusTCP)
- pygame (pip install pygame)

2. ORDRE DE LANCEMENT
Une fois que son environement est cree en python il faut lancer:
- D'abord : python TP/automate_jus_visuel.py
- Ensuite : python TP/supervision_graphique.py
- Apres : python TP/supervision_terminal.py

3. COMMANDES DISPONIBLES
- IHM Graphique : 
  * Clics : Boutons Démarrer, Arrêt, Reset. Saisie des débits dans le tableau de droite.
  * Clavier : M (Marche), A (Arrêt), R (Reset). Touches 1, 2, 3 pour sélectionner rapidement un débit. Touche Echap pour annuler une saisie.
- Terminal : Touches M (Marche), A (Arrêt), R (Reset), D (Modifier 3 débits).

4. FONCTIONNALITÉS RÉALISÉES
- Couche Modbus isolée (ModbusService)
- Modèle d'état (EtatProcede) avec déduction des phases
- Interface graphique pro (ISA-101)
- 7 alarmes implémentées (incluant niveau bloqué)
- Historique CSV synchrone
- Gestion des erreurs de communication

5. LIMITES CONNUES
- Interface optimisée pour 1300x800.
- Saisie débits uniquement par clavier (pas de pavé numérique tactile).
