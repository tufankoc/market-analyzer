import yfinance as yf
import json
import sys

def fetch_fundamentals(symbol_input):
    """
    Belirtilen sembol için Yahoo Finance üzerinden temel analiz (fundamentals) verilerini çeker.
    
    Args:
        symbol_input (str): Sembol adı (örn: "BIST:THYAO" veya "THYAO")
    """
    try:
        # Sembolü BIST formatına (Yahoo Finance için 'SYM.IS') çeviriyoruz.
        # Eğer 'BIST:THYAO' gibi geldiyse ':' sonrasını alıp '.IS' ekliyoruz.
        # Eğer zaten düz geldiyse (örn 'THYAO') yine sonuna '.IS' eklenmeli (BIST varsayımı).
        # Ancak kullanıcı 'AAPL' gibi yabancı hisse girerse '.IS' eklemek hata olabilir.
        # Kullanıcının verdiği snippet sadece Türkiye (BIST) odaklı gibi görünüyor ('split(':')[-1] + '.IS'').
        # Biz de bu mantığı koruyarak BIST için özelleştirilmiş olduğunu varsayıyoruz.
        
        clean_symbol = symbol_input.split(':')[-1]
        yahoo_symbol = f"{clean_symbol}.IS"
        
        # Yahoo Finance Ticker nesnesini oluşturuyoruz.
        ticker = yf.Ticker(yahoo_symbol)
        
        # Detaylı firma bilgilerini (info) çekiyoruz.
        # Bu işlem ağ isteği yapacağı için biraz zaman alabilir.
        info = ticker.info
        
        # İstenen verileri sözlük yapısında topluyoruz.
        # .get() kullanarak veri yoksa None dönmesini sağlıyoruz, hata almayı engelliyoruz.
        res = {
            'symbol': symbol_input,
            'fiyat': info.get('currentPrice'),
            'degerleme': {
                'fk': info.get('trailingPE'),            # Fiyat/Kazanç Oranı (P/E)
                'pddd': info.get('priceToBook'),         # Piyasa Değeri/Defter Değeri (P/B)
                'fd_ebitda': info.get('enterpriseToEbitda'), # Firma Değeri / FAVÖK
                'peg': info.get('pegRatio'),             # PEG Oranı
                'piyasa_degeri': info.get('marketCap')   # Piyasa Değeri
            },
            'karlilik': {
                'roe': info.get('returnOnEquity'),       # Özsermaye Karlılığı
                'roa': info.get('returnOnAssets'),       # Varlık Karlılığı
                'net_kar_marji': info.get('profitMargins'), # Net Kar Marjı
                'brut_marj': info.get('grossMargins')    # Brüt Kar Marjı
            },
            'borc_nakit': {
                'borc_ozsermaye': info.get('debtToEquity'), # Borç/Özsermaye Oranı
                'cari_oran': info.get('currentRatio'),      # Cari Oran
                'hisse_basi_nakit': info.get('totalCashPerShare'), # Hisse Başına Nakit
                'ozsermaye': info.get('totalStockholderEquity')    # Toplam Özsermaye
            },
            'buyume': {
                'gelir_buyumesi': info.get('revenueGrowth'),   # Gelir Büyümesi
                'kazanc_buyumesi': info.get('earningsGrowth')  # Kazanç Büyümesi
            }
        }
        
        # Sonucu döndürüyoruz.
        return res
        
    except Exception as e:
        # Hata durumunda hata sözlüğünü döndürüyoruz.
        return {'error': str(e)}

if __name__ == "__main__":
    # Komut satırından sembol argümanı bekliyoruz.
    if len(sys.argv) > 1:
        s_raw = sys.argv[1]
    else:
        # Argüman yoksa hata dönüyoruz.
        print(json.dumps({"error": "Lütfen bir sembol belirtin. Örn: python script.py BIST:THYAO"}))
        sys.exit(1)

    result = fetch_fundamentals(s_raw)
    print(json.dumps(result, indent=2))
