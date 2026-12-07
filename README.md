# GeoRehber Tema (GeoRehber Theme)

QGIS için yedi açık ve koyu arayüz teması, ayrıca seçilen renkten üretilen tema.

![Temalar](docs/temalar.png)

## Temalar

| Tema | Tür |
|---|---|
| GeoRehber Açık | Açık |
| GeoRehber Koyu | Koyu |
| Normal | Açık |
| Koyu | Koyu |
| Kiraz Çiçeği | Açık |
| Bej | Açık |
| Siyah Premium | Koyu |

- Temalar QGIS'in kendi tema sistemine kurulur ve Ayarlar > Seçenekler > Genel > Arayüz Teması listesinde de görünür.
- Metin renkleri WCAG AA kontrast ölçütüne (en az 4,5:1) göre denetlenir.
- Harita tuvali, katmanlar ve proje ayarları değişmez.

![Katman özellikleri](docs/pencereler.png)

## Düğmeler ve simgeler

- Düğmeler, giriş kutuları, sekmeler, listeler, grup kutuları ve kaydırma çubukları yuvarlak köşeli ve sadedir.
- Koyu temalarda sembol listelerinin zemini siyah sembolleri gösterecek kadar açıktır.
- QGIS simgelerinin yerine tema renklerinde çizilmiş çizgi simgeler gelir. Logolar ve imleçler özgün halinde kalır.

Renkler, arayüz ve simgeler GeoRehber > Tema menüsünden ayrı ayrı seçilir:

| İstenen | Menüde |
|---|---|
| Yalnızca renkler | Bir tema seçilir, "Yeni arayüz" ve "Yeni simgeler" kapatılır |
| Yalnızca yeni arayüz ve simgeler | "QGIS renkleri" seçilir, iki satır açık kalır |
| İkisi birlikte | Bir tema seçilir, iki satır açık kalır |

## Kendi rengin

![Kendi Rengim](docs/kendi-rengim.png)

- GeoRehber > Tema > Kendi rengini seç... penceresinde bir renk ile açık veya koyu tür seçilir. Sonuç uygulanmadan önce önizlemede görünür.
- Arka plan, liste, düğme ve metin renkleri seçilen renkten hesaplanır.
- Seçilen renk okunaklı değilse açık temada koyulaştırılır, koyu temada açılır. Pencere bunu yazar.

![Renk penceresi](docs/renk-penceresi.png)

## Sistemin açık/koyu ayarı

"Sistemin açık/koyu ayarını izle" işaretlenirse tema, bilgisayarın ayarıyla birlikte değişir. Açık ve koyu durum için ayrı tema seçilebilir. Sistem ayarı okunamıyorsa bu seçenek menüde görünmez.

![Menü](docs/menu.png)

## Kurulum

- QGIS içinden: Eklentiler > Eklentileri Yönet ve Kur > "GeoRehber" araması.
- ZIP ile: [Releases](https://github.com/georehber/qgis-theme/releases) sayfasındaki ZIP dosyası, Eklentiler > Eklentileri Yönet ve Kur > ZIP'ten Kur.

Gereksinim: QGIS 3.34 veya üstü, QGIS 4.x. Ek Python paketi gerekmez.

## Kullanım

- GeoRehber > Tema menüsünden bir tema seçilir. Tema hemen uygulanır ve sonraki açılışlarda da kullanılır.
- GeoRehber > Tema > Kapalı, eklentiden önce kullanılan temaya döner ve kurulan tema dosyalarını kaldırır.
- Menü dili, menünün altındaki English / Türkçe satırından değişir.
- Ayarlar > Seçenekler'den başka bir tema seçilirse eklenti bu seçime karışmaz.

QGIS 4'te temalar her açılışta eklenti tarafından yeniden kaydedilir. Bu nedenle açılışta kısa bir süre varsayılan tema görünebilir.

## Geliştirme

```
pytest tests
python-qgis.bat tests\qgis_integration.py
python scripts/build_zip.py
```

## Lisans

GPL-2.0-or-later. Bkz. [LICENSE](LICENSE).

## English

Seven light and dark interface themes for QGIS: GeoRehber Light and Dark, Normal, Dark, Cherry Blossom, Beige and Black Premium. "Choose your own colour" builds a light or dark theme from any colour and adjusts it where needed to stay readable. The plugin can follow the system light/dark setting, with a separate theme for each. The menu is available in Turkish and English. The themes are installed into the QGIS theme system and appear in Settings > Options > General. Text colours meet WCAG AA contrast. Buttons, input boxes, tabs, lists and group boxes get a rounded look and the QGIS icons are replaced with a line icon set in the theme colours; "New interface" and "New icons" in the menu switch each off, and "QGIS colours" keeps the own colours of QGIS. The map canvas, layers and project settings are not changed. "Off" returns to the previous theme and removes the installed files. QGIS 3.34+ and 4.x.
