# Objectifs de fraîcheur (SLO)

Deux notions distinctes :

| Mesure | Objectif | Pourquoi |
|---|---|---|
| Fraîcheur du pipeline : dernier run réussi | moins de 26 h | Un run par jour à 06:00, 2 h de marge |
| Fraîcheur météo : dernière heure disponible | moins de 7 jours | L'archive Open-Meteo a quelques jours de retard |
| Fraîcheur eCO2mix consolidé : dernier relevé | moins de 90 jours | La source publie avec environ 2 mois de retard (68 jours au 07/11/2026) |
| Rejets en quarantaine | moins de 0,01 % des lignes | 120 lignes sur 2,87 M aujourd'hui (0,004 %) |

La fraîcheur eCO2mix se mesure en jours, pas en minutes : c'est une propriété de la source consolidée.
Le niveau 3 (source temps réel, retard H-2) viendrait resserrer cet objectif.