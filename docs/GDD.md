# Karagöz ile Hacivat: Gök Yolu — Oyun Tasarım Belgesi (GDD)

**Version:** 1.0 · **Updated:** 2026-12-06 · [Features](#feature-index) · [Decisions](#decisions) · [Change log](#change-log)

Tek sayfa: oyun bütün olarak. Kurallar önce evrendedir (emreanduv/emreanduv-tamga-yolu `evren/`), bu belge oyuna özgü olanı tutar. Sayılar koddadır; burada yalnız özet.

## Summary
Karagöz ile Hacivat, tamga bloğundan çıkan kanatlı tay Tulpar'a binip Kapadokya'dan Isık Göl'e uzanan yola çıkar. Koş, zıpla, düşmanın üstüne bas, süre dolmadan tuğa ulaş; her kalenin sonunda üç başlı Yelbegen.

| | |
|---|---|
| Genre and camera | Yandan görünümlü zıpla-koş platform |
| Audience | Her yaş, gündelik oyuncu; Türkçe + İngilizce |
| Platforms and input | iOS, Android, (Steam, Quest uygun olanlarda) · Dokunmatik; klasik kumanda; oyun kolu; WASD/oklar |
| Session | Bölüm 2–4 dk; 1923 bölüm |
| Engine | Web (tuval) tek dosya + Capacitor; ayrıca `unity/` ve `unreal/` iskeleti (G115) |
| Scope | Yayında / yayına hazırlanıyor; 1,99 $ (ücretsiz indirme + oyun içinde Tam Sürüm) |
| References | Klasik zıpla-koş platform oyunları (süre, akçe, can kuralları) |

## Pillars
1. **Klasik kurallar.** Süre, katlanan puan, 100 akçede can; alışkın oyuncu hemen anlar.
2. **Tulpar süzülür.** Binek kahramanın yeteneğini değiştirir, ödül değil araçtır.
3. **Gerçek yerler.** Bölümler Türkiye ve Türk yurtlarının güzellikleri.

## Core loop
```
koş → zıpla/ez → tamga/akçe topla → tuğa ulaş → dünya haritasında ilerle → kale ve Yelbegen
```

## Feature index

| Feature | Status | Scope | Summary | Docs |
|---|---|---|---|---|
| İki kahraman | implemented | MVP | Hızlı Karagöz, yüksek zıplayan Hacivat | — |
| Tulpar | implemented | MVP | Binme ve süzülme | — |
| Güçler | implemented | MVP | Kımız tası, od kıvılcımı, kut ışığı | — |
| Dünya haritası | implemented | MVP | Gizli patikalar, kaleler | — |
| Dil sorusu ve rehber | implemented | MVP | İlk açılışta dil; ilk karşılaşmada ipucu kartı; Nasıl Oynanır (Standart 1-2, 9) | — |
| Puan, paylaş, bize yaz, verilerimi sil | implemented | MVP | Test geri bildirim standardı (Standart 3-6) | — |
| Ses koruyucu, ekran uyanık, kayıt eşitleme, bildirim | implemented | MVP | Ortak çekirdek dosyalar (G75, G84, G90, G109) | — |
| Oyun hissi (his.js) | implemented | later | Yumuşak sarsıntı, vuruş duraklaması (G117) | — |

## Decisions

| ID | Date | Decision | Alternatives considered | Why | Affects |
|---|---|---|---|---|---|
| D-001 | 2026-12-06 | Fiyat: ücretsiz indirme + ilk bölüm sonunda oyun içinde tek seferlik Tam Sürüm 1,99 $ | Peşin ücret; reklam | Önce dene, sonra al; reklamsız kalır (Emre, 17 ve 30 Kas 2026) | Tam Sürüm, mağaza |
| D-002 | 2026-12-06 | Mr. Anduv! evreninde yaşar: Türk / Türk-İslam kaynağı, ortak karakterler, 1923 ve imza | Bağımsız tema | Her ürün ötekinin kapısı (EVREN.md) | İçerik, metin, çizim |
| D-003 | 2026-12-06 | Önce evren ve kurallarımız, sonra yardımcılar (ChatGPT, Gemini, gamedev tarifleri) | — | HUKUK.md 15. madde | Bütün işler |

## Open questions
- **Risks:** Test geri bildirimi gelince bu belgede ilgili satır güncellenir.

## Change log
**1.0 (2026-12-06):** ilk tek sayfalık belge, mağaza metni ve koddan (gamedev game-docs, G118).
