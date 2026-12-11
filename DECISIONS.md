# Qərar Jurnalı (DECISIONS.md)

## Qərar 1: Vergüllə yazılmış `amount` dəyərlərini silməmək

- Seçdiyim üsul: `float` çevrilməsi zamanı xəta yaranarsa, vergülü nöqtə ilə əvəz edib (`.replace(",", ".")`) yenidən ədədə çevirmək.
- Digər variant: Xəta verən sətirləri `continue` ilə keçmək.

Niyə bu üsulu seçdim?

Dataset-i yoxlayanda 3,179 sətirdə məbləğin vergüllə yazıldığını gördüm. Bu da bütün sətirlərin təxminən 0.2951%-i edir. Həmin sətirlərin ümumi məbləği 106,299.15-dir. Bu məlumatlarda problem olmadığını, sadəcə onluq ayırıcının fərqli olduğunu nəzərə alaraq onları silməməyi qərara aldım. Əks halda ümumi satış məbləği təxminən 0.2978% az çıxacaqdı.

## Qərar 2: CSV faylını `split(",")` ilə deyil, `csv.DictReader` ilə oxumaq

- Seçdiyim üsul: `csv.DictReader` və generator (`yield`) vasitəsilə məlumatları sətir-sətir oxumaq.
- Digər variantlar: `f.readlines()` ilə bütün faylı yaddaşa yükləmək və ya `line.split(",")` istifadə etmək.

Niyə bu üsulu seçdim?

Dataset-də `Bakı, Nərimanov` adlı mağaza dəyəri var. Əgər `split(",")` istifadə etsəydim, həmin vergülə görə sütunlar düzgün ayrılmayacaqdı. `csv.DictReader` bu problemi həll edir.

Digər tərəfdən, bütün faylı birdən yaddaşa yükləmək əvəzinə generatorla sətir-sətir oxumaq daha az yaddaş istifadə etməyə imkan verdi. 43.93 MB ölçüsündə olan faylı bu üsulla cəmi 76 KB (0.0742 MB) peak RAM istifadəsi ilə emal etdim.

## Qərar 3: Parquet (zstd) formatından istifadə etmək

- Seçdiyim üsul: Məlumatları saxlamaq üçün Parquet (zstd) formatına üstünlük vermək.
- Digər variantlar: JSON Lines və Parquet (snappy).

Niyə bu üsulu seçdim?

Formatları müqayisə etdikdə Parquet (zstd) daha yaxşı nəticə verdi. Faylın ölçüsü 5.14 MB oldu. Müqayisə üçün Snappy 8.32 MB, JSON Lines isə 94.78 MB yer tutdu.

Oxuma sürətində də fərq var idi. Parquet (zstd) formatında bütün faylı oxumaq 0.0456 saniyə, yalnız `amount` sütununu oxumaq isə 0.0103 saniyə çəkdi. Yazma müddəti də 0.2593 saniyə oldu.

Bu nəticələrə əsasən, həm az yer tutduğu, həm də oxuma sürəti yaxşı olduğu üçün Parquet (zstd) seçdim.

## Qərar 4: Məlumatları qruplaşdırmaq üçün DuckDB istifadə etmək

- Seçdiyim üsul: `category` və `store` üzrə satışları toplamaq üçün DuckDB və SQL sorğusundan istifadə etmək.
- Digər variantlar: Python Generator və Pandas (`chunksize=100,000`).

Niyə bu üsulu seçdim?

Hər üç üsulla eyni məlumatları qruplaşdırıb nəticələri müqayisə etdim. Üçündə də 24 qrup alındı və nəticələr iki onluq mərtəbəyə qədər eyni oldu.

Amma işləmə müddətləri fərqli idi:

- DuckDB — 0.3696 saniyə
- Pandas — 2.3343 saniyə
- Python Generator — 9.3280 saniyə

DuckDB Pandas-dan təxminən 6.3 dəfə, Python Generator-dan isə 25.2 dəfə sürətli işləyirdi. Buna görə belə qruplaşdırma və hesablama işlərində DuckDB istifadə etməyi daha məqsədəuyğun hesab etdim.