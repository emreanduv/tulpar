# Tulpar Süzülüşü — Apple Watch ve Wear OS mini oyunu (plan)

Saatte tam platform oyunu oynanmaz: ekran ve dokunma alanı çok küçük. Saat sürümü, ana oyunun en sevilen anından, Tulpar'ın süzülmesinden çıkan tek dokunuşlu bir mini oyun olur.

## Oynanış
- Tulpar sağa doğru kendiliğinden uçar. Ekrana dokundukça kanat çırpar, bırakınca alçalır.
- Kayalık sivri uçların, dev kuşların ve lav sütunlarının arasından geçilir; akçe toplanır.
- Apple Watch'ta Digital Crown, Wear OS'ta döner çerçeve ile de kanat çırpılabilir.
- Bölümler 20–40 saniye. 1923 bölüm imzası: her 10 akçe bir bölüm sayılır, sayaç 1923'e doğru ilerler.
- Ana ekranda "Bir Mr. Anduv! yapımıdır."

## Teknik
- Apple Watch: SwiftUI + SpriteKit, watchOS uygulaması iOS Tulpar'a eşlik eden hedef (companion target) olarak eklenir. Ayrı satış yok, iPhone sürümüyle gelir.
- Wear OS: Kotlin + Compose for Wear OS. Android Tulpar'la aynı paket adı altında Play'e yüklenen ayrı bir "Wear" derlemesi olarak gelir.
- Sprite'lar ana oyundaki piksel haritalardan (`www/index.html` → TULB, ALB…) PNG olarak dışa aktarılır.

## Sıra
1. Telefon sürümleri mağazaya girsin (App Store + Google Play).
2. Watch hedefini Xcode projesine ekle, iOS iş akışına watchOS arşivini kat.
3. Wear OS modülünü `android/` içine ekle, Android iş akışı iki paket üretsin.
