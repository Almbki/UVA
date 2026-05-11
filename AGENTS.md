# AGENTS.md

## Before you modify anything

- **Git commit first** — always commit or stash current work before making changes. The repo has no CI gate, so a clean rollback point is your only safety net.
- **Python backend uses a virtual environment** — activate `noperson-finally/backend/.venv` before running any Python commands. Never install packages globally.

## Project overview

NoPerson (无人植保) — agricultural drone service platform connecting farmers, drone pilots (flyers), and device owners. Three front-ends share one backend (Java → migrating to Python).

## Repository layout

```
UVA/
├── noperson-finally/          # Main project root (Maven)
│   ├── pom.xml                # Spring Boot 3.5.5, Java 17
│   ├── src/main/java/com/cty/nopersonfinally/   # Backend (legacy Java)
│   │   ├── controller/        # REST controllers (dual-mapped: /auth + /api/auth)
│   │   ├── service/           # Interfaces
│   │   ├── service/impl/      # Implementations (class name casing varies!)
│   │   ├── mapper/            # MyBatis-Plus mappers
│   │   ├── pojo/entity/       # DB entities (Lombok @Data)
│   │   ├── pojo/dto/          # Request DTOs + Result<T> wrapper
│   │   ├── pojo/vo/           # Response view objects
│   │   ├── pojo/enums/        # ResultCode, status enums
│   │   ├── config/            # Security, CORS, MyBatis, JWT, Jackson
│   │   └── utils/             # JWT, OSS, Redis, Geo helpers
│   ├── src/main/resources/
│   │   ├── application.example.yml  # Template — copy to application.yml
│   │   ├── mapper/*.xml       # MyBatis XML mappers
│   │   └── noperson.sql       # Full schema dump
│   ├── backend/               # Python FastAPI backend (new)
│   │   ├── .venv/             # Virtual env (gitignored)
│   │   ├── app/               # Application code
│   │   │   ├── main.py        # FastAPI app entry
│   │   │   ├── config.py      # Settings from .env
│   │   │   ├── database.py    # SQLAlchemy engine + session
│   │   │   ├── models/        # SQLAlchemy ORM models
│   │   │   ├── schemas/       # Pydantic request/response schemas
│   │   │   ├── routers/       # API route handlers
│   │   │   ├── services/      # Business logic
│   │   │   ├── middleware/     # CORS, auth, exception handlers
│   │   │   └── utils/         # JWT, OSS, Redis helpers
│   │   ├── alembic/           # DB migrations
│   │   ├── alembic.ini
│   │   ├── requirements.txt
│   │   ├── .env.example       # Template for secrets
│   │   └── .env               # Actual secrets (gitignored)
│   ├── db_migration/          # Incremental SQL migrations (run in order)
│   ├── frontend/              # Vue 3 + Vite (drone owner web, port 3000)
│   ├── admin-frontend/        # Vue 3 + Vite (admin panel, port 3001)
│   ├── noperson/              # WeChat Mini Program (Skyline renderer)
│   └── upload/                # Local file upload storage
├── fullsql/                   # Periodic full DB dumps
└── package.json               # Root (only @noble/hashes dep)
```

## Quick start commands

### Python Backend (primary, requires MySQL 8 + Redis)
```bash
cd noperson-finally/backend
python -m venv .venv
.venv\Scripts\activate           # Windows
# source .venv/bin/activate      # Linux/Mac
pip install -r requirements.txt
cp .env.example .env             # Edit: DB password, Redis, OSS keys
alembic upgrade head             # Run migrations
uvicorn app.main:app --reload --port 8082
```

### Java Backend (legacy, still in `src/`)
```bash
cd noperson-finally
cp src/main/resources/application.example.yml src/main/resources/application.yml
# Edit application.yml: DB password, Redis, OSS keys
./mvnw spring-boot:run          # Starts on :8082
```

### Frontend (drone owner)
```bash
cd noperson-finally/frontend
npm install
npm run dev                     # Starts on :3000, proxies API → :8082
```

