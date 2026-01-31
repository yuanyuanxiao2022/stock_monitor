#!/usr/bin/env python3
"""
独立的黄金价格阈值监控脚本
当黄金价格跌破4000美元/盎司时发送通知
"""
import yfinance as yf
from log.logger import logger
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.abspath('.'))
from message.sender import sender

def check_gold_price_threshold(threshold=4000):
    """
    检查黄金价格是否低于指定阈值
    """
    try:
        print("🔍 正在检查黄金价格是否跌破阈值...")
        
        # 获取黄金期货价格 (COMEX Gold Futures)
        gold = yf.Ticker("GC=F")
        hist = gold.history(period="1d")
        
        if not hist.empty:
            current_price = hist.iloc[-1]['Close']
            print(f"💰 当前黄金价格: ${current_price:.2f}/盎司")
            print(f"📊 阈值设定: ${threshold:.2f}/盎司")
            
            if current_price < threshold:
                alert_msg = f"🚨 重大预警：黄金价格跌破重要支撑！\n\n"
                alert_msg += f"📈 COMEX黄金期货(GC=F)价格已跌破${threshold:,.0f}重要支撑位\n"
                alert_msg += f"💰 当前价格: ${current_price:.2f}/盎司\n"
                alert_msg += f"⏰ 时间: {hist.index[-1].strftime('%Y-%m-%d %H:%M:%S')}\n"
                alert_msg += f"📊 今日波动: ${hist.iloc[-1]['Low']:.2f} - ${hist.iloc[-1]['High']:.2f}\n"
                alert_msg += f"📈 涨跌: {(current_price - hist.iloc[-1]['Open']):+.2f} ({((current_price - hist.iloc[-1]['Open'])/hist.iloc[-1]['Open']*100):+.2f}%)"
                
                print(f"🚨 警报触发：黄金价格已跌破${threshold}阈值！")
                
                # 发送飞书通知
                title = f"🚨 黄金价格跌破${threshold:,.0f}重要支撑位"
                sender.send_markdown(title, alert_msg)
                
                logger.warning(f"Gold price ${current_price:.2f} is below ${threshold} threshold!")
                return True
            else:
                print(f"✅ 安全：黄金价格${current_price:.2f}高于${threshold}阈值")
                return False
        else:
            print("❌ 无法获取黄金价格数据")
            return False
            
    except Exception as e:
        logger.error(f"检查黄金价格时发生错误: {e}")
        print(f"❌ 检查黄金价格时发生错误: {e}")
        return False

def main():
    print("💰 黄金价格阈值监控系统")
    print("="*50)
    
    # 设定阈值为4000
    threshold = 4000
    
    result = check_gold_price_threshold(threshold)
    
    if result:
        print(f"\n🚨 已发送价格跌破${threshold}的警报到飞书")
    else:
        print(f"\n✅ 黄金价格仍高于${threshold}阈值，无需警报")
    
    print("\n💡 提示：此脚本现在已集成到monitor_a策略中")
    print("   monitor_a策略将在每天10:00自动运行此检查")

if __name__ == "__main__":
    main()