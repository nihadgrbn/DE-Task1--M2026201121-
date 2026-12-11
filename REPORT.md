# Tələbə: Nihad Qurbanli

Tələbə ID: 2026201121  
Qrup: M656a  
Dataset: `sales_2026201121.csv`

## 1. Dataset və Generator ilə işləmə

İlk olaraq verilən CSV faylını yoxladım və onun strukturu ilə tanış oldum.

- Sətir sayı: 1,077,199 data sətri (+1 başlıq sətri)
- Faylın ölçüsü: 43.93 MB
- Kateqoriyalar: 6 (`aptek`, `geyim`, `idman`, `kitab`, `kosmetika`, `ərzaq`)
- Mağazalar: 4 (`Bakı, Nərimanov`, `Gəncə`, `Sumqayıt`, `Şəki`)
- Ümumi qrupların sayı: 24
- Ümumi satış məbləği: 35,696,272.52
- Generator zamanı maksimum yaddaş istifadəsi: 76.00 KB (0.0742 MB)

Generator metodunda məlumatları bir dəfəyə yaddaşa yükləmək əvəzinə, sətir-sətir oxudum. Hər sətrin `category` və `store` dəyərlərinə baxaraq satış məbləğini uyğun qrupa əlavə etdim. Bu üsulda yaddaş istifadəsi çox az oldu.

## 2. Fayl formatlarının müqayisəsi

CSV, JSON Lines və Parquet formatlarını müqayisə etmək üçün hər biri üzrə yazma və oxuma əməliyyatlarını 3 dəfə yerinə yetirdim. Cədvəldə bu ölçmələrin orta nəticələri göstərilib.

| Format | Ölçü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız `amount` (s) |
|---|---:|---:|---:|---:|
| CSV | 43.92 | 1.4858 | 0.0624 | 0.0965 |
| JSON Lines | 94.78 | 1.8680 | 3.0692 | 2.7126 |
| Parquet (snappy) | 8.32 | 0.2718 | 0.1560 | 0.0091 |
| Parquet (zstd) | 5.14 | 0.2593 | 0.0456 | 0.0103 |

Nəticələrə baxdıqda formatlar arasında kifayət qədər fərq olduğunu gördüm. Xüsusilə Parquet formatı həm fayl ölçüsünə, həm də oxuma sürətinə görə yaxşı nəticə göstərdi.

## 3. Üç fərqli üsulla məlumatların qruplaşdırılması

Bu hissədə eyni məlumatları üç üsulla emal etdim:

1. Python Generator (`csv.DictReader`)
2. Pandas (`chunksize=100,000`)
3. DuckDB (SQL)

Məqsəd `category` və `store` sütunlarına görə satış məbləğlərini toplamaq və üsulların işləmə müddətini, yaddaş istifadəsini müqayisə etmək idi.

| Üsul | Müddət (s) | Peak RAM — `tracemalloc` (MB) | Qrup sayı |
|---|---:|---:|---:|
| Python Generator (`csv.DictReader`) | 9.3280 | 0.0750 | 24 |
| Pandas (`chunksize=100,000`) | 2.3343 | 7.9608 | 24 |
| DuckDB (SQL) | 0.3696 | 0.0092* | 24 |

*Qeyd: `tracemalloc` Python-un yaddaş istifadəsini ölçür. DuckDB isə C++ mühərriki ilə işlədiyinə görə onun istifadə etdiyi bütün yaddaş bu ölçmədə görünmür.*

Ölçmələrin nəticəsində DuckDB ən sürətli üsul oldu. Python Generator daha az yaddaş istifadə etsə də, işləmə müddəti digər iki üsulla müqayisədə daha çox oldu. Pandas isə `chunksize` vasitəsilə faylı hissələrə bölərək emal etdi.

Hər üç üsulda 24 qrup alındı və nəticələr iki onluq mərtəbəyə qədər eyni oldu. Xam nəticələrdə görünən təxminən `2×10⁻⁸` fərq isə üzən nöqtəli ədədlərin hesablanma ardıcıllığından yaranır.

## 4. Sualların cavabları

a) Hansı format daha səmərəli oldu?

Mənim apardığım yoxlamalara əsasən, ən yaxşı ümumi nəticəni Parquet (zstd) formatı verdi. Faylın ölçüsü cəmi 5.14 MB oldu. Bu, CSV formatından təxminən 8.5 dəfə, JSON Lines formatından isə 18.4 dəfə kiçikdir.

