# Friend's Brand

A production-oriented full-stack foundation for an original premium fashion e-commerce platform. The visual direction uses warm natural tones, editorial typography, and modern Indian fashion as inspiration without copying any third-party branding or content.

## Current status

The initial project setup is complete:

- `frontend/`: React 19, Vite, Tailwind CSS, React Router, Axios, and Lucide React.
- `backend/`: FastAPI application with environment-driven settings and a `/health` endpoint.
- Modular backend directories are in place for models, schemas, repositories, services, API routes, middleware, and utilities.

Phase 2 includes the SQLAlchemy database session, all requested commerce models, relational constraints and indexes, and the initial Alembic revision. Phase 4 now includes Argon2 password hashing, JWT access tokens, persisted refresh-token rotation/revocation, authentication routes, and role guards.

Phase 6 now includes a routed React frontend, Axios API integration, global authentication state, token refresh handling, protected account routes, and a live product listing connected to the catalog API.

Phase 7 now includes the complete original homepage composition: hero, new arrivals, featured collection, mood categories, best sellers, promotion, brand story, testimonials, newsletter signup, responsive navigation, and reduced-motion-aware reveal animation.

Phases 8–10 now include server-backed product filters and sorting, paginated catalog browsing, product detail pages with variant selection, and guest/authenticated cart operations with stock and database-price validation.

Phases 11–18 now include authenticated checkout and order history, coupon validation, COD checkout, Razorpay create/verify/webhook architecture, wishlist and review APIs, contact submission, admin dashboard metrics, frontend checkout/order/wishlist/contact/admin views, and focused backend security tests.

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Then open:

- Frontend: http://localhost:5173
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

PostgreSQL must be installed and running locally, or provided by a managed PostgreSQL service. Set `DATABASE_URL` in `backend/.env` to that database before running migrations.

## Environment variables

Copy `backend/.env.example` to `backend/.env` and `frontend/.env.example` to `frontend/.env` for local development. Keep real database, JWT, Razorpay, and Cloudinary secrets outside Git. The frontend reads `VITE_API_URL` from its environment.

The frontend stores only access and refresh tokens in browser storage. Products, carts, orders, and user records remain backend/database data.

## Database migrations

With PostgreSQL running, apply the initial schema from `backend/`:

```bash
alembic upgrade head
```

The SQLAlchemy metadata currently defines users, catalog, carts, orders, payments, inventory, coupons, wishlists, reviews, testimonials, banners, and contact messages.

## Authentication endpoints

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me`

Passwords are hashed with Argon2. Refresh tokens are opaque, hashed before storage, rotated on refresh, and revoked on logout. Access tokens contain only the user ID and role and must be sent as `Authorization: Bearer <token>`.

## Catalog endpoints

Public catalog reads:

- `GET /api/v1/products` with pagination, search, category, collection, gender, size, color, and availability filters
- `GET /api/v1/products/{id}`
- `GET /api/v1/categories`
- `GET /api/v1/categories/{id}`
- `GET /api/v1/collections`
- `GET /api/v1/collections/{id}`

Admin-only catalog mutations:

- `POST|PUT|DELETE /api/v1/products`
- `POST|PUT|DELETE /api/v1/categories`
- `POST|PUT|DELETE /api/v1/collections`

Catalog writes validate category and collection relationships, reject invalid prices and stock quantities through Pydantic/database constraints, and deactivate records on delete so historical references remain intact.

## Cart endpoints

- `GET /api/v1/cart`
- `POST /api/v1/cart/items`
- `PUT /api/v1/cart/items/{id}`
- `DELETE /api/v1/cart/items/{id}`
- `DELETE /api/v1/cart`

Guest carts send an `X-Cart-Session` header. The frontend creates and stores that opaque session identifier; signed-in carts are resolved from the authenticated user. The backend always reads the current variant price and stock from PostgreSQL, merges duplicate variants, and rejects quantities above available stock.

## Checkout and payments

- `POST /api/v1/orders`
- `GET /api/v1/orders`
- `GET /api/v1/orders/{id}`
- `PUT /api/v1/orders/{id}/status` (admin/staff)
- `POST /api/v1/coupons/validate`
- `POST /api/v1/payments/create`
- `POST /api/v1/payments/verify`
- `POST /api/v1/payments/webhook`

Checkout accepts COD immediately. Razorpay is enabled only when backend Razorpay environment variables are configured; the frontend receives only the public key. Order totals are rebuilt from database variants, inventory is checked, coupons are validated server-side, and an idempotency key prevents duplicate order creation.

## Engagement and administration

- `GET|POST|DELETE /api/v1/wishlist`
- `GET|POST /api/v1/products/{id}/reviews`
- `POST /api/v1/contact`
- `GET /api/v1/admin/dashboard`
- `GET /api/v1/admin/orders`
- `GET /api/v1/admin/customers`
- `GET /api/v1/admin/products`
- `GET /api/v1/admin/inventory`

Admin and staff endpoints require backend role authorization. Reviews are moderated through `is_approved`, and contact messages are persisted for later administration.

## Planned architecture

Requests will flow through thin FastAPI routes into Pydantic schemas, services, repositories, and SQLAlchemy models. PostgreSQL will be the source of truth for users, catalog data, inventory, carts, orders, payments, and promotions. Alembic will manage schema changes.

## Deployment

- Frontend: deploy `frontend/` to Vercel and configure `VITE_API_URL` and `VITE_SITE_URL`.
- Backend: deploy `backend/` to Render, Railway, or a Linux VPS with Python 3.12+.
- Database: use managed PostgreSQL and configure `DATABASE_URL`.
- Images: configure Cloudinary credentials only on the backend.
- Payments: configure Razorpay credentials only on the backend; expose only the public key to React.

## Production deployment

### 1. Managed PostgreSQL

Create a PostgreSQL database and copy its connection string into `DATABASE_URL` using the `postgresql+psycopg://` scheme. Restrict database network access to the backend provider when the provider supports private networking. Run migrations from the backend release environment:

