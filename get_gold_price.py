#!/usr/bin/env python3
"""
国际黄金价格查询器
使用akshare库获取黄金价格信息
"""
import akshare as ak
from log.logger import logger
from datetime import datetime

def get_gold_price():
    """
    获取黄金价格信息
    """
    try:
        print("🔍 正在查询国际黄金价格...")
        
        # 获取上海黄金交易所数据作为参考
        gold_shfe = ak.futures_spot_price_sse("au0")
        print(" Shanghai Gold Exchange (SGE) Data:")
        print("=========================================")
        if not gold_shfe.empty:
            print(gold_shfe.head())
        
        # 获取现货黄金价格
        spot_gold = ak.spot_gold()
        print("\n Spot Gold Prices (London Fixing):")
        print("=====================================")
        if not spot_gold.empty:
            print(spot_gold.tail())  # 显示最近几天的数据
        
        # 获取COMEX黄金期货数据
        print("\n COMEX Gold Futures Data:")
        print("===========================")
        
        # 获取黄金期货主力合约
        futures_df = ak.futures_main_sina(symbol="HG")
        if not futures_df.empty:
            print(f"Latest COMEX Gold Price: {futures_df.iloc[-1]['close']}")
            print(f"Change: {futures_df.iloc[-1]['change']}")
            print(f"Date: {futures_df.index[-1] if hasattr(futures_df, 'index') else 'N/A'}")
        else:
            print("Could not retrieve COMEX data via akshare")
        
        # 尝试获取贵金属现货价格
        precious_metal = ak.spot_goods(symbol="黄金", indicator="伦敦黄金")
        if not precious_metal.empty:
            print(f"\nLondon Gold Spot Price: {precious_metal.iloc[-1]['价值']} USD/oz")
        
        return True
        
    except Exception as e:
        logger.error(f"获取黄金价格时发生错误: {e}")
        print(f"❌ 获取实时黄金价格失败: {e}")
        
        # 提供一些获取黄金价格的替代方法
        print("\n💡 您可以尝试以下方法获取实时黄金价格:")
        print("   1. 访问 Yahoo Finance: https://finance.yahoo.com/quote/GC=F")
        print("   2. 访问 Investing.com: https://www.investing.com/commodities/gold")
        print("   3. 访问 TradingView: https://www.tradingview.com/symbols/COMEX-GCM2024/")
        print("   4. 配置付费API如Alpha Vantage, Refinitiv等")
        
        return False

def main():
    print("💰 国际黄金COMEX合约价格查询")
    print("="*50)
    
    success = get_gold_price()
    
    if not success:
        print("\n⚠️  请注意: 当前配置可能无法获取实时COMEX黄金期货价格")
        print("   这可能是由于API访问限制或网络连接问题导致的")

if __name__ == "__main__":
    main()