### Admin frontend
```bash
cd noperson-finally/admin-frontend
npm install
npm run dev                     # Starts on :3001, proxies API → :8082
```

### Database setup
```bash
# Option A: full import
mysql -u root -p noperson < noperson-finally/src/main/resources/noperson.sql

# Option B: incremental (run in filename order)
cd noperson-finally/db_migration
bash importSqls.sh              # Runs noperson.sql + all migration scripts
```

## Key configuration facts

- **application.yml is gitignored** — copy from `application.example.yml` and fill in secrets
- **Server port**: 8082 (hardcoded in example config and both Vite proxy configs)
- **Database**: MySQL 8, schema name `noperson`, id strategy `auto` (auto-increment)
- **Redis**: required on localhost:6379 (used for caching, ID generation)
- **MyBatis-Plus**: underscore-to-camel-case enabled; mapper XMLs in `classpath*:mapper/**/*.xml`
- **Swagger UI**: available at `/swagger-ui.html` when running (springdoc-openapi)
- **CORS**: fully open (`*` origins) — both SecurityConfig and CorsConfig allow all

## Architecture patterns

### API response format
All endpoints return `Result<T>`: `{ code: 200, message: "...", data: T }`. Use `Result.ok(data)` / `Result.error(msg)`.

### Dual URL mapping
Most controllers map both `/path` and `/api/path` (e.g., `@RequestMapping({"/auth", "/api/auth"})`). The mini-program uses `/auth/*`, the admin frontend uses `/api/*`.

### Auth flow
- JWT-based, stateless sessions
- `JwtAuthenticationFilter` runs before `UsernamePasswordAuthenticationFilter`
- Public endpoints explicitly listed in `SecurityConfig` — adding new public routes requires updating that whitelist
- `/owner/**` is temporarily fully open (test convenience)

### Service layer
- Interfaces in `service/`, implementations in `service/impl/`
- **Naming inconsistency**: some impls use `*ServiceImpl` (e.g., `AuthServiceImpl`), others use `*Serviceimpl` (lowercase i, e.g., `DemandServiceimpl`). Always search, don't guess.

### Entity layer
- Entities in `pojo/entity/`, use Lombok `@Data`
- DTOs in `pojo/dto/`, VOs in `pojo/vo/`
- Enums in `pojo/enums/` — `ResultCode` defines standard response codes

## Frontend notes

### WeChat Mini Program (`noperson/`)
- Uses **Skyline renderer** + **glass-easel** component framework
- API base URL hardcoded in `noperson/utils/request.js` as `http://localhost:8082`
- Auth token stored in `wx.getStorageSync('token')`
- All API calls go through `request.js` wrapper which auto-attaches Bearer token
- Tab bar: flyer home → demand hall → messages → profile

### Vue frontends
- Both use Element Plus + Vue Router + Axios
- `frontend/` proxies `/auth`, `/device`, `/user`, `/owner`, `/rental`, `/file`, `/avatar`, `/message` → :8082
- `admin-frontend/` proxies `/api`, `/images`, `/avatar` → :8082, plus external map/weather APIs

## Testing

- Tests in `src/test/java/com/cty/nopersonfinally/`
- Only 4 test files exist (MessageControllerTest, MessageServiceImplTest, NoPersonFinallyApplicationTests, AgricultureInspectionControllerTest)
- Run: `./mvnw test` (from `noperson-finally/`)
- No frontend test setup configured

## Common gotchas

- `application.yml` must be created manually from the example — the app won't start without it
- WeChat mini-program `request.js` BASE_URL points to localhost — won't work in production without changing
- Some controllers have `System.out.println` debug logging left in (e.g., AuthController)
- The `admin-frontend/` Axios version (0.27.2) is much older than `frontend/` (1.6.7) — API handling differs
- DB migration scripts in `db_migration/` must be run in filename order — they're not idempotent
- `fullsql/` contains periodic full dumps for reference, not meant for automated import
