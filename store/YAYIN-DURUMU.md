
## 21 Kasım 2026 — App Store incelemesi (22 Kasım: ONAYLANDI, Ready for Distribution)
- Karagöz ile Hacivat: Gök Yolu 1.1.0 (build 7) ve Tam Sürüm (com.anduv.tulpar.tamsurum, 1,99 $) birlikte incelemeye gönderildi. Onay gelince kendiliğinden yayına çıkar (AFTER_APPROVAL).
- Uygulama Gizliliği: Veri toplanmıyor (yayınlandı). Satış: 174 ülke (Çin ana karası hariç: oyun onay numarası ve güvenlik değerlendirmesi gerekir).
- Onaydan sonra: store/SON-SURUM = 1.1.0.
- 22 Kasım 2026: Mağaza sayfasında "Dil: İngilizce" görünüyordu (Türkçe sayfa metinleri yerinde, ama derleme yalnız İngilizce bildiriyordu). Info.plist'e CFBundleLocalizations (tr, en) ve projeye tr bölgesi eklendi; sonraki sürümle "Türkçe, İngilizce" görünecek.
- 22 Kasım 2026: Apple onayladı, yayında. Mağaza: https://apps.apple.com/app/id6836176481
- 22 Kasım 2026: 1.1.1 (build 9) incelemeye gönderildi: Yelbegen kalesi kapısı düzeltmesi (eşinin bulduğu hata), Türkçe dil bildirimi, ses koruyucu. Emre TestFlight'ta denedi, onayladı.

## 12 Aralık 2026 — Google Play kapalı testi başlatıldı
- Play uygulaması: "Karagöz ile Hacivat: Gök Yolu" (en-US "Karagoz & Hacivat: Sky Road"), paket com.anduv.tulpar, varsayılan dil tr-TR, Oyun → Aksiyon; etiketler Platform, Arcade, Aksiyon-macera, Macera Oyunları, Koşucu.
- Uygulama içeriği: gizlilik politikası (vitrin), reklam yok, veri toplanmıyor/paylaşılmıyor, hedef kitle 13+, IARC: PEGI 3, ESRB Everyone, USK 6, ClassInd 14 (kuzgunlar gerçek hayvan sayıldı), dijital satın alma: Tam Sürüm (ganimet kutusu yok).
- Mağaza girişi TR + EN; görseller store/play/ (ekran görüntüleri 2:1'e zemin rengiyle genişletildi, öne çıkan görsel alfasız).
- Kapalı test (Alpha): 1.1.3 (sürüm kodu 1), imzalı AAB builds/android/gokyolu-1.1.3-imzali.aab, 178 ülke + dünyanın geri kalanı, test kullanıcıları Google Grubu testers-community@googlegroups.com, geri bildirim emreanduvart@gmail.com. 18 değişiklikle Google incelemesine gönderildi.
- Dahili test: "Mr. Anduv! Testçiler" listesi işaretli.
- Play Tam Sürüm: com.anduv.tulpar.tamsurum (satın alma seçeneği tam-surum) 1,99 $ / 119,99 ₺ / 2,19 €, 176 ülke, etkin.
- App Store 1.1.3 yayında (READY_FOR_SALE), SON-SURUM 1.1.3.
- Ortak pano: TULPAR → KARAGÖZ İLE HACİVAT (kaptan-mecit, legend-heads, kervan-yolu, yokus-yolu, demir-kagni, vitrinler, yasam-rehberi, vitrin sitesi).
- Üretim için: en az 12 test kullanıcısı, 14 gün kapalı test. Play'de yayına çıkınca vitrin.js URUNLER'e Play paketi.
- CI imzası için PLAY_KEYSTORE_B64 / PLAY_KEYSTORE_PASS sırları repoya eklenmeli (anahtar Emre'nin Mac'inde: Belgeler/tulpar/imza-anahtari).
- 12 Aralık 2026: Testers Community'ye gönderildi (Starter, 15 testçi, 1 kredi; kalan 3 Starter kredisi). Katılım bağlantısı https://play.google.com/apps/testing/com.anduv.tulpar; Play incelemesi bitince testçiler başlar (16 günlük takvim).

## 23 Aralık 2026 — Testers Community raporu işlendi, 1.1.12
- Rapor (geri bildirim + üretim soruları) okundu, öneriler tek tek tartıldı. Uygulananlar: ilk açılışta 3 adımlı etkileşimli rehber (G159), Android geri tuşu sorusuz kapatmaz (G158, @capacitor/app), Ayarlar'da "Arkadaşına öner" (G160), ipucu kartı mola düğmesini kapatmıyor, açıklamalı mağaza görselleri TR + EN (P19, araclar/tanitim-gorselleri.py), kısa açıklamalar ASO için yenilendi. Alınmayan: paylaşım bağlantısı izleme (veri toplamıyoruz).
- Google Play: 1.1.12 (sürüm kodu 9) elle imzalandı (CI sırrı yok), builds/android/gokyolu-1.1.12-imzali.aab, play-yukle ile alpha'ya; TR/EN mağaza girişi değişiklikleriyle birlikte incelemede.
- App Store: 1.1.12 (build 21) TestFlight'ta; sürüm açıldı, metinler ve 4 set × 7 açıklamalı görsel yüklendi (asc-magaza). İncelemeye gönderim Emre'nin cihaz denemesinden sonra (ios-gonder surum=1.1.12 onay=EVET).
- SON-SURUM 1.1.11 (App Store'da yayında).
- Üretim başvurusu taslağı: store/uretim-basvurusu.md (14 gün ≈ 27 Aralık'ta dolar).

## 27 Aralık 2026 — Google Play üretim erişimi başvurusu gönderildi
- 14 gün / 12 testçi ölçütleri tamamlandı. Başvuru 10:10ta gönderildi (cevaplar store/uretim-basvurusu.md ile aynı içerik, 300 karaktere kısaltıldı; beklenen yükleme 10 bin-100 bin, test kullanıcısı bulmak: Kolay). Google genelde 7 gün içinde e-postayla bildirir. Onay gelince 1.1.12 üretime çıkar, vitrin.js URUNLER e Play paketi eklenir.
