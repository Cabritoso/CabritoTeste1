import os
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.fundamentaldata import FundamentalData
from typing import Dict, Any, Optional
import httpx
from dotenv import load_dotenv

load_dotenv()

ALPHA_VANTAGE_KEY = os.environ.get("ALPHA_VANTAGE_KEY")


async def get_stock_quote(symbol: str) -> Dict[str, Any]:
    """
    Obtém cotação em tempo real de uma ação
    """
    try:
        ts = TimeSeries(key=ALPHA_VANTAGE_KEY, output_format='json')
        data, meta_data = ts.get_quote_endpoint(symbol=symbol)
        
        return {
            "symbol": data.get("01. symbol", symbol),
            "price": float(data.get("05. price", 0)),
            "change_pct": float(data.get("10. change percent", "0").replace("%", "")),
            "volume": int(data.get("06. volume", 0)),
            "last_updated": data.get("07. latest trading day", "")
        }
    except Exception as e:
        return {
            "symbol": symbol,
            "price": 0.0,
            "change_pct": 0.0,
            "volume": 0,
            "last_updated": "",
            "error": str(e)
        }


async def get_stock_fundamentals(symbol: str) -> Dict[str, Any]:
    """
    Obtém dados fundamentais de uma ação
    """
    try:
        fd = FundamentalData(key=ALPHA_VANTAGE_KEY, output_format='json')
        data, meta_data = fd.get_company_overview(symbol=symbol)
        
        return {
            "symbol": data.get("Symbol", symbol),
            "name": data.get("Name", ""),
            "market_cap": data.get("MarketCapitalization", "0"),
            "pe_ratio": data.get("PERatio", "N/A"),
            "profit_margin": data.get("ProfitMargin", "N/A"),
            "eps": data.get("EPS", "N/A"),
            "dividend_yield": data.get("DividendYield", "N/A"),
            "52_week_high": data.get("52WeekHigh", "N/A"),
            "52_week_low": data.get("52WeekLow", "N/A"),
            "description": data.get("Description", "")
        }
    except Exception as e:
        return {
            "symbol": symbol,
            "error": str(e)
        }


async def get_intraday_data(symbol: str, interval: str = "5min") -> Dict[str, Any]:
    """
    Obtém dados intraday para análise técnica
    """
    try:
        ts = TimeSeries(key=ALPHA_VANTAGE_KEY, output_format='json')
        data, meta_data = ts.get_intraday(symbol=symbol, interval=interval, outputsize='compact')
        
        # Processar dados para formato mais amigável
        processed_data = []
        for timestamp, values in list(data.items())[:50]:  # Últimos 50 pontos
            processed_data.append({
                "time": timestamp,
                "open": float(values["1. open"]),
                "high": float(values["2. high"]),
                "low": float(values["3. low"]),
                "close": float(values["4. close"]),
                "volume": int(values["5. volume"])
            })
        
        return {
            "symbol": symbol,
            "interval": interval,
            "data": processed_data
        }
    except Exception as e:
        return {
            "symbol": symbol,
            "error": str(e),
            "data": []
        }


async def search_stocks(keywords: str) -> list:
    """
    Busca ações por palavras-chave
    """
    try:
        url = f"https://www.alphavantage.co/query?function=SYMBOL_SEARCH&keywords={keywords}&apikey={ALPHA_VANTAGE_KEY}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            data = response.json()
            
            matches = data.get("bestMatches", [])
            return [
                {
                    "symbol": match.get("1. symbol"),
                    "name": match.get("2. name"),
                    "type": match.get("3. type"),
                    "region": match.get("4. region"),
                    "currency": match.get("8. currency")
                }
                for match in matches
            ]
    except Exception as e:
        return []


# Dados mockados para fallback caso a API falhe
MOCK_STOCK_DATA = {
    "AAPL": {
        "symbol": "AAPL",
        "price": 178.50,
        "change_pct": 1.25,
        "volume": 52000000,
        "last_updated": "2026-01-25"
    },
    "MSFT": {
        "symbol": "MSFT",
        "price": 380.20,
        "change_pct": -0.35,
        "volume": 23000000,
        "last_updated": "2026-01-25"
    },
    "GOOGL": {
        "symbol": "GOOGL",
        "price": 145.80,
        "change_pct": 2.10,
        "volume": 31000000,
        "last_updated": "2026-01-25"
    }
}
