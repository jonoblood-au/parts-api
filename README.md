# Parts API

Second consumer of the [OpenShift platform](https://github.com/jonoblood-au/platform-workflows). The catalogue is synthetic, read-only and safe to reset. No warehouse integration or persistent storage is needed.

| GET | Response |
|---|---|
| `/` | Application version, environment and Git revision |
| `/healthz` | Health status |
| `/parts` | All items with a reorder flag |
| `/parts/FLT-205` | One matching item, or HTTP 404 for an unknown SKU |

## Run locally in Fish

```fish
python3 -m unittest discover -s app -v
env APP_ENV=Local REVISION=(git rev-parse HEAD) python3 app/server.py
```

In a second shell, run `curl -fsS http://localhost:8080/parts | jq .`. An item needs reordering when stock is at or below its reorder threshold.

## Delivery

The [caller](.github/workflows/delivery.yml) pins Helm workflow v2.1.0 and uses chart container-app 0.1.0. Only the two values files, service accounts and caller belong to this consumer. The platform owns the templates and delivery implementation.

| Environment | Release | Account | Configuration |
|---|---|---|---|
| dev | parts-api | parts-deployer | [DEV values](deploy/values-dev.yaml) |
| prod | parts-api-prod | parts-deployer-prod | [PROD values](deploy/values-prod.yaml) |

GitHub environments hold separate short-lived OCP_TOKEN secrets and the OCP_SERVER, OCP_NAMESPACE, OCP_DEPLOYMENT and OCP_URL variables. Both target main. PROD requires a reviewer after DEV passes. CI uses the same image digest for both releases. All releases share a sandbox namespace, so ConfigMap listing and creation span applications. Never store sensitive data in values.

Use the manual first_install option only when both releases are absent. The platform operator provisions each release once during the corresponding gated job. Normal pushes affecting app code, environment values or the caller use Helm upgrades. Keep the revision limit in mind before revision 6.

```fish
set -gx HELM_DRIVER configmap
for app in parts-api parts-api-prod
    helm history $app -n jono-blood-dev
    set host (oc get route $app -n jono-blood-dev -o jsonpath='{.spec.host}')
    curl -fsS "https://$host/parts" | jq .
end
```
