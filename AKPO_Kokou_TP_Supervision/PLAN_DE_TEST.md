# PLAN DE TEST - SUPERVISION UNITÉ DE JUS
Étudiant : AKPO Kokou

| Test | Action | Résultat attendu (Support) | Statut | Observations / Corrections |
|:---|:---|:---|:---|:---|
| **Connexion Modbus** | Lancer la supervision avec le simulateur ouvert | Connexion réussie | **REUSSI** | L'indicateur "LIAISON API OK" s'allume en vert. ModbusService opérationnel. |
| **Observer phases** | Observer remplissage et embouteillage | Lecture phases, niveau, pompes | **REUSSI** | La phase affichée est correcte. P1/P2 sont actives en remplissage, P3 en embouteillage. |
| **Comparer la jauge** | Comparer la jauge avec le simulateur | Jauge cohérente avec le niveau | **REUSSI** | La jauge évolue de façon fluide et proportionnelle, le % est exact. |
| **Commande marche** | Appuyer sur démarrer | Le cycle démarre | **REUSSI** | L'automate réagit immédiatement et passe de l'état ARRET à REMPLISSAGE. |
| **Arrêt urgence** | Déclencher l'arrêt urgence | Le système s'arrête, alarme affichée | **REUSSI** | L'alarme "Arrêt d'urgence actif" s'affiche en rouge, l'état devient ARRET_URGENCE. |
| **Reset arrêt** | Réinitialiser l'arrêt urgence | Le système peut redémarrer | **REUSSI** | L'acquittement Modbus supprime l'alarme et ramène le système en attente. |
| **Modification débit valide** | Saisir une valeur entre 0 et 500 | Débit modifié | **REUSSI** | L'automate enregistre bien la nouvelle valeur et les flux s'adaptent. |
| **Modification débit invalide** | Saisir une valeur incorrecte (ex: 700 ou -10) | Valeur refusée | **REUSSI** | L'alarme "Valeur utilisateur refusée" s'affiche. Aucune écriture Modbus n'est effectuée. |
| **Perte communication** | Fermer le simulateur pendant la supervision | Alarme affichée, programme encore actif | **REUSSI** | L'IHM fige ses données, affiche "COMMUNICATION_PERDUE" et désactive les boutons. Pas de crash. |
| **Historique CSV** | Laisser tourner 20 secondes | Fichier CSV créé et rempli | **REUSSI** | Fichier `historique.csv` structuré et mis à jour toutes les secondes sans ralentir l'IHM. |
| **Alarme niveau bloqué** | Provoquer ou simuler un niveau non évolutif | Alarme affichée après délai | **REUSSI** | Après 5 secondes sans variation en phase active, l'alarme "Niveau bloqué" apparaît. |
