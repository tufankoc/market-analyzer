import json
import sys
import argparse
import statistics
from datetime import datetime

# Diğer dosyalardaki fonksiyonları import ediyoruz.
try:
    from fetch_stock_data import fetch_stock_data
    from fetch_tradingview_ta import fetch_analysis
    from fetch_yfinance_fundamentals import fetch_fundamentals
except ImportError as e:
    print(json.dumps({"error": f"Modül import hatası: {str(e)}. Dosyaların aynı dizinde olduğundan emin olun."}))
    sys.exit(1)

def analyze_history(history_list):
    """Geçmiş verileri istatistiksel olarak analiz eder."""
    if not history_list or not isinstance(history_list, list):
        return None

    closes = [item['close'] for item in history_list if 'close' in item]
    if not closes:
        return None
    
    start_price = closes[0]
    end_price = closes[-1]
    change_pct = ((end_price - start_price) / start_price) * 100
    
    avg_price = statistics.mean(closes)
    try:
        std_dev = statistics.stdev(closes)
    except:
        std_dev = 0
    
    min_price = min(closes)
    max_price = max(closes)
    
    return {
        "avg_price": avg_price,
        "std_dev": std_dev,
        "min_price": min_price,
        "max_price": max_price,
        "change_pct": change_pct,
        "start_price": start_price,
        "end_price": end_price,
        "period_len": len(closes)
    }

def interpret_technicals(tech_data):
    """Teknik analiz verilerini yorumlar."""
    if "error" in tech_data:
        return "Teknik analiz verisi alınamadı."
        
    summary = tech_data.get("summary", {})
    signal = summary.get("RECOMMENDATION", "NÖTR")
    
    rsi = tech_data.get("all_indicators", {}).get("RSI", None)
    
    interpretation = f"Teknik göstergeler genel olarak **{signal}** sinyali veriyor."
    
    if rsi:
        interpretation += f" RSI değeri **{rsi:.2f}** seviyesinde."
        if rsi > 70:
            interpretation += " Bu değer hissenin aşırı alım bölgesinde olabileceğine işaret eder (Düzeltme riski)."
        elif rsi < 30:
            interpretation += " Bu değer hissenin aşırı satım bölgesinde olabileceğine işaret eder (Tepki yükselişi ihtimali)."
        else:
            interpretation += " RSI nötr bölgede seyrediyor."
            
    return interpretation

def interpret_fundamentals(fund_data):
    """Temel analiz verilerini yorumlar."""
    if "error" in fund_data:
        return "Temel analiz verisi alınamadı."
        
    fk = fund_data.get("degerleme", {}).get("fk")
    pddd = fund_data.get("degerleme", {}).get("pddd")
    roe = fund_data.get("karlilik", {}).get("roe")
    
    comments = []
    
    if fk:
        comments.append(f"F/K Oranı **{fk:.2f}**.")
        if fk < 5:
            comments.append("Düşük bir F/K oranı, hissenin ucuz kalmış olabileceğini veya beklentilerin düşük olduğunu gösterebilir.")
        elif fk > 20:
            comments.append("Yüksek bir F/K oranı, yatırımcıların yüksek büyüme beklediğini veya hissenin primli fiyatlandığını gösterebilir.")
            
    if pddd:
        comments.append(f"PD/DD Oranı **{pddd:.2f}**.")
        
    if roe:
        comments.append(f"Özsermaye Karlılığı (ROE) **%{roe*100:.1f}**.")
        
    return " ".join(comments)

