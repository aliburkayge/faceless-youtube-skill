# 6. Ses

## Üretim
- Bir TTS API'si kullan. Örnek düzen: AI33 (`AI33_API_KEY` ortam değişkeni) ya da ElevenLabs. Claude metni API'ye gönderir, işi bekler, sesi indirir. Güncel uç noktaları servisin kendi API belgesinden oku.
- **Kelime zamanlarını da al** (her kelimenin başlangıç/bitiş saniyesi). Kurgunun bütün zamanlaması buna göre yapılır. Servis vermezse Whisper ile çıkar.
- Uzun script'i paragraf paragraf üret; bozuk çıkan parçayı tek başına yeniden üretebilirsin.
- Kendi ses klonun varsa dil bilmesen de video senin sesinle konuşur.

## Kendi sesini klonlama
Kullanıcıya **yalnız kendi sesini** ya da yazılı izni olan sesi klonlamasını söyle. Düşük maliyetli yol: (1) ElevenLabs'te kendi sesini klonla, (2) hedef dilde kısa bir örnek üret, (3) örneği AI33 arayüzüne yükleyip orada klonla, (4) bütün videoları o klonla seslendir. Klonu arayüzden kullanıcı oluşturur, Claude listeden kimliğini alıp kullanır. Fiyatlar değişir, kullanıcıya söylemeden önce sayfadan bak.
Kendi sesinin klonu YouTube'da ayrıca beyan istemez. Gerçek sanılabilecek yapay görüntü, olay ya da konuşma beyan ister: https://support.google.com/youtube/answer/14328491

## Bilinen tuzaklar
- **Duygu etiketleri** (`[serious]`, `[short pause]` …) yalnız destekleyen modelde çalışır. Yanlış modelde etiket sesli okunur. Doğru model kimliğini gönder.
- **Tekrar hatası:** Model bazen bir cümleyi birkaç kez okuyup sonrakini atlar. Kulakla yakalanmaz → 8. adımdaki metin kıyası zorunlu.
- **Telaffuz listesi:** Yanlış okunan her kelimeyi kanal kartına yaz, sonraki script'lerde baştan düzelt.
- Anahtar ortam değişkeninde/ayar dosyasında durur, koda ya da repoya girmez.

## Kapı
- [ ] mp3/wav + kelime zamanları dosyası
- [ ] Telaffuz listesi kontrol edildi
