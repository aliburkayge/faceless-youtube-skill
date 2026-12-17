# 8. Denetim

Dili bilmesen de videoyu **ölçerek** denetlersin. Bu adım geçmeden video takvime girmez.

## Ses ↔ script
1. Bitmiş videonun sesini Whisper ile yazıya dök (`condition_on_previous_text=False`, tekrar döngüsünü önler).
2. `python scripts/metin_kiyas.py script.txt transkript.txt` → benzerlik yüzdesi + atlanan / değişen / tekrar eden satırlar.
3. Eşik: **≥ %95**. Altındaysa farkları tek tek dinle; TTS hatasıysa o paragrafı yeniden üret.
4. Whisper rakamları ve bileşik kelimeleri farklı yazabilir; sahte alarmları kelime zamanlarıyla kontrol et.

## Görüntü
1. `python scripts/kare_sayfasi.py final.mp4` → bitmiş videonun her sahnesi tek sayfada.
2. Bak: kenardan taşan/kesilen yazı, yanlış açılan harita, 8 sn'den uzun değişmeyen kare, siyah kare, filigran, logolu kaynak.
3. Kapak ile ilk kare aynı mı?

## Teknik
- Ses yüksekliği ≈ −14 LUFS (`ffmpeg -i final.mp4 -af loudnorm=print_format=summary -f null -`).
- Ses kesik/cızırtılı değil, müzik anlatımı bastırmıyor.
- Çözünürlük ve süre beklenen değerde.

## Kapı
- [ ] Metin benzerliği ≥ %95
- [ ] Kare sayfası temiz
- [ ] LUFS ve teknik kontroller tamam
- [ ] Kaynak/lisans listesi açıklamaya hazır