def generate_report(symbol):
    """
    Kapsamlı finansal rapor ve yorumlama oluşturur.
    """
    report = {
        "meta": {
            "symbol": symbol,
            "generated_at": datetime.now().isoformat(),
        },
        "data": {},
        "analysis": {}
    }

    # --- Veri Çekme Aşamaları ---
    
    # 1. OpenBB Geçmiş Veri
    openbb_symbol = symbol
    if ":" in openbb_symbol: openbb_symbol = openbb_symbol.split(":")[-1]
    
    # BIST hissesi varsayımı ile .IS kontrolü (fetch_stock_data yfinance kullandığı için)
    # Eğer sembol 'THYAO' ise ve kullanıcı BIST kastettiyse 'THYAO.IS' olmalı.
    # Ancak global hisse (AAPL) ise 'AAPL' kalmalı.
    # Basit bir mantık: 'BIST:' ile başlıyorsa .IS ekle, yoksa karışma.
    if symbol.startswith("BIST:"):
        fetch_sym = symbol.split(":")[-1] + ".IS"
    else:
        fetch_sym = symbol

    try:
        hist_data_raw = fetch_stock_data([fetch_sym])
        hist_data = hist_data_raw.get(fetch_sym, [])
        report["data"]["historical_prices"] = hist_data
    except Exception as e:
        report["data"]["historical_prices"] = {"error": str(e)}

    # 2. TradingView Teknik
    tv_symbol = symbol
    if not tv_symbol.startswith("BIST:") and not tv_symbol.endswith(".IS"):
        tv_symbol = "BIST:" + tv_symbol
    elif tv_symbol.endswith(".IS"):
        tv_symbol = "BIST:" + tv_symbol.replace(".IS", "")
        
    try:
        report["data"]["technical_analysis"] = fetch_analysis(tv_symbol)
    except Exception as e:
        report["data"]["technical_analysis"] = {"error": str(e)}

    # 3. Yahoo Fundamentals
    yf_symbol = symbol # fetch_fundamentals zaten BIST varsayımıyla .IS ekliyor veya parse ediyor
    try:
        report["data"]["fundamentals"] = fetch_fundamentals(yf_symbol)
    except Exception as e:
        report["data"]["fundamentals"] = {"error": str(e)}


    # --- Analiz ve Yorumlama ---
    
    # İstatistiksel Analiz
    history_stats = analyze_history(report["data"].get("historical_prices"))
    report["analysis"]["statistics"] = history_stats
    
    # Yorumlar
    tech_comment = interpret_technicals(report["data"].get("technical_analysis", {}))
    fund_comment = interpret_fundamentals(report["data"].get("fundamentals", {}))
    
    history_comment = ""
    if history_stats:
        direction = "yükseliş" if history_stats["change_pct"] > 0 else "düşüş"
        history_comment = (
            f"Hisse son {history_stats['period_len']} günlük periyotta %{abs(history_stats['change_pct']):.2f} {direction} kaydetti. "
            f"Bu süreçte ortalama fiyat {history_stats['avg_price']:.2f} TL olurken, "
            f"fiyatlar {history_stats['min_price']:.2f} TL ile {history_stats['max_price']:.2f} TL arasında dalgalandı."
        )

    # İnsan Okunabilir Rapor Metni
    human_readable_report = [
        f"=== {symbol} DETAYLI FİNANSAL RAPORU ===",
        f"Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "--- 1. FİYAT PERFORMANSI VE İSTATİSTİKLER ---",
        history_comment if history_comment else "Geçmiş veri analizi yapılamadı.",
        f"Volatilite (Std Sapma): {history_stats['std_dev']:.2f}" if history_stats else "",
        "",
        "--- 2. TEKNİK ANALİZ GÖRÜNÜMÜ ---",
        tech_comment,
        "",
        "--- 3. TEMEL ANALİZ VE DEĞERLEME ---",
        fund_comment,
        "",
        "=========================================="
    ]
    
    report["human_readable_report"] = "\n".join(human_readable_report)
    
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('symbol', help='Hisse sembolü (Örn: BIST:THYAO)')
    args = parser.parse_args()
    
    analyses = generate_report(args.symbol)
    
    # JSON çıktısı yerine önce raporu ekrana basalım, sonra JSON'u da data olarak verebiliriz.
    # Kullanıcı "yorumlasın" dediği için metin öncelikli.
    print(analyses["human_readable_report"])
    # Not: Eğer programatik kullanım için JSON isteniyorsa stdout'a sadece JSON basılmalı.
    # Kullanıcı "bana çıktıyı ... yorumlasın" dediği için stdout'a metin basmak mantıklı.
    # Ama projenin diğer kısımları JSON bekliyorsa bu sorun olabilir.
    # Kullanıcı isteğine göre: "anlamlı hale getir... yorumlasın".
    # Hem JSON hem metin analizi isteyen bir yapı kurdum. 
    # JSON structure içinde 'human_readable_report' alanı var.
    # Terminalden çalıştırınca okunur raporu basayım.
