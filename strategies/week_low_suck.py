from .base_strategy import BaseStrategy
from log.logger import logger
from utils.data_utils import get_stock_history
import pandas as pd
import numpy as np


class WeekLowSuckStrategy(BaseStrategy):
    def __init__(self):
        # 策略级私有配置：监控指定的光通信板块股票
        default_config = [
            "300308.SZ",  # 中际旭创
            "300383.SZ",  # 新易盛
            "300394.SZ",  # 天孚通信
            "600487.SH",  # 亨通光电
            "688004.SH",  # 澜起科技
            "601869.SH"   # 长飞光纤
        ]
        super().__init__("week_low_suck", default_pool_config=default_config)

    def calculate_m20(self, df):
        """计算20日移动平均线"""
        if len(df) < 20:
            return None
        df['M20'] = df['close'].rolling(window=20).mean()
        return df

    def run(self):
        logger.info(f"Running WeekLowSuckStrategy on pool: {self.stock_pool}")
        
        # 股票中文名称映射
        stock_names = {
            "300308.SZ": "中际旭创",
            "300383.SZ": "新易盛", 
            "300394.SZ": "天孚通信",
            "600487.SH": "亨通光电",
            "688004.SH": "澜起科技",
            "601869.SH": "长飞光纤"
        }
        
        alerts = []  # 存储预警信息
        
        for stock_code in self.stock_pool:
            try:
                # 获取股票历史数据
                df = get_stock_history(stock_code, period='daily', limit=30)  # 获取最近30天数据
                
                if df is None or df.empty:
                    logger.warning(f"No data available for {stock_code}")
                    continue
                
                # 计算M20指标
                df = self.calculate_m20(df)
                
                if df is None or 'M20' not in df.columns:
                    logger.warning(f"Not enough data to calculate M20 for {stock_code}")
                    continue
                
                # 获取最近5日数据
                recent_data = df.tail(5)
                
                # 获取最新收盘价
                latest_close = recent_data['close'].iloc[-1]
                latest_m20 = recent_data['M20'].iloc[-1]
                
                # 获取前一日数据用于比较
                prev_close = recent_data['close'].iloc[-2] if len(recent_data) >= 2 else latest_close
                prev_m20 = recent_data['M20'].iloc[-2] if len(recent_data) >= 2 else latest_m20
                
                # 检查是否跌破M20
                if latest_close < latest_m20 and prev_close >= prev_m20:
                    alert_msg = f"🚨 风险警告: {stock_names.get(stock_code, stock_code)} 跌破M20!\n"
                    alert_msg += f"   最新收盘价: {latest_close:.2f}\n"
                    alert_msg += f"   M20均线: {latest_m20:.2f}\n"
                    alert_msg += f"   时间: {recent_data.index[-1].strftime('%Y-%m-%d')}"
                    alerts.append(alert_msg)
                    logger.warning(alert_msg)
                
                # 输出近5日关键数据
                logger.info(f"{stock_names.get(stock_code, stock_code)} 近5日关键数据:")
                for idx, (_, row) in enumerate(recent_data.iterrows()):
                    logger.info(f"  {row.name.strftime('%m-%d')} 收盘: {row['close']:.2f}, M20: {row['M20']:.2f}" if pd.notna(row['M20']) else 
                               f"  {row.name.strftime('%m-%d')} 收盘: {row['close']:.2f}, M20: N/A")
            
            except Exception as e:
                logger.error(f"Error processing {stock_code}: {e}")
        
        # 如果有任何预警，则发送通知
        if alerts:
            alert_title = "📈 光通信板块风险预警"
            alert_text = "\n\n".join(alerts)
            self.notify(alert_title, alert_text)
        else:
            # 发送正常监控报告
            normal_title = "📊 光通信板块监控日报"
            normal_text = "今日光通信板块股票均运行正常，未出现跌破M20均线的情况。\n\n"
            normal_text += "监控标的:\n"
            for stock_code in self.stock_pool:
                stock_name = stock_names.get(stock_code, stock_code)
                normal_text += f"- {stock_name} ({stock_code})\n"
            
            self.notify(normal_title, normal_text)
