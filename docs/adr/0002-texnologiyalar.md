# ADR-0002: Python, FastAPI və PostgreSQL

Status: qəbul edilib

## Kontekst
HTTP API, miqrasiyalı baza və testlər lazımdır. Müdafiədə koda canlı dəyişiklik ediləcək, ona görə kod qısa və oxunaqlı olmalıdır.

## Qərar
- **Python və FastAPI:** gələn məlumatı tiplərə görə yoxlayır və `/docs` sınaq səhifəsini özü yaradır.
- **PostgreSQL:** şərti unikal indeksi və eyni anda gələn yazıları dəstəkləyir (bax ADR-0003).
- **SQLAlchemy və Alembic:** cədvəllər və miqrasiyalar üçün.

## Baxılan başqa variantlar
- **Django:** admin paneli və giriş sistemi hazırdır, amma bu API üçün lazım olmayan çox hissəsi var.
- **SQLite:** quraşdırma tələb etmir, amma eyni anda yalnız bir yazıya icazə verir. Paralel sorğuları real şəraitdə yoxlamaq üçün PostgreSQL seçildi.

## Nəticələr
Testlər üçün də PostgreSQL işləməlidir.

## Asılılıqlar və lisenziyalar

| Paket | Nə üçün | Lisenziya |
|---|---|---|
| fastapi | HTTP API | MIT |
| uvicorn | veb server | BSD-3-Clause |
| sqlalchemy | baza ilə iş | MIT |
| alembic | miqrasiyalar | MIT |
| psycopg | PostgreSQL drayveri | LGPL-3.0-only |
| tzdata | Bakı vaxtı üçün saat qurşağı məlumatı | Apache-2.0 |
| pytest, pytest-cov | testlər və örtük | MIT |
| httpx | testlərdə HTTP sorğuları | BSD-3-Clause |
| ruff | linter və formatlayıcı | MIT |
| pre-commit | commit-dən əvvəl yoxlama | MIT |
