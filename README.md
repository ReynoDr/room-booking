# Otaq və laboratoriya rezervasiyası

Universitet otaqlarını və laboratoriyalarını rezerv etmək üçün HTTP API. Əsas qayda: bir otaq eyni gün və eyni slotda yalnız bir dəfə rezerv oluna bilər, hətta iki sorğu eyni anda gəlsə belə.

## İşə salmaq

Docker lazımdır.

```bash
docker compose up --build
```

- API və sınaq səhifəsi: http://localhost:8000/docs
- Vəziyyət yoxlaması: http://localhost:8000/health

Cədvəllər və beş gündəlik slot avtomatik yaranır. Otaqları `POST /rooms` ilə əlavə edin.

## Endpoint-lər

| Sorğu | Nə edir |
|---|---|
| `POST /rooms` | otaq əlavə edir |
| `GET /rooms?min_capacity=30` | otaqları göstərir |
| `GET /slots` | gündəlik slotları göstərir |
| `GET /rooms/{id}/availability?day=2026-12-28` | otağın boş və tutulmuş slotlarını göstərir |
| `POST /bookings` | rezerv yaradır |
| `POST /bookings/{id}/cancel` | rezervi ləğv edir |
| `GET /bookings?day=2026-12-28` | günün aktiv rezervlərini göstərir |

Rezerv yaratmaq və ləğv etmək üçün `X-User` başlığında istifadəçinin adı göndərilir. Bu, giriş sistemi deyil: tətbiq adın həqiqi olduğunu yoxlamır.

## Testlər

Python 3.14 və işləyən baza lazımdır.

```bash
python -m venv .venv
.venv/Scripts/activate        # Linux və macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
docker compose up -d db
pytest
```

Testlər ayrıca `rooms_test` bazasını yaradıb istifadə edir, `rooms` bazasına toxunmur.

## Kod yazmaq

```bash
pre-commit install
```

Bundan sonra hər commit-dən əvvəl Ruff kodu yoxlayır və formatlayır.

## Struktur

| Qovluq | Məzmun |
|---|---|
| `app/rooms` | otaqlar |
| `app/schedule` | vaxt slotları |
| `app/bookings` | rezerv və ləğv qaydaları |
| `migrations` | baza sxeminin miqrasiyaları |
| `docs` | [tələblər](docs/requirements.md), [arxitektura](docs/architecture.md), [qərarlar](docs/adr) |
