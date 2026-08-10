The initial `0001_initial_schema` revision bootstraps the SQLAlchemy metadata for local development. Run migrations from the `backend` directory:

```bash
alembic upgrade head
```

Create future revisions after model changes with:

```bash
alembic revision --autogenerate -m "describe the change"
```
