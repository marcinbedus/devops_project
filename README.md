# Projekt DevOps: Flask + Nginx + PostgreSQL

Aplikacja Flask z bazą PostgreSQL za Nginx, uruchamiana w Dockerze.

## Uruchomienie

```
git clone https://github.com/marcinbedus/devops_project.git
cd devops_project
cp .env.example .env
docker compose up -d --build
```

Aplikacja: http://localhost:8080

## Sprawdzenie

```
curl -i http://localhost:8080/health
docker compose ps -a
```

`/health` zwraca 200 i `"db": "ok"`.
`migration_runner` jest w stanie `Exited (0)`, a `db_monitor` w stanie `Up (healthy)`.

## Architektura

```
przeglądarka / curl
        |
        v
     nginx :8080
        |
     front_net
        |
      app :5000
        |
     back_net
        |
      db :5432

migration_runner  (jednorazowo, back_net)
db_monitor        (stale, back_net)
```

Z hosta dostępny jest tylko Nginx na porcie 8080. Aplikacja i baza nie wystawiają portów. Nginx nie widzi bazy.

## CI i CD

- CI: https://github.com/marcinbedus/devops_project/actions/runs/52512537738
- CD: https://github.com/marcinbedus/devops_project/actions/runs/52512992248

CD działa na runnerze GitHuba, bez self-hosted runnera. Start: ręcznie albo tag `v*`.
Pobiera obraz z GHCR, uruchamia stos, sprawdza `/health` i zatrzymuje kontenery.

## Azure

Aplikacja nie działa w Azure. Bicep tworzy grupę zasobów i pusty rejestr ACR.
Komendy są w `infra/README.md`.

Wynik wdrożenia:

![Wynik wdrożenia Bicep](docs/azure-deployment.png)

Zasoby usunięto po wdrożeniu, żeby nie generować kosztów.
