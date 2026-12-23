# Arxitektura

## C4: kontekst

```mermaid
flowchart LR
    teacher["Müəllim<br/>otaq axtarır, rezerv edir"]
    office["Cədvəl əməkdaşı<br/>otaq əlavə edir, günə baxır"]
    system["Otaq rezervasiyası<br/>otaqlar, slotlar, rezervlər"]
    teacher -->|HTTP| system
    office -->|HTTP| system
```

Xarici sistemlərlə əlaqə yoxdur.

## C4: konteyner

```mermaid
flowchart LR
    user["Müəllim və cədvəl əməkdaşı"]
    subgraph system["Otaq rezervasiyası"]
        app["API<br/>Python, FastAPI<br/>port 8000"]
        db[("Baza<br/>PostgreSQL 18")]
    end
    user -->|"HTTP, JSON"| app
    app -->|"SQL, port 5432"| db
```

## API-nin modulları

```mermaid
flowchart LR
    bookings -->|get_room| rooms
    bookings -->|"get_slot, list_slots"| schedule
```

Modulun açıq interfeysi onun `__init__.py` faylındadır. Başqa modul yalnız oradakı funksiyaları çağıra bilər. Bunu `test_modules_use_only_public_interfaces` testi yoxlayır.

Hər modulda üç əsas fayl var: `router.py` HTTP sorğusunu qəbul edir, `service.py` işi görür, `models.py` cədvəli təsvir edir. `bookings` modulunda bazaya ehtiyacı olmayan qaydalar ayrıca `rules.py` faylındadır.

## Loglar

Hər log sətri JSON-dur və stdout-a yazılır. Hər sorğu üçün `request_id`, yol, status və müddət qeyd olunur. Həmin `request_id` cavabın `X-Request-ID` başlığında qaytarılır.
