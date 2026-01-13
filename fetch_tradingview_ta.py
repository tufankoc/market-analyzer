import json
import sys
try:
    from tradingview_ta import TA_Handler, Interval, Exchange
except ImportError:
    # Kütüphane yüklü değilse kullanıcıyı bilgilendir
    print(json.dumps({"error": "tradingview_ta modülü bulunamadı. Lütfen 'pip install tradingview_ta' komutu ile kurunuz."}))
    sys.exit(1)

def fetch_analysis(symbol_input):
    """
    Verilen sembol için TradingView teknik analiz verilerini çeker.
    
    Args:
        symbol_input (str): Sembol adı (örn: "BIST:THYAO" veya sadece "THYAO")
    """
    try:
        # Gelen sembolü ayrıştırıyoruz. 
        # Eğer 'BIST:THYAO' gibi geldiyse ':' karakterinden sonrasını ('THYAO') alıyoruz.
        # Bu script özelinde BIST ve Turkey screener'ı sabitlenmiş durumdadır.
        clean_symbol = symbol_input.split(':')[-1]
        
        # TA_Handler: TradingView teknik analiz işleyicisini oluşturuyoruz.
        # symbol: Analiz edilecek hisse senedi (örn: THYAO)
        # screener: 'turkey' (Türkiye piyasası)
        # exchange: 'BIST' (Borsa İstanbul)
        # interval: 1 saatlik veriler (Interval.INTERVAL_1_HOUR)
        handler = TA_Handler(
            symbol=clean_symbol,
            screener='turkey',
            exchange='BIST',
            interval=Interval.INTERVAL_1_HOUR
        )
        
        # Analizi çalıştırıp sonuçları alıyoruz.
        analysis = handler.get_analysis()
        
        # Çıktı formatını hazırlıyoruz.
        output = {
            'symbol': symbol_input,                   # Girdi olarak gelen ham sembol
            'summary': analysis.summary,              # Özet sonuç (BUY, SELL, NEUTRAL vb.)
            'oscillators_detail': analysis.oscillators, # Osilatör detayları
            'moving_averages_detail': analysis.moving_averages, # Hareketli ortalama detayları
            'all_indicators': analysis.indicators     # İndikatörlerin ham değerleri (RSI, MACD vb.)
        }
        
        # Sonucu döndürüyoruz.
        return output
        
    except Exception as e:
        # Hata durumunda hata sözlüğünü döndürüyoruz.
        return {'error': str(e)}

if __name__ == "__main__":
    # Komut satırından argüman bekleniyor.
    # Kullanım: python fetch_tradingview_ta.py BIST:THYAO
    if len(sys.argv) > 1:
        s_raw = sys.argv[1]
    else:
        # Eğer argüman verilmezse varsayılan bir değer ile test edebiliriz veya hata dönebiliriz.
        # Burada kullanıcıya kullanım bilgisini JSON hatası olarak dönmek, entegrasyonlar için daha güvenlidir.
        # Ancak test kolaylığı için varsayılan bir değer de tanımlanabilir. 
        # Biz hata/uyarı dönmeyi tercih edelim.
        # s_raw = "BIST:THYAO" # Test için açılabilir
        print(json.dumps({"error": "Lütfen analiz edilecek sembolü argüman olarak veriniz. Örn: python script.py BIST:THYAO"}))
        sys.exit(1)

    result = fetch_analysis(s_raw)
    print(json.dumps(result, indent=2))
