#!/usr/bin/env python3
"""
使用Yahoo Finance API获取国际黄金价格
"""
import yfinance as yf
from datetime import datetime
import pandas as pd

def get_gold_price():
    """
    从Yahoo Finance获取黄金COMEX合约价格
    黄金期货在Yahoo Finance上的代码通常是 GC=F
    """
    try:
        print("🔍 正在从Yahoo Finance查询国际黄金COMEX合约价格...")
        
        # 创建黄金期货对象 (COMEX Gold Futures)
        gold = yf.Ticker("GC=F")
        
        # 获取当前市场数据
        info = gold.info
        hist = gold.history(period="5d")  # 获取最近5天的数据
        
        print("\n💰 COMEX Gold Futures (GC=F) 最新数据")
        print("="*50)
        
        if not hist.empty:
            current_data = hist.iloc[-1]
            previous_data = hist.iloc[-2] if len(hist) > 1 else current_data
            
            print(f"📊 当前价格: ${current_data['Close']:.2f}")
            print(f"📈 开盘价: ${current_data['Open']:.2f}")
            print(f"📉 最高价: ${current_data['High']:.2f}")
            print(f"📈 最低价: ${current_data['Low']:.2f}")
            
            change = current_data['Close'] - previous_data['Close']
            change_pct = (change / previous_data['Close']) * 100
            
            print(f"📊 涨跌额: ${change:.2f}")
            print(f"📊 涨跌幅: {change_pct:+.2f}%")
            print(f"📆 日期: {current_data.name.strftime('%Y-%m-%d %H:%M:%S')}")
            
            print(f"\n🗓️  合约到期: {info.get('expirationDate', 'N/A')}")
            print(f"🏛️  交易所: {info.get('exchange', 'COMEX')}")
            
        else:
            print("❌ 未能获取到历史数据")
            
        print(f"\n📈 最近5个交易日数据:")
        print("="*50)
        if not hist.empty:
            for idx, (date, row) in enumerate(hist.iterrows()):
                print(f"{date.strftime('%m-%d')}  收盘: ${row['Close']:.2f}  "
                      f"涨跌: {(row['Close'] - row['Open']):+.2f}  "
                      f"高低: ${row['Low']:.2f}-${row['High']:.2f}")
        else:
            print("❌ 未能获取到历史数据")
            
        return {
            'current_price': hist.iloc[-1]['Close'] if not hist.empty else None,
            'change': change if 'change' in locals() else None,
            'change_pct': change_pct if 'change_pct' in locals() else None,
            'timestamp': datetime.now()
        }
        
    except ImportError:
        print("❌ 未安装yfinance库")
        print("💡 请运行: pip install yfinance")
        return None
    except Exception as e:
        print(f"❌ 获取黄金价格时发生错误: {e}")
        return None

def main():
    print("💰 国际黄金COMEX合约价格查询 (Yahoo Finance)")
    print("="*60)
    
    result = get_gold_price()
    
    if result:
        print(f"\n✅ 查询完成时间: {result['timestamp']}")
    else:
        print("\n❌ 查询失败")
        print("💡 提示: 如果yfinance未安装，请运行 'pip install yfinance'")

if __name__ == "__main__":
    main()