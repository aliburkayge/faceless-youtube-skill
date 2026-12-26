# 0. Kurulum: iki API anahtarı

İlk kullanımda ya da "anahtarlarımı kuralım" denince önce `python scripts/anahtar.py` çalıştır. Eksik olanı aşağıdaki sırayla, **adım adım ve tek tek** anlat; kullanıcı bir adımı bitirmeden sonrakine geçme.

**Güvenlik:** Anahtarı sohbete yazmasını isteme. Yazarsa uyar, o anahtarı silip yenisini almasını söyle. Anahtarı dosyaya, koda ya da komut çıktısına yazma.

## 1. anahtar: YouTube (Google, ücretsiz)
Niş, rakip, yorum ve konu ölçümü bununla yapılır.
1. https://console.cloud.google.com adresinde Google hesabıyla gir, üstteki proje menüsünden **yeni proje** aç.
2. Arama kutusuna **YouTube Data API v3** yaz, sayfasında **Etkinleştir**'e bas.
3. **API'ler ve Hizmetler > Kimlik bilgileri > Kimlik bilgisi oluştur > API anahtarı**.
4. API kısıtlaması olarak yalnız **YouTube Data API v3**'ü seç, anahtarı kopyala.

## 2. anahtar: AI33 (ses, ücretli kredi)
Seslendirme bununla yapılır; araştırma ve script için gerekmez.
1. https://ai33.pro adresinde hesap aç, kredi al.
2. Sitedeki **API key** bölümünden anahtarı kopyala.

## Bilgisayara tanıtma
Kullanıcı bu komutları **kendi terminalinde** çalıştırır, tırnak içine kendi anahtarını yapıştırır.

Windows (PowerShell):
```powershell
setx YOUTUBE_API_KEY "google-anahtarın"
```
```powershell
setx AI33_API_KEY "ai33-anahtarın"
```
Mac / Linux: `~/.zshrc` ya da `~/.bashrc` dosyasına `export YOUTUBE_API_KEY="..."` ve `export AI33_API_KEY="..."` satırlarını ekle.

Sonra Claude Code kapatılıp yeniden açılır ve `python scripts/anahtar.py` iki satırda da **TAMAM** göstermelidir.
