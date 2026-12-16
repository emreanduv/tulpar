# Karagöz ile Hacivat: Gök Yolu

<!-- mr-anduv:bas -->
> **Kanatlı at Tulpar'la 1923 bölümlük platform macerası. iOS ve Android.**
>
> [App Store](https://apps.apple.com/tr/app/id6836176481) · [Gizlilik](https://emreanduv.github.io/tulpar/gizlilik.html) · [Bütün oyunlarımız](https://emreanduv.github.io/)
>
> Fiyat: 1,99 $ (ücretsiz indirme + oyun içinde Tam Sürüm), reklamsız. *Bir Mr. Anduv! yapımıdır.*
<!-- mr-anduv:son -->


Piksel grafikli, yandan görünümlü platform oyunu. Genç bir alp, kanatlı tay Tulpar'la birlikte Ötüken Ormanı'ndan Bozkır'a, oradan Demir Dağ'a uzanan yola çıkar. 1923 bölüm: ilk 3 bölüm el yapımı, 4–1923 arası bölüm üreticiyle (4 dünya, her 25 bölümde Yelbegen). Reklamsız, internetsiz, veri toplamaz. Fiyat: 1,99 $.

Bir Mr. Anduv! yapımıdır.

## Klasörler
- `www/` → Oyunun kendisi (tek dosya `index.html`, internetsiz çalışır; yazı tipi Pixelify Sans, SIL OFL, `www/fonts/`)
- `android/` → Android Studio projesi (Capacitor, paket `com.anduv.tulpar`, dikey kilitli)
- `ios/` → Xcode projesi (Capacitor, dikey kilitli)
- `desktop/` → Steam kabuğu (Electron + steamworks.js; Windows, macOS, Linux/Pardus)
- `assets/` → İkon 1024, açılış ekranı, Google Play öne çıkan görsel
- `store/` → Mağaza metinleri (TR/EN), form cevapları, gizlilik politikası, ekran görüntüleri
- `araclar/` → `dogrula.py` (1923 bölümün geçilebilirliği), `gorseller.py` (ikon/açılış/öne çıkan görseli oyunun kendi çizimleriyle üretir), `ekran-goruntuleri.py` (mağaza ekran görüntüleri)
- `.github/workflows/` → iOS (TestFlight), Android (`.aab`), Masaüstü (Steam), Quest (APK)

## Bilgisayarda deneme
```
npm install
npm run serve        # http://localhost:8771/www/
```
Klavye: ← → yürü · Z / Boşluk zıpla · X kıvılcım · Esc menü. Gamepad de çalışır.

## Oyunu değiştirince
`www/index.html` içinde düzenle → `npx cap sync` → GitHub'a gönder → Actions'tan ilgili iş akışını elle başlat.

## Platformlar
| Mağaza | Yol | Durum |
|---|---|---|
| App Store | Actions → "iOS (App Store Connect / TestFlight)" | `YAYIN-DURUMU.md` |
| Google Play | Actions → "Android (Google Play paketi)" → `.aab` imzala | `YAYIN-DURUMU.md` |
| Steam | Actions → "Masaüstü (Steam…)" | Steam App ID bekleniyor |
| Meta Horizon (Quest) | Actions → "Tulpar (Meta Quest APK)" (emreanduv.github.io/tulpar PWA'sından) | 2D panel uygulaması |
| Apple Watch / Wear OS | Ayrı yerel mini oyun: "Tulpar Süzülüşü" | Planlandı (`store/saat-plani.md`) |
