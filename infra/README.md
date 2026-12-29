# Infrastruktura Azure (Bicep)

Aplikacja nie działa w Azure. Szablon tworzy grupę zasobów i pusty rejestr
Azure Container Registry (SKU Basic). Obrazy Dockera zostają w GHCR.

`main.bicep` działa na poziomie subskrypcji (`targetScope = 'subscription'`),
bo grupa zasobów powstaje właśnie tam. Rejestr jest w module `modules/acr.bicep`.
Parametry (region, prefiks nazw, tagi `owner` i `course`) są w `parameters.json`.
Wdrożenie zwraca `loginServer`, czyli adres logowania do rejestru.

Nazwa ACR może zawierać tylko litery i cyfry i musi być unikalna w całym Azure.
Szablon składa ją z prefiksu i skrótu identyfikatora subskrypcji.

## Wdrożenie

Wymagane jest Azure CLI i zalogowanie (`az login`). Komendy uruchamiaj z katalogu
głównego repozytorium.

```
az deployment sub create --location westeurope --template-file infra/main.bicep --parameters infra/parameters.json
```

Przy prefiksie `devops` powstaje grupa zasobów `devops-rg`.

## Usunięcie zasobów

```
az group delete --name devops-rg --yes
```
