import json
import contextlib
import io
import sys

# Standart çıktı akışını (stdout) geçici olarak bir belleğe yönlendiriyoruz.
# Bunun amacı, 'openbb' kütüphanesini import ederken oluşan gereksiz log/bilgi mesajlarını gizlemektir.
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    # OpenBB platformunu import ediyoruz.
    # Bu kütüphane finansal verileri çekmek için kullanılır.
    # Not: Bu import işlemi öncesinde 'openbb' paketinin kurulu olması gerekir (pip install openbb).
    try:
        from openbb import obb
    except ImportError:
        # Eğer kütüphane yoksa kullanıcıyı bilgilendirmek için hata fırlatıyoruz (sessiz moddan çıkarak).
        sys.stdout = sys.__stdout__
        print("Hata: 'openbb' kütüphanesi bulunamadı. Lütfen 'pip install openbb' komutu ile kurunuz.")
        sys.exit(1)

def fetch_stock_data(symbols):
    """
    Belirtilen semboller için geçmiş hisse senedi verilerini çeker ve işler.
    
    Args:
        symbols (list): Hisse senedi sembollerinin listesi (örn. ["AXP", "AAPL"]).
        
    Returns:
        dict: Sembol başına işlenmiş verileri içeren sözlük.
    """
    out = {}

    for sym in symbols:
        try:
            # OpenBB üzerinden geçmiş verileri çekiyoruz.
            # provider="yfinance": Veri sağlayıcı olarak Yahoo Finance kullanılıyor.
            # interval="1d": Günlük veriler.
            # period="1mo": Son 1 aylık veriler.
            r = obb.equity.price.historical(
                symbol=sym,
                provider="yfinance",
                interval="1d",
                period="1mo"
            )

            # Gelen sonucu Pandas DataFrame'e çeviriyoruz.
            # .tail(30): Sadece son 30 kaydı alıyoruz.
            # .reset_index(): Tarih indeksini normal bir kolona çeviriyoruz.
            df = r.to_df().tail(30).reset_index()

            # Kolon isimlerini normalize ediyoruz.
            # 'date', 'datetime' veya 'index' adındaki kolonları standart olarak "date" yapacağız.
            # Diğer kolon isimleri olduğu gibi kalacak.
            new_columns = []
            for c in df.columns:
                col_name = str(c).lower()
                if col_name in ["date", "datetime", "index"]:
                    new_columns.append("date")
                else:
                    new_columns.append(c)
            
            df.columns = new_columns

            # DataFrame'i dictionary listesine (JSON uyumlu format) çeviriyoruz.
            # orient="records": Her satırı bir sözlük olarak listeler.
            out[sym] = df.to_dict("records")
            
        except Exception as e:
            # Herhangi bir sembol için hata olursa, hata mesajını kaydediyoruz.
            out[sym] = {"error": str(e)}

    return out

if __name__ == "__main__":
    # İzlenecek hisse senetleri listesi
    syms = ["AXP"]

    # Verileri çekme fonksiyonunu çağırıyoruz
    data = fetch_stock_data(syms)

    # Sonucu JSON formatında ekrana yazdırıyoruz (stdout).
    # default=str: Tarih gibi özel nesneleri string'e çevirmek için kullanılır.
    print(json.dumps(data, default=str, indent=2))
