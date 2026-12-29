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
