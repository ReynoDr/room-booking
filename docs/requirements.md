# Tələblər

## User story-lər

### US-1. Otaq əlavə etmək
Cədvəl əməkdaşı kimi otaq əlavə etmək istəyirəm ki, onu rezerv etmək mümkün olsun.
- Ad, növ (`classroom` və ya `lab`) və tutum daxil edilir.
- Eyni adlı ikinci otaq qəbul edilmir (409).
- Boş ad və ya sıfır tutum qəbul edilmir (422).

### US-2. Uyğun otaq tapmaq
Müəllim kimi otaqları tutuma görə süzmək istəyirəm ki, qrupuma uyğununu tapım.
- `min_capacity` verilərsə, yalnız tutumu ondan az olmayan otaqlar görünür.

### US-3. Slotları görmək
Müəllim kimi günün vaxt slotlarını görmək istəyirəm ki, saat seçim.
- Beş slot başlama saatına görə sıralanır.

### US-4. Otağın boş vaxtını görmək
Müəllim kimi seçdiyim gündə otağın boş slotlarını görmək istəyirəm ki, boş yerə sorğu göndərməyim.
- Hər slot üçün boş və ya tutulmuş olduğu göstərilir.

### US-5. Otağı rezerv etmək
Müəllim kimi otağı bir slot üçün rezerv etmək istəyirəm ki, dərsim üçün yer olsun.
- İştirakçı sayı tutumdan çox ola bilməz (422).
- Başlamış və ya keçmiş slot rezerv edilmir (422).
- Olmayan otaq və ya slot üçün 404 qaytarılır.

### US-6. İkiqat rezervdən qorunmaq
Müəllim kimi rezervimin yeganə olduğuna əmin olmaq istəyirəm ki, otağa iki qrup gəlməsin.
- Tutulmuş slot üçün 409 qaytarılır.
- Qayda eyni anda gələn sorğularda da işləyir.

### US-7. Rezervi ləğv etmək
Müəllim kimi rezervimi ləğv etmək istəyirəm ki, otaq başqasına qalsın.
- Yalnız rezervi edən şəxs ləğv edə bilər (403).
- Başlamış rezerv ləğv edilmir (422).
- Ləğvdən sonra slot dərhal boşalır.

### US-8. Günün rezervlərini görmək
Cədvəl əməkdaşı kimi günün aktiv rezervlərini görmək istəyirəm ki, otaqları hazırlayım.
- Ləğv edilmiş rezervlər siyahıda görünmür.

## Çətin hissənin ssenariləri

Testlər `tests/test_bookings.py` faylındadır.

**Slot tutulub** — `test_same_room_day_and_slot_cannot_be_booked_twice`
- Given: Aysel A-101 otağını 2 dekabr, 1-ci slot üçün rezerv edib
- When: Tural eyni otağı, günü və slotu rezerv edir
- Then: 409 alır və Ayselin rezervi dəyişmir

**On sorğu eyni anda gəlir** — `test_only_one_of_ten_simultaneous_requests_wins`
- Given: slot boşdur
- When: on istifadəçi eyni anda həmin slotu rezerv edir
- Then: biri 201, qalan doqquzu 409 alır, bazada bir aktiv rezerv olur

**Fərqli slot, gün və ya otaq** — `test_other_slot_day_or_room_does_not_conflict`
- Given: A-101 otağının 1-ci slotu tutulub
- When: başqa slot, başqa gün və ya başqa otaq rezerv edilir
- Then: rezerv yaranır

**Ləğvdən sonra slot boşalır** — `test_cancelled_slot_can_be_booked_again`
- Given: Aysel rezervini ləğv edib
- When: Tural həmin slotu rezerv edir
- Then: rezerv yaranır

**Başqasının rezervi** — `test_only_owner_can_cancel`
- Given: rezervi Aysel edib
- When: Tural onu ləğv etmək istəyir
- Then: 403 alır

**Slot artıq başlayıb** — `test_started_slot_cannot_be_booked`, `test_started_booking_cannot_be_cancelled`
- Given: saat 09:00-dır, slot 08:30-da başlayıb
- When: kimsə bu slotu rezerv və ya ləğv edir
- Then: 422 alır

## Əhatəyə daxil deyil

Giriş sistemi və rollar, təkrarlanan rezervlər, bildirişlər və veb interfeys.
