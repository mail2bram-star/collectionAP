# Contrôles effectués — Collection AP

Date : 24 décembre 2026.

**35 contrôles automatisés réussis**, couvrant notamment les recherches combinées, l’ajout, la modification, la vente et son annulation, l’archivage, l’import d’une photo, l’export complet, la fusion et la restauration, ainsi que l’authentification et les conflits de révision du serveur.

## Méthode et limites

Le serveur a été testé sur HTTP local avec une vraie base SQLite. L’interface a été exécutée dans Chromium, en grand écran et en format mobile de 390 pixels. Les politiques du navigateur de l’environnement interdisant la navigation directe vers les fichiers et localhost, les interactions ont utilisé un pont de test limité à l’API de l’application elle-même. Ce pont n’est pas livré dans le site.

La persistance IndexedDB de la version autonome n’a pas pu être testée dans cette origine de navigateur opaque. Le mode temporaire et son avertissement ont été vérifiés. La persistance SQLite et le transfert complet par JSON ont été testés.

Les ressources d’images externes n’étaient pas accessibles depuis l’environnement de test. L’interface de remplacement et le traitement des erreurs sont testés, mais pas la réussite d’une recherche Open Library en direct ni la pérennité des URL de couvertures. Les URL illustratives proviennent des pages consultées des ayants droit et de Bédéthèque.

Aucune cote n’est préremplie. Aucune mise en ligne, aucun audit complet de sécurité et aucun test déploiement Docker n’ont été effectués. Les 379 fiches signalées restent à examiner par le collectionneur. Toutes les valeurs et fiches fictives utilisées pour les tests ont été exclues des livrables.

## Détail des contrôles

1. API loads all 1303 records
2. API writes transactionally
3. API survives fresh connection
4. API rejects stale writes
5. API rejects cross-origin writes
6. Database is never publicly served
7. Host-header protection
8. API rejects invalid monetary data
9. 24-card paginated initial view
10. Title search
11. Author filter
12. Combined author, series, edition-year search
13. Edition-year distinction visible
14. New album saves and renders text safely
15. Actual SQLite contains added album
16. Edit and valuation saved
17. Sale preserves record and price
18. Sale can be reversed
19. Complete JSON export
20. All 15 original documents browseable
21. Source text search
22. Offline cover-search failure is handled
23. Desktop no horizontal overflow
24. Mobile no horizontal overflow
25. Mobile navigation works
26. No unhandled browser JavaScript errors
27. Unauthenticated request rejected
28. Authenticated request accepted
29. Invalid backup rejected before mutation
30. Import merge adds only new IDs
31. Pre-restoration backup contains original state
32. Photo upload compressed and persisted
33. Archive preserves recoverable record
34. Full restore returns exact original record count
35. Restored catalogue is source-based with no invented valuations
