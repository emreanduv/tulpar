# Tulpar — Yayın durumu (8 Kasım 2026)

Fiyat (Mr. Anduv! kuralı G70, 17 Kasım 2026): **ücretsiz indir**, Dünya 1 ücretsiz; devamı uygulama içi tek seferlik **Tam Sürüm 1,99 $** (`com.anduv.tulpar.tamsurum`, @capgo/native-purchases). Reklam yok.

## Hazır olanlar
- Görsel yenileme (15 Kasım 2026, Mr. Anduv! Görsel Kayıt Defteri çizgisi): piksel kareler yerine konturlu, gölgeli, ışıklı çizgi film çizimleri — Alp, Tulpar, bütün düşmanlar, Yelbegen, karolar, 10 dünyanın boyalı arka planları, tuğ ve bayraklar, HUD, başlık/bölüm kartı/son ekran. Yazı tipi Pixelify yerine Bungee + Rubik (internetsiz, `www/fonts`). Kaynak: `www/gorsel.js` (index.html'e gömülü). Mağaza ekran görüntüleri yeni görünümle yeniden çekilecek.
- Oyun: 1923 bölüm. 1–3 el yapımı; 4–1923 tohumlu bölüm üreticisi (`GEN`), Super Mario Bros düzeni: her dünya 4 bölüm (açık hava → yeraltı → gök/asansör → kale+Yelbegen); açık hava sırayla gündüz orman, bozkır, gece, alacakaranlık. Kaleye Tulpar girmez (SMW kuralı), çıkışta geri gelir. Zorluk 500. bölüme kadar artar. `araclar/dogrula.py` 1923 bölümün hepsinin Tulpar'sız geçilebildiğini denetler., Tulpar'a binme ve süzülme, gamepad, otomatik koşu, internetsiz yazı tipi
- Capacitor projesi: Android `com.anduv.tulpar`, iOS `com.anduv.tulpar`, ikonlar ve açılış ekranları üretildi
- İş akışları: iOS (TestFlight), Android (.aab), Masaüstü (Steam: Windows/macOS/Linux), Quest (APK)
- Mağaza metinleri TR/EN, form cevapları, gizlilik politikası, ekran görüntüleri (iPhone 6.9", iPad 13", Android telefon), Play ikonu ve öne çıkan görsel

## Mr. Anduv!'un son adımları (anahtar / onay)
1. **GitHub:** Depoda `ASC_KEY_P8` secret'ı (Malazgirt'teki Apple anahtarının aynısı).
2. **App Store Connect:** Paid Apps sözleşmesi + banka/vergi bilgisi (bir kerelik) → "Yeni uygulama" Bundle ID `com.anduv.tulpar`, SKU `tulpar` → indirme ücretsiz; Uygulama İçi Satın Alma → Tüketilmeyen → `com.anduv.tulpar.tamsurum`, 1,99 $ (inceleme ekran görüntüsü: Tam Sürüm ekranı).
3. **Google Play Console:** Ödeme profili (bir kerelik) → yeni uygulama "Tulpar", **Ücretli** → `.aab`'yi `imza-anahtari/tulpar-upload.jks` ile imzala ve Kapalı test'e yükle.
4. **Steam:** Steam Direct ücreti (100 $) ödendiğinde gelen App ID ile "Masaüstü" iş akışını çalıştır.
5. **Meta Horizon:** Geliştirici panelinde yeni 2D uygulama → Quest iş akışından çıkan APK'yı imzala ve yükle.

## İmza anahtarları — KAYBETME
- Android yükleme anahtarı: `imza-anahtari/tulpar-upload.jks` (git dışında). Oluşturmak için:
  `keytool -genkeypair -v -keystore imza-anahtari/tulpar-upload.jks -alias tulpar -keyalg RSA -keysize 2048 -validity 10000`
- Quest anahtarı: `imza-anahtari/tulpar-quest.jks`
- Yedek: Google Drive → "Tulpar — Yedekler"

## Yol haritası
- 1.0: 1923 bölüm, 4 dünya (şimdiki)
- 1.0 Meta Horizon: Quest'te 2D pencere (panel) sürümü, 1,99 $
- 1.1: VR maket modu (bölüm masanın üstünde 3D maket, alp ve Tulpar içinde koşar, süzülürken kanatlar oyuncunun etrafında); İngilizce arayüz; Steam başarımları; yeni dünya (Kutlu Göl: su altı bölümleri)
- 1.2: "Tamga Ustası" bölüm editörü (1923 bölüm hedefi oyuncu bölümleriyle dolar)
- Saat: "Tulpar Süzülüşü" (`store/saat-plani.md`)