Oxuma və yazma sürətində də yaxşı nəticə göstərdi. Xüsusilə yalnız `amount` sütununu oxuyarkən 0.0103 saniyə vaxt sərf olundu. Bunun səbəbi Parquet-in sütun əsaslı format olmasıdır. Yəni bütün məlumatları oxumadan yalnız lazım olan sütunla işləmək mümkündür.

JSON Lines isə digər formatlarla müqayisədə daha çox yer tutdu. Bunun əsas səbəbi hər sətirdə sütun adlarının ayrıca saxlanılmasıdır.

b) `store` sütununda vergül olan dəyər CSV-də necə saxlanılıb və sütunlar niyə qarışmayıb?

Dataset-də `Bakı, Nərimanov` kimi vergül olan mağaza adı var. İlk baxışda bu vergülün əlavə sütun yaranmasına səbəb ola biləcəyi düşünülə bilər.

Amma CSV formatında belə halların qarşısını almaq üçün həmin dəyər qoşa dırnaq içərisində saxlanılır:

`"Bakı, Nərimanov"`

Məlumatları oxuyarkən `split(",")` istifadə etmədim. Bunun əvəzinə `csv.DictReader`, `pandas.read_csv` və DuckDB-nin CSV oxuma imkanlarından istifadə etdim. Bu alətlər qoşa dırnaq daxilindəki vergülü sütun ayırıcısı kimi qəbul etmir.

c) Ədədə çevrilməyən sətirləri necə emal etdim və nəticəyə təsiri nə oldu?

Faylı yoxlayarkən bəzi `amount` dəyərlərinin vergüllə yazıldığını gördüm. Məsələn:

- `9,89`
- `26,61`
- `23,93`

Bu formada olan dəyərlər birbaşa `float` tipinə çevrilə bilmirdi. Buna görə `try-except` istifadə etdim. Əvvəlcə adi qaydada çevirməyə çalışdım, xəta yarandıqda isə vergülü nöqtə ilə əvəz etdim.

Ümumilikdə 1,077,199 sətirdən 3,179-da (0.2951%) belə hal var idi.

Bu sətirlərin ümumi məbləği 106,299.15 təşkil edirdi. Əgər həmin sətirləri nəzərə almasaydım, ümumi satış məbləği 35,696,272.52 əvəzinə daha az alınardı. Yəni məlumatları silmək əvəzinə düzgün formata çevirmək daha doğru yanaşma oldu.

## 5. İstifadə etdiyim alətlər və öyrəndiklərim

Bu tapşırıq zamanı bir neçə əlavə aləti də yoxladım və onların nə üçün istifadə olunduğunu öyrəndim.

- Faylı açmadan yoxlamaq: `Get-Content -TotalCount 5` komandası ilə CSV faylının ilk sətirlərinə baxdım. Faylın ölçüsünü də terminaldan yoxladım. Beləliklə, 43.93 MB-lıq faylı Excel-də açmağa ehtiyac qalmadı.

- Parquet metadata: `ParquetFile.metadata` vasitəsilə Parquet faylı haqqında əlavə məlumat əldə etdim. `sales_2026201121_zstd.parquet` faylının 2 row group-a bölündüyünü gördüm. Həmçinin `amount` sütunu üçün RG 0 üzrə minimum və maksimum dəyərlərin (`0.21 / 3288.98`) metadata daxilində saxlandığını yoxladım.

- DuckDB və Pandas tip təyini: `DESCRIBE` sorğusu ilə DuckDB-nin sütun tiplərini necə müəyyən etdiyinə baxdım. Vergüllə yazılmış məbləğlərə görə hər iki alət `amount` sütununu mətn kimi qəbul etdi. Amma `sold_at` sütununda fərq var idi: DuckDB onu avtomatik `DATE`, Pandas isə `str` kimi tanıdı.

## Nəticə

Bu həftə ərzində böyük CSV faylları ilə işləməyi, məlumatları müxtəlif formatlarda saxlamağı və fərqli alətlərlə emal etməyi yoxladım. Ən maraqlı nəticələrdən biri eyni əməliyyatın Python Generator, Pandas və DuckDB ilə nə qədər fərqli vaxt və yaddaş sərf etməsi oldu.

Apardığım müqayisədə DuckDB sürət baxımından, Python Generator isə yaddaş istifadəsi baxımından daha yaxşı nəticə göstərdi. Fayl formatları arasında isə Parquet (zstd) daha səmərəli oldu.

Ümumilikdə bu tapşırıq mənə böyük həcmli məlumatlarla işləyərkən düzgün format və alət seçiminin nə qədər vacib olduğunu göstərdi.