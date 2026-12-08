# Application déployée sur OpenShift (Tekton, Routes, SCC)

Une petite API Python déployée sur **Red Hat OpenShift** (Developer Sandbox) avec les objets propres à OpenShift, construite par un pipeline **OpenShift Pipelines (Tekton)** et vérifiée par GitHub Actions.

```
GitHub ──push──> GitHub Actions : tests, validation des manifestes, image sous UID arbitraire
                      │ oc login (jeton de compte de service)
                      ▼
          OpenShift : PipelineRun Tekton
             tests (pytest) ──> BuildConfig (image dans le registre interne) ──> rollout
                                         │ ImageStream : redéploiement automatique
                                         ▼
          Route HTTPS (edge, HTTP → HTTPS) ──> Service ──> Deployment (2 à 4 pods, SCC restricted-v2)
```

## Ce que montre le projet

| OpenShift | Rôle dans le projet |
|---|---|
| **Route** | exposition HTTPS par le routeur OpenShift, HTTP redirigé vers HTTPS |
| **BuildConfig + ImageStream** | image construite dans le cluster depuis Git ; le Deployment se met à jour tout seul quand une nouvelle image arrive |
| **SCC restricted-v2** | aucun UID fixe : OpenShift lance le pod sous un UID aléatoire, non root, sans capacités |
| **OpenShift Pipelines (Tekton)** | pipeline tests → image → déploiement, exécuté dans le cluster |
| **NetworkPolicy** | seul le routeur OpenShift peut joindre l'API |
| **HPA + PodDisruptionBudget** | 2 à 4 pods selon la charge CPU, toujours au moins un disponible |

## Ce que la CI vérifie

| Vérification | Comment |
|---|---|
| Application | tests pytest |
| Manifestes | `kustomize` puis validation par schéma des objets Kubernetes ; les objets OpenShift et Tekton sont validés par le cluster au déploiement |
| Sécurité | pas de root, pas d'UID fixe, capacités retirées, limites de ressources, redirection HTTPS |
| Image | démarre sous un UID arbitraire (1000740000:0), comme sur OpenShift |
| Cluster (si configuré) | pipeline Tekton réussi, route HTTPS joignable, HTTP redirigé, pod sous UID aléatoire avec la SCC `restricted-v2`, 2 réplicas prêts |

## Lancer sur le Developer Sandbox

1. Créer un compte sur [developers.redhat.com/developer-sandbox](https://developers.redhat.com/developer-sandbox).
2. Dans le namespace `<utilisateur>-dev`, créer un compte de service pour la CI et lui donner le rôle `edit` :
   ```bash
   oc create sa github-ci
   oc policy add-role-to-user edit -z github-ci
   oc create token github-ci --duration=720h
   ```
3. Dans GitHub, ajouter les secrets `OPENSHIFT_SERVER` (URL de l'API) et `OPENSHIFT_TOKEN` (le jeton ci-dessus).
4. Pousser sur `main` : la CI déploie et vérifie.
