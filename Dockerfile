FROM python:3.14-slim

WORKDIR /srv
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
# pip is not needed at runtime, so it does not stay in the image.
RUN pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip

COPY alembic.ini .
COPY migrations migrations
COPY app app

RUN useradd --no-create-home appuser
USER appuser

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log"]
