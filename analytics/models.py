import os
import matplotlib.pyplot as plt
import pandas as pd


class RiskScorer:
    @staticmethod
    def evaluate(totals: dict, adjusted_assets: float) -> dict:
        """Расчет метрик риска и коэффициента покрытия."""
        monthly_balance = totals["income"] - totals["expense"]

        # Годовой доход для DTI
        annual_income = totals["income"] * 12
        dti = totals["debts"] / annual_income if annual_income > 0 else float('inf')

        # Коэффициент покрытия долга реальными дисконтированными активами (Overcollateralization)
        overcollateral_ratio = adjusted_assets / totals["debts"] if totals["debts"] > 0 else float('inf')

        # Матрица принятия решений (Rule-based ИИ)
        if dti > 0.45 or overcollateral_ratio < 1.5 or monthly_balance < 0:
            status = "HIGH RISK"
            color = "red"
        elif dti > 0.25 or overcollateral_ratio < 2.0:
            status = "MEDIUM RISK"
            color = "yellow"
        else:
            status = "LOW RISK"
            color = "green"

        return {
            "dti": dti,
            "monthly_balance": monthly_balance,
            "overcollateral_ratio": overcollateral_ratio,
            "status": status,
            "color": color
        }


class ReportGenerator:
    @staticmethod
    def generate_plots(df: pd.DataFrame, totals: dict, output_dir: str):
        """Профессиональная визуализация данных."""
        os.makedirs(output_dir, exist_ok=True)

        # Установка стилей для чистых графиков
        plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

        # График распределения активов фонда
        assets_df = df[df['Category'] == 'Asset']
        if not assets_df.empty:
            plt.figure(figsize=(7, 4))
            plt.barh(assets_df['Subcategory'], assets_df['Amount'], color='#1f77b4', edgecolor='none')
            plt.title('Структура распределения активов фонда', fontsize=12, fontweight='bold')
            plt.xlabel('Объем капитала')
            plt.ticklabel_format(style='plain', axis='x')
            plt.tight_layout()
            plt.savefig(os.path.join(output_dir, 'assets_structure.png'), dpi=300)
            plt.close()

    @staticmethod
    def build_recommendations(metrics: dict, df: pd.DataFrame) -> list:
        """Интеллектуальный конструктор бизнес-рекомендаций."""
        recs = []

        if metrics["status"] == "HIGH RISK":
            recs.append("[КРИТИЧЕСКИ] Нарушены внутренние лимиты риска фонда. Заморозить выдачу новых займов.")

        if metrics["overcollateral_ratio"] < 2.0:
            recs.append("[ЛИМИТЫ] Коэффициент сверхобеспечения фонда ниже 2.0x. Требуется дооценка пула залогов.")

        # Проверка "ошибок" рынка (ищем свободный кэш)
        cash = df[(df['Category'] == 'Asset') & (df['Subcategory'] == 'Cash & Deposits')]['Amount'].sum()
        if cash > 1000000 and metrics["status"] != "HIGH RISK":
            recs.append(
                "[АЛЬФА] Обнаружен избыток ликвидности. Рекомендуется направить кэш на мгновенный выкуп активов с дисконтом (Index Tracking).")

        if not recs:
            recs.append(
                "[СТАБИЛЬНО] Стратегия фонда работает в штатном режиме. Эффект 'пуленепробиваемости' достигнут.")

        return recs