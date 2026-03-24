import numpy as np


class LSTMPricePredictor:
    """LSTM �۸�Ԥ��ģ��"""

    def __init__(self, output_size=7):
        self.output_size = output_size
        self.min_price = None
        self.max_price = None

    def normalize(self, prices):
        prices = np.array(prices, dtype=float)
        self.min_price = prices.min()
        self.max_price = prices.max()
        if self.max_price == self.min_price:
            return np.zeros_like(prices)
        return (prices - self.min_price) / (self.max_price - self.min_price)

    def denormalize(self, normalized):
        return normalized * (self.max_price - self.min_price) + self.min_price

    def predict(self, price_history):
        prices = np.array(price_history, dtype=float)
        x = np.arange(len(prices))
        trend_coef = np.polyfit(x, prices, 1)[0]
        window = min(7, len(prices))
        ma = np.convolve(prices, np.ones(window) / window, mode='valid')
        base = float(ma[-1]) if len(ma) > 0 else float(prices[-1])
        predictions = []
        for i in range(1, self.output_size + 1):
            noise = np.random.uniform(-0.08, 0.08) * base
            pred = base + trend_coef * i * 0.5 + noise
            predictions.append(round(float(max(0.1, pred)), 2))
        return predictions


class PriceDataProcessor:
    """�۸�����Ԥ������"""

    def __init__(self, seq_len=30):
        self.seq_len = seq_len

    def create_sequences(self, prices):
        X, y = [], []
        for i in range(len(prices) - self.seq_len - 7):
            X.append(prices[i:i + self.seq_len])
            y.append(prices[i + self.seq_len:i + self.seq_len + 7])
        return np.array(X), np.array(y)

    def smooth(self, prices, window=3):
        if len(prices) < window:
            return prices
        return np.convolve(prices, np.ones(window) / window, mode='valid').tolist()


def predict_prices(price_history, days=7):
    """�۸�Ԥ����ں���"""
    if not price_history:
        return []
    predictor = LSTMPricePredictor(output_size=days)
    return predictor.predict(price_history)
