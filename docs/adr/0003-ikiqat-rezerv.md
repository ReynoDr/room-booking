# ADR-0003: İkiqat rezervin qarşısını baza alır

Status: qəbul edilib

## Kontekst
İki sorğu eyni otağı eyni anda rezerv edə bilər. Tətbiq əvvəl "boşdurmu?" deyə yoxlayıb sonra yazsa, hər iki sorğu slotu boş görüb yaza bilər.

## Qərar
`bookings` cədvəlində şərti unikal indeks var:

```sql
CREATE UNIQUE INDEX uq_active_booking
ON bookings (room_id, day, slot_id)
WHERE status = 'active';
```

Tətbiq əvvəlcədən yoxlamır, birbaşa yazır. Slot tutulubsa, PostgreSQL yazını rədd edir və istifadəçi 409 alır. `WHERE` şərti ləğv edilmiş rezervləri saymır, ona görə ləğvdən sonra slot yenidən rezerv oluna bilir.

## Baxılan başqa variantlar
- **Kodda yoxlamaq (SELECT, sonra INSERT):** eyni anda gələn sorğularda işləmir.
- **Otaq sətrini kilidləmək:** işləyir, amma eyni otağın fərqli slotları da bir-birini gözləyər və kilidi unudan hər yeni kod qaydanı poza bilər.
- **Vaxt aralığı üçün EXCLUDE məhdudiyyəti:** sərbəst başlama və bitmə saatları üçün lazımdır. Bizdə slotlar sabitdir, sadə indeks kifayətdir.

## Nəticələr
- Qayda hansı kodun yazmasından asılı olmayaraq işləyir.
- Slotlar sabitdir. Sərbəst saatlar tələb olunsa, EXCLUDE məhdudiyyətinə keçmək lazım gələcək.
