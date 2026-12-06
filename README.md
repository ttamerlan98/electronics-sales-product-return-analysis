# Elektronika Satışları və Məhsul Qaytarmalarının Təhlili

## Layihə Haqqında və Biznes Problemi

Bu layihə Bakı filiallarında elektronika satışlarını və məhsul qaytarmalarını təhlil edir. Məqsəd satış gəlirini və qaytarmaların yaratdığı maliyyə itkisini ölçmək, yüksək qaytarılma faizi olan məhsul qruplarını və səbəbləri müəyyənləşdirməkdir. Nəticələr filial əməliyyatlarının, məhsul keyfiyyətinə nəzarətin və satışsonrası xidmətin yaxşılaşdırılması üçün istifadə oluna bilər.

Dataset 2,500 sintetik pərakəndə satış əməliyyatından ibarətdir. Məlumatlar real müştəri və ya şirkət qeydləri deyil; analitik iş axınını nümayiş etdirmək üçün sabit təsadüfi toxumla yaradılıb.

## Məlumat Bazasının Strukturu

Fayl: [`data/electronics_sales_returns.csv`](data/electronics_sales_returns.csv)

| Sütun | İzah |
|---|---|
| `Transaction_ID` | Əməliyyatın unikal identifikatoru |
| `Order_Date` | Sifariş tarixi |
| `Branch` | Satış filialı: 28 May, Ganjlik, Nizami, Sumgayit və ya Yasamal |
| `Product_Category` | Məhsul kateqoriyası: smartfonlar, noutbuklar, televizorlar, məişət texnikası və aksesuarlar |
| `Brand` | Məhsulun brendi |
| `Unit_Price_AZN` | Bir məhsul vahidinin qiyməti, AZN |
| `Quantity` | Əməliyyatda satılan vahidlərin sayı |
| `Total_Amount_AZN` | Əməliyyatın ümumi məbləği, AZN |
| `Payment_Method` | Ödəniş üsulu: nağd, taksit və ya kart |
| `Is_Returned` | Məhsulun qaytarılıb-qaytarılmadığını göstərir |
| `Return_Reason` | Qaytarılma səbəbi; qaytarılma olmadıqda boşdur |
| `Return_Date` | Qaytarılma tarixi; qaytarılma olmadıqda boşdur |

Qaytarılmış əməliyyatların tam məbləğinin geri ödənildiyi fərz edilir. Buna görə xalis gəlir ümumi satış məbləğindən qaytarılmış əməliyyatların məbləği çıxılmaqla hesablanır. Qaytarılma faizi qaytarılmış əməliyyatların bütün əməliyyatlara nisbətidir.

## İstifadə Olunan Texnologiyalar və Metodlar

- **Oracle 12c SQL:** aqreqasiyalar, `CASE`, qruplaşdırma, `WITH` sorğusu və `LAG` analitik pəncərə funksiyası.
- **Python:** təkrarlana bilən sintetik məlumat generatoru.
- **Pandas:** məlumatların oxunması, təmizlənməsi, yoxlanması və KPI hesablamaları.
- **Matplotlib və Seaborn:** biznes yönümlü qrafiklər.
- **EDA:** qaytarılma faizi, filial, məhsul kateqoriyası, aylıq gəlir və qaytarılma səbəblərinin müqayisəsi.

Məlumat yaratmaq üçün:

```bash
python data/generate_data.py
```

Analizi və qrafikləri yaratmaq üçün `pandas`, `matplotlib` və `seaborn` quraşdırıldıqdan sonra:

```bash
python python/eda_and_insights.py
```

Oracle sorğuları [`sql/analysis_queries.sql`](sql/analysis_queries.sql) faylındadır. CSV faylını `ELECTRONICS_SALES_RETURNS` cədvəlinə uyğun sütun tipləri ilə yükləyərək sorğuları icra etmək olar. SQL-dəki sütun adları Oracle-da standart olaraq böyük hərflərlə saxlanılan, qoşa dırnaqla yaradılmamış identifikatorları nəzərdə tutur.

## Əsas Analitik Nəticələr

Nəticələr bu layihənin yaradılmış sintetik dataset-i əsasında hesablanıb:

- Əməliyyat sayı: **2,500**.
- Ümumi satış gəliri **5,382,083.59 AZN**, qaytarmalara görə maliyyə itkisi **773,470.32 AZN**, xalis gəlir isə **4,608,613.27 AZN** olub.
- 320 əməliyyat qaytarılıb; ümumi qaytarılma faizi **12.80%** təşkil edib.
- Noutbuklarda qaytarılma faizi ən yüksək (**18.85%**) olub və layihənin 15%-lik araşdırma həddini keçir. Televizorlarda bu göstərici **13.64%**, smartfonlarda **11.73%**, məişət texnikasında **10.18%**, aksesuarlarda isə **8.10%** olub.
- Ən çox rast gəlinən səbəb zavod qüsurudur (**133 qaytarılma**); ardınca müştərinin fikrini dəyişməsi (**81**), çatdırılma zamanı zədələnmə (**54**) və yanlış model (**52**) gəlir.
- Dataset qaytarılma ehtimalını məhsul kateqoriyasına və ödəniş üsuluna görə fərqləndirir; bunlar nəticələrdə araşdırılmalı biznes fərziyyələridir, real bazar ölçmələri deyil.

Göstəriciləri yenidən yaratmaq üçün layihənin kökündən `python python/eda_and_insights.py` əmrini icra edin. Hesabat sabit məlumat faylından hesablanır.

## Vizual Qrafiklər

- [Kateqoriyalar üzrə qaytarılma faizi](images/return_rate_by_category.png)
- [Aylıq gəlir və qaytarılma itkisi](images/monthly_revenue_vs_returns.png)
- [Qaytarılma səbəblərinin bölgüsü](images/return_reasons_breakdown.png)

## Biznes Tövsiyələri

1. Qaytarılma faizi yüksək olan kateqoriya və brendləri filial səviyyəsində izləyin; 15%-dən yuxarı göstəriciləri araşdırma üçün xəbərdarlıq həddi kimi istifadə edin.
2. “Zavod qüsuru” və “çatdırılma zamanı zədələnmə” hallarını məhsul və təchizatçı üzrə araşdırın; qəbul yoxlamasını və daşınma qablaşdırmasını gücləndirin.
3. “Yanlış model” və “müştərinin fikrini dəyişməsi” səbəblərini azaltmaq üçün məhsul xüsusiyyətlərini, uyğunluq məlumatlarını və satış zamanı məsləhət prosesini təkmilləşdirin.
4. Taksitli satışların qaytarılma göstəricisini digər ödəniş üsulları ilə müqayisə edin, lakin qərar verməzdən əvvəl real əməliyyat məlumatları və kifayət qədər nümunə həcmi ilə təsdiqləyin.
5. Aylıq qaytarılma itkisini və xalis gəliri izləyən idarəetmə paneli yaradın; artan göstəricilər üçün məsul filial və məhsul komandalarına araşdırma tapşırın.

> **Qeyd:** Layihədəki bütün rəqəmlər nümayiş məqsədli sintetik məlumatdan əldə olunub və real satış performansı kimi şərh edilməməlidir.
