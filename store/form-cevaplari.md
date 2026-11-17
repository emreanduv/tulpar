# Tulpar — Mağaza formlarının hazır cevapları

## Ücretli uygulama için bir kerelik şartlar (Mr. Anduv! hesabında daha önce yapılmadıysa)
- **App Store Connect:** Business → "Paid Apps" sözleşmesi imzalanmış, banka ve vergi (W-8BEN) bilgileri girilmiş olmalı (uygulama içi satın alma için de şart). Uygulama fiyatı **0 (ücretsiz)**; Uygulama içi satın alma: **Tam Sürüm** (`com.anduv.tulpar.tamsurum`, tüketilmeyen/non-consumable, 1,99 $). Dünya 1 (1-1…1-4) ücretsiz; Dünya 2 ve sonrası Tam Sürüm ile açılır. Ana ekranda ★ Tam Sürüm, Ayarlar'da satın al ve "Satın alımı geri yükle".
- **Google Play Console:** Ödeme profili (Payments profile) açılmış ve hesaba bağlanmış olmalı.
- **Google Play:** Uygulama **Ücretsiz** açılır (Mr. Anduv! kuralı G70: doğrudan paralı ürün yok). Ödemeler profili gerekir; Para kazanma → Uygulama içi ürünler → `com.anduv.tulpar.tamsurum` (1,99 $).

## Google Play Console → "Uygulamanızı ayarlayın"
- **Uygulama mı oyun mu:** Oyun · **Ücretsiz** · Uygulama içi ürün: Tam Sürüm 1,99 $ (Play diğer ülkeleri otomatik çevirir)
- **Uygulama erişimi:** Tüm işlevler kısıtlamasız kullanılabilir (giriş yok).
- **Reklamlar:** Hayır.
- **İçerik derecelendirmesi (IARC):**
  - Kategori: Oyun
  - Şiddet: Evet, çizgi film tarzı. Düşmanın üstüne basılır, düşman yassılır ya da ekrandan düşer. Kan yok.
  - Korku, cinsellik, çıplaklık, küfür, uyuşturucu/alkol/tütün, kumar: Hayır
  - Kullanıcı etkileşimi, sohbet, paylaşım, konum: Hayır
  - Dijital satın alma (uygulama içi): Hayır
- **Hedef kitle:** 13 yaş ve üzeri (13–15, 16–17, 18+). Çocuklara özel tasarlanmadı.
- **Veri güvenliği:** Veri toplanmıyor, paylaşılmıyor → "Hayır", form biter.
- **Gizlilik politikası URL'si:** https://emreanduv.github.io/tulpar/gizlilik.html
- **Mağaza kaydı:** `magaza-metinleri.md` · ikon `play-icon-512.png` · öne çıkan görsel `../assets/feature-graphic.png` · ekran görüntüleri `screenshots/`
- **Kategori:** Oyun → Aksiyon · Etiketler: Platform, Retro, Macera
- **İletişim e-postası:** emreanduvart@gmail.com

## Google Play → Kapalı test
- Kanal: "Kapalı test – Alpha"
- Test kullanıcıları: emreanduvart@gmail.com, muhammettanir1@gmail.com, melikebayramcavus@gmail.com (Hisar/Malazgirt test listesine eklenebilir)
- Ücretli uygulamada test kullanıcıları ücret ödemez (lisanslı test kullanıcısı olarak eklenirler).

## App Store Connect
- **Yeni uygulama:** Platform iOS · Ad: Tulpar · Dil: Türkçe · Bundle ID: `com.anduv.tulpar` · SKU: `tulpar`
- **Fiyatlandırma:** Ücretsiz; uygulama içi satın alma Tam Sürüm 1,99 $ kademesi, tüm ülkeler
- **Kategori:** Oyunlar → Aksiyon (ikincil: Macera)
- **Yaş derecesi anketi:** Çizgi film / fantastik şiddet: Seyrek/hafif. Diğerleri: Yok. Beklenen: 9+
- **Uygulama gizliliği:** Data Not Collected
- **Şifreleme (Export Compliance):** Info.plist'te `ITSAppUsesNonExemptEncryption = false`, ek belge gerekmez
- **TestFlight test kullanıcıları:** emreanduv@hotmail.com, zeynepbayramcavus@icloud.com, mbayramcavus@icloud.com, mebayramcavus@icloud.com

## Steam (Steamworks)
- Steam Direct ücreti: uygulama başına 100 $ (oyun 1000 $ brüt kazanınca geri ödenir)
- Fiyat: 1,99 $ (Steam'in önerdiği bölgesel fiyatları kabul et)
- İçerik anketi: Çizgi film şiddeti var, kan yok, olgun içerik yok
- Desteklenen: Windows, macOS, Linux (Steam Deck uyumlu: gamepad ve 16:10 ekran)
- Paketler: GitHub → Actions → "Masaüstü (Steam…)" → `steam_app_id` girilerek

## Meta Horizon Store (Quest)
- Uygulama türü: 2D (panel) uygulama · Fiyat: 1,99 $
- APK: GitHub → Actions → "Tulpar (Meta Quest APK)" → imzasız APK, yerelde `tulpar-quest.jks` ile imzalanır
- Kontrol: Quest kolları gamepad olarak çalışır (sol çubuk yürü, A zıpla, X/B kıvılcım)
