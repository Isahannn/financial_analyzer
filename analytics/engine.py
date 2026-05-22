import os
import pandas as pd
import numpy as np


class FinancialEngine:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.df = self._load_and_validate()

    def _load_and_validate(self) -> pd.DataFrame:
        """Загрузка данных с жесткой валидацией типов и структуры."""
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"Критическая ошибка: Файл {self.filepath} отсутствует.")

        df = pd.read_csv(self.filepath)
        required_columns = {'Category', 'Subcategory', 'Amount', 'Liquidity_Class'}

        if not required_columns.issubset(df.columns):
            missing = required_columns - set(df.columns)
            raise ValueError(f"Неверная структура CSV. Отсутствуют колонки: {missing}")

        # Очистка данных: убираем пробелы, приводим к типам
        df['Category'] = df['Category'].str.strip()
        df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0.0)
        return df

    def extract_totals(self) -> dict:
        """Агрегация данных по категориям."""
        totals = self.df.groupby('Category')['Amount'].sum().to_dict()
        return {
            "assets": totals.get('Asset', 0.0),
            "debts": totals.get('Debt', 0.0),
            "income": totals.get('Income', 0.0),
            "expense": totals.get('Expense', 0.0)
        }

    def get_haircut_assets(self) -> float:
        """
        Применение дисконта (Haircut) в зависимости от класса ликвидности.
        High (Кэш) = 0% дисконт | Medium (Часы) = 20% дисконт | Low (Недвижимость) = 40% дисконт
        """
        assets_df = self.df[self.df['Category'] == 'Asset'].copy()

        # Векторизованное вычисление дисконтированной стоимости через numpy
        conditions = [
            assets_df['Liquidity_Class'] == 'High',
            assets_df['Liquidity_Class'] == 'Medium',
            assets_df['Liquidity_Class'] == 'Low'
        ]
        choices = [1.0, 0.80, 0.60]  # Множители стоимости (1 - дисконт)

        assets_df['Discount_Factor'] = np.select(conditions, choices, default=0.50)
        assets_df['Adjusted_Amount'] = assets_df['Amount'] * assets_df['Discount_Factor']

        return float(assets_df['Adjusted_Amount'].sum())