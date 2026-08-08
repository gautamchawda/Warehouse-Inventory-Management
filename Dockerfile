FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Baked in at build time so the image serves CSS/JS without needing a database
# connection first. DEBUG is off here (real value comes from the DEBUG env var
# at runtime) but collectstatic doesn't care either way.
RUN python manage.py collectstatic --noinput

# Cloud Run sets PORT and expects the container to listen on it.
ENV PORT=8080
EXPOSE 8080

# Migrate at container startup, not build time - the image's baked-in db.sqlite3
# would otherwise ship with an unmigrated (or stale) schema, since Cloud Run's
# filesystem doesn't persist between deploys anyway (see settings.py note).
# ensure_superuser is a no-op unless DJANGO_SUPERUSER_USERNAME/PASSWORD are set.
CMD python manage.py migrate --noinput && python manage.py ensure_superuser && exec gunicorn core.wsgi:application --bind 0.0.0.0:$PORT --workers 2
