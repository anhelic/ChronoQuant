# Backend 

REST API w FastAPI dla projektu ChronoQuant: przechowuje godzinowe ceny BTC/USDT z Binance
oraz prognozy modeli ML i udostępnia frontendowi dane do wykresów i porównania skuteczności modeli.

> **Status:** w budowie. Gotowe: konfiguracja, baza danych, migracje, model użytkownika,
> hashowanie haseł, tokeny JWT, logowanie (`POST /auth/login`), autoryzacja endpointów
> (`GET /auth/me`, uprawnienia admina), skrypt tworzący konto admina,
> Docker Compose, testy, CI (GitHub Actions).
> W planach: dane rynkowe i prognozy.

## Stack

| Co | Czym |
|---|---|
| Język | Python 3.13 |
| Zarządzanie zależnościami | [uv](https://docs.astral.sh/uv/) |
| API | FastAPI + Uvicorn |
| Baza danych | SQLite (SQLAlchemy 2.0) |
| Migracje | Alembic |
| Auth | JWT (PyJWT), hasła hashowane bcryptem |
| Testy / jakość kodu | pytest, Ruff |

## Szybki start (Docker)

Najprostszy sposób, np. dla frontendu: nie trzeba instalować Pythona ani uv.
Potrzebny jest tylko [Docker Desktop](https://www.docker.com/products/docker-desktop/) (uruchomiony).

1. Utwórz `backend/.env` na podstawie przykładu i uzupełnij `SECRET_KEY`, `ADMIN_EMAIL`,
   `ADMIN_PASSWORD` (opis zmiennych niżej):

   ```bash
   cp backend/.env.example backend/.env
   ```

2. Z **głównego folderu repo** (tam, gdzie jest `compose.yaml`):

   ```bash
   docker compose up --build
   ```

   Przy każdym starcie kontener sam stosuje migracje, tworzy konto admina (jeśli go nie ma)
   i uruchamia API.

3. API: <http://127.0.0.1:8000/docs>. Status kontenera (`healthy` = API i baza działają):
   `docker compose ps`.

| Polecenie | Co robi |
|---|---|
| `docker compose up --build -d` | start w tle (po zmianach w kodzie przebudowuje obraz) |
| `docker compose logs -f api` | logi API na żywo |
| `docker compose down` | zatrzymanie; **dane w bazie zostają** (wolumen `chronoquant_db-data`) |
| `docker compose down -v` | zatrzymanie i **usunięcie bazy** (start od zera) |

W kontenerze baza jest w wolumenie Dockera (`/data/app.db`), a nie w `backend/app.db`:
to dwie osobne bazy.

## Szybki start (ręcznie, do developmentu backendu)

Wygodniejszy przy pisaniu kodu backendu (`--reload`, debugger, szybkie testy).

Wszystkie komendy uruchamiaj **z folderu `backend/`**.

1. Zainstaluj [uv](https://docs.astral.sh/uv/getting-started/installation/) (Python 3.13 uv pobierze sam).

2. Zainstaluj zależności:

   ```bash
   uv sync
   ```

3. Utwórz plik `.env` na podstawie przykładu:

   ```bash
   cp .env.example .env
   ```

   Wygeneruj klucz i wklej go jako `SECRET_KEY` w `.env`. Ustaw też własne
   `ADMIN_EMAIL` i `ADMIN_PASSWORD` (dane konta admina, patrz krok 5):

   ```bash
   uv run python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   Plik `.env` jest w `.gitignore` – **nigdy go nie commituj**.

4. Utwórz bazę danych (zastosuj migracje):

   ```bash
   uv run alembic upgrade head
   ```

5. Utwórz konto admina (dane z `ADMIN_EMAIL` i `ADMIN_PASSWORD` w `.env`):

   ```bash
   uv run python -m scripts.seed
   ```

   Skrypt można uruchamiać wielokrotnie: jeśli konto już istnieje, nic nie zmienia.

6. Uruchom serwer:

   ```bash
   uv run uvicorn app.main:app --reload
   ```

7. Otwórz dokumentację API: <http://127.0.0.1:8000/docs>

## Zmienne środowiskowe

| Zmienna | Wymagana | Domyślnie | Opis |
|---|---|---|---|
| `SECRET_KEY` | tak | – | Klucz do podpisywania tokenów JWT (min. 32 znaki, losowy) |
| `DATABASE_URL` | nie | `sqlite:///./app.db` | Adres bazy danych |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | nie | `60` | Ważność tokenu logowania |
| `ADMIN_EMAIL` | tylko dla seeda | – | E-mail konta admina tworzonego przez `scripts.seed` |
| `ADMIN_PASSWORD` | tylko dla seeda | – | Hasło konta admina |
| `CORS_ORIGINS` | nie | `["http://localhost:5173","http://127.0.0.1:5173"]` | Lista (JSON) adresów, z których frontend w przeglądarce może wołać API |

## Dla frontendu

- Pełna, zawsze aktualna lista endpointów: <http://127.0.0.1:8000/docs> (Swagger)
  lub surowa specyfikacja OpenAPI: `/openapi.json`.
- Daty w odpowiedziach: UTC, format ISO 8601.
- **CORS:** API przyjmuje zapytania z przeglądarki tylko z adresów w `CORS_ORIGINS`
  (domyślnie serwer deweloperski Vite: `http://localhost:5173` i `http://127.0.0.1:5173`).
  Jeśli frontend działa na innym adresie, dopisz go w `backend/.env`, np.
  `CORS_ORIGINS=["http://localhost:3000"]`, i zrestartuj API. Inaczej przeglądarka zablokuje
  odpowiedzi (błąd CORS w konsoli), mimo że w Swaggerze i `curl` wszystko działa.
- `GET /health`: `200 {"status": "ok"}`, gdy API i baza działają; `503`, gdy baza nie odpowiada.

### Logowanie

Odczyt danych jest publiczny. Logowanie jest potrzebne tylko do operacji admina.

`POST /auth/login`. Body wysyłasz jako **formularz** (`application/x-www-form-urlencoded`), **nie JSON**:

| Pole | Wartość |
|---|---|
| `username` | adres e-mail (nazwa pola wynika ze standardu OAuth2) |
| `password` | hasło |

```ts
const response = await fetch("http://127.0.0.1:8000/auth/login", {
  method: "POST",
  body: new URLSearchParams({ username: email, password }),
});
```

Odpowiedzi:

- `200`: `{"access_token": "<token>", "token_type": "bearer"}`
- `401`: `{"detail": "Incorrect email or password"}` (ten sam komunikat dla złego e-maila i złego hasła)
- `422`: brak wymaganego pola w formularzu

Token dołączasz do zapytań wymagających logowania w nagłówku:

```
Authorization: Bearer <token>
```

Token jest ważny 60 minut (`ACCESS_TOKEN_EXPIRE_MINUTES`). Po wygaśnięciu API zwróci `401`
i trzeba zalogować się ponownie.

W Swaggerze (`/docs`) zalogujesz się przyciskiem **Authorize** (kłódka w prawym górnym rogu),
np. kontem admina z `.env` (krok 5 szybkiego startu).

`GET /auth/me` zwraca dane zalogowanego użytkownika:

```json
{"id": 1, "email": "admin@example.com", "role": "admin", "is_active": true, "created_at": "2026-01-01T00:00:00Z"}
```

- `401`: brak tokenu, token nieważny lub wygasły, konto usunięte albo zablokowane – zaloguj się ponownie
- `403`: zalogowany, ale bez uprawnień admina (dotyczy endpointów administracyjnych)

## Testy i jakość kodu

```bash
uv run pytest                 # testy
uv run ruff check .           # linter
uv run ruff format .          # formatowanie
```

Przed każdym commitem wszystkie trzy muszą przechodzić bez błędów.

### CI (GitHub Actions)

Przy każdym Pull Requeście zmieniającym `backend/` (oraz po merge do `main`) GitHub uruchamia
[`.github/workflows/backend.yml`](../.github/workflows/backend.yml):

- **Ruff + pytest**: te same trzy sprawdzenia co wyżej (`ruff format` w trybie `--check`),
- **Docker build + smoke test**: buduje obraz, uruchamia kontener i czeka na `200` z `/health`.

Wynik widać w zakładce **Checks** PR-a. Nie merguj PR-a z czerwonym krzyżykiem. Jeśli coś pada,
kliknij **Details** przy nieudanym kroku: log pokazuje ten sam błąd, który zobaczysz lokalnie.

## Struktura

```
backend/
├── app/
│   ├── main.py          # aplikacja FastAPI, rejestracja routerów
│   ├── core/            # konfiguracja, baza danych, bezpieczeństwo (hash, JWT)
│   └── auth/            # użytkownicy i logowanie
├── alembic/versions/    # migracje bazy danych
├── scripts/             # skrypty uruchamiane ręcznie (seed.py – konto admina)
├── tests/               # testy pytest (conftest.py – wspólne fixtury)
├── Dockerfile           # obraz API (uruchamiany przez ../compose.yaml)
├── .dockerignore        # pliki pomijane przy budowaniu obrazu (.venv, .env, baza)
├── .env.example         # wzór konfiguracji
└── pyproject.toml       # zależności i konfiguracja narzędzi
```

Każdy moduł (np. `auth/`, później `market/`) ma warstwy:
`router.py` (HTTP) → `service.py` (logika) → `models.py` (tabele w bazie),
plus `schemas.py` (formaty danych wejściowych i wyjściowych API).

## Praca z zależnościami

```bash
uv add <paczka>           # nowa zależność aplikacji
uv add --dev <paczka>     # narzędzie tylko do developmentu (np. testy)
uv sync                   # po `git pull`, jeśli zmienił się uv.lock
```

`pyproject.toml` i `uv.lock` zawsze commitujemy razem.

## Migracje bazy danych

Po zmianie modelu w `models.py`:

```bash
uv run alembic revision --autogenerate -m "opis zmiany"
```

**Zawsze przejrzyj wygenerowany plik** w `alembic/versions/` przed zastosowaniem, potem:

```bash
uv run alembic upgrade head
```

Nie edytuj migracji, które są już na `main` – zamiast tego utwórz nową.

## Workflow Git

1. `git switch main && git pull`
2. `git switch -c feature/nazwa-funkcji`
3. Commity w stylu [Conventional Commits](https://www.conventionalcommits.org/):
   `feat(auth): add login endpoint`, `fix: ...`, `test: ...`, `docs: ...`
4. `git push -u origin feature/nazwa-funkcji` i Pull Request do `main`
5. Merge po review
