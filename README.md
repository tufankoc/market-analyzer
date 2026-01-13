# Market Analyzer

Bu proje, seçilen hisse senetleri için kapsamlı teknik ve temel analiz raporları oluşturan, finansal verileri yorumlayan Python araçlarını içerir.

## Özellikler

- **Geçmiş Fiyat Analizi (OpenBB):** Hissenin geçmiş fiyat hareketlerini, volatilitesini ve değişim yüzdelerini analiz eder.
- **Teknik Analiz (TradingView):** Osilatörler ve hareketli ortalamalar kullanarak AL/SAT sinyalleri üretir (RSI, MACD vb.).
- **Temel Analiz (Yahoo Finance):** F/K, PD/DD, ROE gibi temel değerleme oranlarını çeker ve yorumlar.
- **Otomatik Yorumlama:** Sayısal verileri insan tarafından okunabilir anlamlı finansal yorumlara dönüştürür.

## Gereksinimler

Projenin çalışması için aşağıdaki Python kütüphanelerine ihtiyacınız vardır:

```bash
pip install openbb tradingview_ta yfinance
```

## Kullanım

Terminal üzerinden `main.py` dosyasını çalıştırarak bir hisse senedi sembolü verin:

```bash
# Türk Hisseleri İçin (BIST)
python3 main.py BIST:THYAO
python3 main.py BIST:GARAN

# Global Hisseler İçin
python3 main.py AAPL
```

## Dosya Yapısı

- `main.py`: Ana çalışan dosya. Raporu oluşturur ve ekrana basar.
- `fetch_stock_data.py`: OpenBB entegrasyonu (Fiyat verileri).
- `fetch_tradingview_ta.py`: TradingView entegrasyonu (Teknik Analiz).
- `fetch_yfinance_fundamentals.py`: Yahoo Finance entegrasyonu (Temel Analiz).
