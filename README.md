# Scrabble Stats (2026)

A web app for tracking Scrabble games, players, and stats.

-   Backend: Django + PostgreSQL
-   Frontend: Vue (Vite)
-   Runs via Docker Compose

![App Screenshot](dashboard.png)

------------------------------------------------------------------------

## Getting Started

### 1. Clone the repo

``` bash
git clone https://github.com/aaronphaneuf/scrabble_stats_2026.git
cd scrabble_stats_2026
```

------------------------------------------------------------------------

### 2. Set up environment variables

Copy the example file:

``` bash
cp .env.example .env
```

You can run with the defaults, or edit `.env` if you need to change: -
ports - database credentials - API URL

------------------------------------------------------------------------

### 3. Start the app

``` bash
docker compose up --build
```

Then open:

-   Frontend: http://localhost:9007
-   Backend API: http://localhost:8003/api/

------------------------------------------------------------------------

## First-time setup (database)

In a new terminal:

``` bash
docker compose exec backend python manage.py migrate
```

(Optional) create an admin user:

``` bash
docker compose exec backend python manage.py createsuperuser
```

Admin panel:

http://localhost:8003/admin/

------------------------------------------------------------------------

## Stopping the app

``` bash
docker compose down
```

To remove volumes (wipe database):

``` bash
docker compose down -v
```

------------------------------------------------------------------------

## Updating the app

Pull latest changes:

``` bash
git pull
```

Rebuild containers:

``` bash
docker compose up --build
```

If there are new migrations:

``` bash
docker compose exec backend python manage.py migrate
```

------------------------------------------------------------------------

## Project Structure

    backend/     Django app
    frontend/    Vue frontend
    docker-compose.yml
    .env.example

------------------------------------------------------------------------

## Notes

-   All configuration is handled through `.env`
-   No code changes should be required to run locally
-   Frontend API URL is injected at build time via Docker

------------------------------------------------------------------------

## Troubleshooting

**Port already in use** - Change ports in `.env`

**Frontend can't reach API** - Check `VITE_API_BASE_URL` in `.env` -
Rebuild: `docker compose up --build`

**Database issues**

``` bash
docker compose down -v
docker compose up --build
```