```bash
cd backend
python -m pip install -r requirements.txt
alembic upgrade head
```

Never run `Base.metadata.create_all()` as a production schema deployment mechanism; Alembic is the schema authority.

### 2. Backend on Render, Railway, or VPS

Set the service root directory to `backend/`, use Python 3.12 or newer, and configure:

```text
Build: pip install -r requirements.txt
Start: uvicorn app.main:app --host 0.0.0.0 --port $PORT
Health check: /health
```

Required backend variables:

```text
ENVIRONMENT=production
DATABASE_URL=postgresql+psycopg://...
JWT_SECRET_KEY=<long-random-secret>
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=14
FRONTEND_URL=https://your-vercel-domain.example
ALLOWED_HOSTS=your-api-domain.example
```

Optional integrations:

```text
RAZORPAY_KEY_ID=
RAZORPAY_KEY_SECRET=
RAZORPAY_WEBHOOK_SECRET=
CLOUDINARY_CLOUD_NAME=
CLOUDINARY_API_KEY=
CLOUDINARY_API_SECRET=
```

Configure the Razorpay webhook URL as `https://your-api-domain.example/api/v1/payments/webhook` and keep the webhook secret backend-only.

### 3. Frontend on Vercel

Create a Vercel project with `frontend/` as the root directory:

```text
Build command: npm run build
Output directory: dist
Install command: npm install
```

Set:

```text
VITE_API_URL=https://your-api-domain.example/api/v1
VITE_SITE_URL=https://your-vercel-domain.example
VITE_RAZORPAY_KEY_ID=<public-key-only>
```

`frontend/vercel.json` keeps React Router URLs working on direct navigation. Update the placeholder domain in `public/robots.txt`, `public/sitemap.xml`, and the canonical tag in `index.html` before launch.

### 4. Release checklist

1. Apply database migrations before starting the new backend release.
2. Confirm `/health` returns HTTP 200 from the public API domain.
3. Confirm `FRONTEND_URL` and `ALLOWED_HOSTS` contain only real production domains.
4. Confirm browser requests use the deployed `VITE_API_URL`.
5. Verify registration, login, cart, COD checkout, and order history in a staging database.
6. Verify Razorpay signature failures are rejected before enabling live payments.
7. Confirm Cloudinary secrets never appear in frontend build output.
8. Review logs using the request ID returned by the API.

### 5. Rollback

Deploy the previous backend and frontend versions together when possible. Do not downgrade the database automatically. If a migration must be reversed, review its downgrade SQL against a database backup first, then run the explicit Alembic downgrade command during a maintenance window.

## Production safeguards

The backend validates that the development JWT secret cannot be used with `ENVIRONMENT=production`, restricts host headers, emits secure response headers and request IDs, logs request timing without credentials, and returns generic responses for unexpected exceptions. CORS is driven by `FRONTEND_URL`; do not set it to `*` when credentials are enabled.
