import os
from analytics.engine import FinancialEngine
from analytics.models import RiskScorer, ReportGenerator


def main():
    csv_path = os.path.join("data", "portfolio_data.csv")
    output_dir = "reports"

    print("=" * 60)
    print("СИСТЕМА АВТОМАТИЗИРОВАННОГО СКОРИНГА «V-G-L-S Capital» v2.0")
    print("=" * 60)

    try:
        # Инициализация и расчеты
        engine = FinancialEngine(csv_path)
        totals = engine.extract_totals()
        adjusted_assets = engine.get_haircut_assets()

        # Оценка рисков ИИ-модулем
        metrics = RiskScorer.evaluate(totals, adjusted_assets)
        recommendations = ReportGenerator.build_recommendations(metrics, engine.df)

        # Генерация медиа-отчетов
        ReportGenerator.generate_plots(engine.df, totals, output_dir)

        # Вывод консольного дашборда
        print(f"[*] СТАТУС ПОРТФЕЛЯ           : {metrics['status']} ({metrics['color'].upper()})")
        print(f"[*] НОМИНАЛЬНЫЕ АКТИВЫ         : {totals['assets']:,.2f}")
        print(f"[*] ЧИСТЫЕ АКТИВЫ (С HAIR-CUT) : {adjusted_assets:,.2f}")
        print(f"[*] ОБЩИЙ ДОЛГ                 : {totals['debts']:,.2f}")
        print(f"[*] КОЭФФИЦИЕНТ ОБЕСПЕЧЕНИЯ   : {metrics['overcollateral_ratio']:.2f}x (Цель: > 1.5x)")
        print(f"[*] КОЭФФИЦИЕНТ DTI            : {metrics['dti']:.2%}")
        print("-" * 60)
        print("СТРАТЕГИЧЕСКИЕ ДИРЕКТИВЫ ИИ:")
        for r in recommendations:
            print(r)
        print("=" * 60)
        print(f"[Успешно] Графики и метрики сохранены в директорию '{output_dir}/'")

    except Exception as e:
        print(f"[Критический сбой архитектуры]: {e}")


if __name__ == "__main__":
    main()