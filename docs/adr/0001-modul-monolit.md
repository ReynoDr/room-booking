# ADR-0001: Modul monolit

Status: qəbul edilib

## Kontekst
Tətbiqin üç hissəsi var: otaqlar, slotlar və rezervlər. Rezerv yaratmaq üçün hər üçü bir sorğuda lazımdır. Yük azdır, komanda kiçikdir.

## Qərar
Bir tətbiq, bir baza və üç modul: `rooms`, `schedule`, `bookings`. Modullar bir-birini yalnız açıq interfeys vasitəsilə çağırır.

## Baxılan başqa variantlar
- **Mikroservislər.** Rezerv üçün servislər arasında şəbəkə sorğuları və ayrıca yerləşdirmə lazım olardı. Bu ölçüdə heç bir fayda vermir.
- **Modulsuz tətbiq.** Başlamaq asandır, amma rezerv qaydaları otaq koduna qarışar və hissələri ayrıca dəyişmək çətinləşər.

## Nəticələr
- Bir əmrlə işə düşür, bir tranzaksiya kifayətdir.
- Modul sərhədini Python özü qorumur, ona görə bunu test yoxlayır.
- Bütün modullar birlikdə yerləşdirilir.
