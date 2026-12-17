# 6. Ses

## Üretim
- Bir TTS API'si kullan (ElevenLabs ya da onu sunan bir aracı servis). Claude metni API'ye gönderir, işi bekler, sesi indirir.
- **Kelime zamanlarını da al** (her kelimenin başlangıç/bitiş saniyesi). Kurgunun bütün zamanlaması buna göre yapılır. Servis vermezse Whisper ile çıkar.
- Uzun script'i paragraf paragraf üret; bozuk çıkan parçayı tek başına yeniden üretebilirsin.
- Kendi ses klonun varsa dil bilmesen de video senin sesinle konuşur.

## Bilinen tuzaklar
- **Duygu etiketleri** (`[serious]`, `[short pause]` …) yalnız destekleyen modelde çalışır. Yanlış modelde etiket sesli okunur. Doğru model kimliğini gönder.
- **Tekrar hatası:** Model bazen bir cümleyi birkaç kez okuyup sonrakini atlar. Kulakla yakalanmaz → 8. adımdaki metin kıyası zorunlu.
- **Telaffuz listesi:** Yanlış okunan her kelimeyi kanal kartına yaz, sonraki script'lerde baştan düzelt.
- Anahtar ortam değişkeninde/ayar dosyasında durur, koda ya da repoya girmez.

## Kapı
- [ ] mp3/wav + kelime zamanları dosyası
- [ ] Telaffuz listesi kontrol edildi
