import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import time
from decimal import Decimal, ROUND_DOWN


class NDSCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор НДС")
        self.root.geometry("800x600")
        self.setup_ui()

    def setup_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)

        self.setup_calculator_tab(notebook)
        self.setup_testing_tab(notebook)

    def setup_calculator_tab(self, notebook):
        calc_frame = ttk.Frame(notebook)
        notebook.add(calc_frame, text="Калькулятор")

        title_label = ttk.Label(calc_frame, text="Калькулятор цен с НДС", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)

        input_frame = ttk.Frame(calc_frame)
        input_frame.pack(pady=10, fill='x', padx=20)

        ttk.Label(input_frame, text="Входная цена с НДС:", font=("Arial", 10)).grid(row=0, column=0, sticky='w', pady=5,
                                                                                    padx=5)
        self.price_entry = ttk.Entry(input_frame, width=15, font=("Arial", 10))
        self.price_entry.grid(row=0, column=1, sticky='w', pady=5, padx=5)
        self.price_entry.insert(0, "1.81")

        ttk.Label(input_frame, text="Процент НДС (0-99):", font=("Arial", 10)).grid(row=0, column=2, sticky='w', pady=5,
                                                                                    padx=5)
        self.nds_entry = ttk.Entry(input_frame, width=10, font=("Arial", 10))
        self.nds_entry.grid(row=0, column=3, sticky='w', pady=5, padx=5)
        self.nds_entry.insert(0, "20")

        button_frame = ttk.Frame(calc_frame)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Рассчитать", command=self.calculate).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Очистить", command=self.clear_results).pack(side='left', padx=5)

        results_frame = ttk.LabelFrame(calc_frame, text="Результаты", padding="10")
        results_frame.pack(pady=10, fill='both', expand=True, padx=20)

        columns = ('algorithm', 'price_with_nds', 'price_without_nds', 'difference', 'time')
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=8)

        self.results_tree.heading('algorithm', text='Алгоритм')
        self.results_tree.heading('price_with_nds', text='Цена с НДС')
        self.results_tree.heading('price_without_nds', text='Цена без НДС')
        self.results_tree.heading('difference', text='Разница')
        self.results_tree.heading('time', text='Время (мс)')

        self.results_tree.column('algorithm', width=200)
        self.results_tree.column('price_with_nds', width=100)
        self.results_tree.column('price_without_nds', width=120)
        self.results_tree.column('difference', width=100)
        self.results_tree.column('time', width=80)

        self.results_tree.pack(fill='both', expand=True)

        scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.results_tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.results_tree.configure(yscrollcommand=scrollbar.set)

    def setup_testing_tab(self, notebook):
        test_frame = ttk.Frame(notebook)
        notebook.add(test_frame, text="Тестирование")

        title_label = ttk.Label(test_frame, text="Тестирование алгоритмов", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)

        test_cases_frame = ttk.LabelFrame(test_frame, text="Тестовые случаи", padding="10")
        test_cases_frame.pack(pady=10, fill='x', padx=20)

        test_cases = [
            ("1.81, 20% → (1.81, 1.51)", 1.81, 20, (1.81, 1.51)),
            ("1.81, 18% → (1.81, 1.54)", 1.81, 18, (1.81, 1.54)),
            ("100.00, 20% → (100.00, 83.34)", 100.00, 20, (100.00, 83.34)),
            ("50.25, 10% → (50.25, 45.69)", 50.25, 10, (50.25, 45.69)),
            ("0.99, 20% → (0.99, 0.83)", 0.99, 20, (0.99, 0.83)),
        ]

        for i, (desc, price, nds, expected) in enumerate(test_cases):
            case_frame = ttk.Frame(test_cases_frame)
            case_frame.pack(fill='x', pady=2)

            ttk.Label(case_frame, text=desc, width=40).pack(side='left')
            ttk.Button(case_frame, text="Запустить тест",
                       command=lambda p=price, n=nds, e=expected: self.run_single_test(p, n, e)).pack(side='left',
                                                                                                      padx=5)

        mass_test_frame = ttk.Frame(test_frame)
        mass_test_frame.pack(pady=10)

        ttk.Button(mass_test_frame, text="Запустить все тесты", command=self.run_all_tests).pack(side='left', padx=5)
        ttk.Button(mass_test_frame, text="Тест граничных случаев", command=self.run_edge_cases).pack(side='left',
                                                                                                     padx=5)

        self.test_output = scrolledtext.ScrolledText(test_frame, height=15, width=80)
        self.test_output.pack(pady=10, fill='both', expand=True, padx=20)

    def truncate_price(self, value):
        return value.quantize(Decimal('0.01'), rounding=ROUND_DOWN)

    def calculate_full(self, input_price, nds_percent):
        input_dec = Decimal(str(input_price))
        k = Decimal('1') + Decimal(str(nds_percent)) / Decimal('100')

        max_cents = int(input_dec * 100)

        best_with_nds = Decimal('0')
        best_without_nds = Decimal('0')
        min_diff = Decimal('Infinity')

        for cents in range(1, max_cents + 1):
            price_without_nds = Decimal(cents) / Decimal('100')
            calculated_with_nds = price_without_nds * k
            calculated_truncated = self.truncate_price(calculated_with_nds)
            diff = abs(calculated_truncated - input_dec)

            if diff < min_diff:
                min_diff = diff
                best_with_nds = calculated_truncated
                best_without_nds = price_without_nds

        return float(best_with_nds), float(best_without_nds)

    def calculate_optimized(self, input_price, nds_percent):
        input_dec = Decimal(str(input_price))
        k = Decimal('1') + Decimal(str(nds_percent)) / Decimal('100')

        ideal_without_nds = input_dec / k
        ideal_cents = int((ideal_without_nds * 100).to_integral_value(rounding=ROUND_DOWN))

        best_with_nds = Decimal('0')
        best_without_nds = Decimal('0')
        min_diff = Decimal('Infinity')

        search_range = 200
        start = max(1, ideal_cents - search_range)
        end = min(int(input_dec * 100), ideal_cents + search_range)

        for cents in range(start, end + 1):
            price_without_nds = Decimal(cents) / Decimal('100')
            calculated_with_nds = price_without_nds * k
            calculated_truncated = self.truncate_price(calculated_with_nds)
            diff = abs(calculated_truncated - input_dec)

            if diff < min_diff:
                min_diff = diff
                best_with_nds = calculated_truncated
                best_without_nds = price_without_nds

        return float(best_with_nds), float(best_without_nds)

    def calculate_fast(self, input_price, nds_percent):
        input_dec = Decimal(str(input_price))
        k = Decimal('1') + Decimal(str(nds_percent)) / Decimal('100')

        ideal_without_nds = input_dec / k
        ideal_cents = int((ideal_without_nds * 100).to_integral_value(rounding=ROUND_DOWN))

        best_with_nds = Decimal('0')
        best_without_nds = Decimal('0')
        min_diff = Decimal('Infinity')

        for offset in range(-50, 51):
            cents = ideal_cents + offset
            if cents <= 0:
                continue

            price_without_nds = Decimal(cents) / Decimal('100')
            calculated_with_nds = price_without_nds * k
            calculated_truncated = self.truncate_price(calculated_with_nds)
            diff = abs(calculated_truncated - input_dec)

            if diff < min_diff:
                min_diff = diff
                best_with_nds = calculated_truncated
                best_without_nds = price_without_nds

        return float(best_with_nds), float(best_without_nds)

    def calculate(self):
        try:
            price = float(self.price_entry.get().replace(',', '.'))
            nds = int(self.nds_entry.get())

            if price <= 0:
                messagebox.showerror("Ошибка", "Цена должна быть положительной")
                return

            if not 0 <= nds <= 99:
                messagebox.showerror("Ошибка", "НДС должен быть от 0 до 99%")
                return

            for item in self.results_tree.get_children():
                self.results_tree.delete(item)

            algorithms = [
                ("Полный перебор", self.calculate_full),
                ("Оптимизированный", self.calculate_optimized),
                ("Быстрый поиск", self.calculate_fast)
            ]

            for alg_name, alg_func in algorithms:
                start_time = time.perf_counter()
                result_with_nds, result_without_nds = alg_func(price, nds)
                end_time = time.perf_counter()

                calculation_time = (end_time - start_time) * 1000
                difference = abs(result_with_nds - price)

                self.results_tree.insert('', 'end', values=(
                    alg_name,
                    f"{result_with_nds:.2f}",
                    f"{result_without_nds:.2f}",
                    f"{difference:.6f}",
                    f"{calculation_time:.3f}"
                ))

        except ValueError:
            messagebox.showerror("Ошибка", "Проверьте правильность введенных данных")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")

    def clear_results(self):
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.price_entry.delete(0, tk.END)
        self.nds_entry.delete(0, tk.END)
        self.price_entry.insert(0, "1.81")
        self.nds_entry.insert(0, "20")
        self.test_output.delete(1.0, tk.END)

    def run_single_test(self, price, nds, expected):
        self.test_output.insert(tk.END, f"\n=== Тест: цена={price}, НДС={nds}% ===\n")
        self.test_output.insert(tk.END, f"Ожидается: {expected[0]:.2f}, {expected[1]:.2f}\n")

        all_passed = True
        algorithms = [
            ("Полный перебор", self.calculate_full),
            ("Оптимизированный", self.calculate_optimized),
            ("Быстрый поиск", self.calculate_fast)
        ]

        for alg_name, alg_func in algorithms:
            try:
                result = alg_func(price, nds)
                passed = abs(result[0] - expected[0]) < 0.001 and abs(result[1] - expected[1]) < 0.001
                status = "✓ ПРОЙДЕН" if passed else "✗ НЕ ПРОЙДЕН"

                self.test_output.insert(tk.END, f"  {alg_name}: {result[0]:.2f}, {result[1]:.2f} - {status}\n")

                if not passed:
                    all_passed = False
            except Exception as e:
                self.test_output.insert(tk.END, f"  {alg_name}: ОШИБКА - {str(e)}\n")
                all_passed = False

        if all_passed:
            self.test_output.insert(tk.END, "✅ ВСЕ АЛГОРИТМЫ ПРОШЛИ ТЕСТ\n")
        else:
            self.test_output.insert(tk.END, "❌ ЕСТЬ ОШИБКИ В АЛГОРИТМАХ\n")

        self.test_output.see(tk.END)

    def run_all_tests(self):
        self.test_output.delete(1.0, tk.END)
        self.test_output.insert(tk.END, "ЗАПУСК ВСЕХ ТЕСТОВ:\n")
        self.test_output.insert(tk.END, "=" * 50 + "\n")

        test_cases = [
            (1.81, 20, (1.81, 1.51)),
            (1.81, 18, (1.81, 1.54)),
            (100.00, 20, (100.00, 83.34)),
            (50.25, 10, (50.25, 45.69)),
            (0.99, 20, (0.99, 0.83)),
        ]

        total_passed = 0
        total_tests = 0

        for price, nds, expected in test_cases:
            self.test_output.insert(tk.END, f"\nТест {total_tests + 1}: цена={price}, НДС={nds}%\n")

            try:
                result = self.calculate_full(price, nds)
                passed = abs(result[0] - expected[0]) < 0.001 and abs(result[1] - expected[1]) < 0.001

                self.test_output.insert(tk.END, f"Ожидается: {expected[0]:.2f}, {expected[1]:.2f}\n")
                self.test_output.insert(tk.END, f"Получено:  {result[0]:.2f}, {result[1]:.2f}\n")
                self.test_output.insert(tk.END, f"Статус: {'✓ ПРОЙДЕН' if passed else '✗ НЕ ПРОЙДЕН'}\n")

                if passed:
                    total_passed += 1
                total_tests += 1

            except Exception as e:
                self.test_output.insert(tk.END, f"ОШИБКА: {str(e)}\n")
                total_tests += 1

        self.test_output.insert(tk.END, f"\n" + "=" * 50 + "\n")
        self.test_output.insert(tk.END, f"📊 ИТОГ: {total_passed}/{total_tests} тестов пройдено\n")

        if total_passed == total_tests:
            self.test_output.insert(tk.END, "🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!\n")
        else:
            self.test_output.insert(tk.END, "❌ ЕСТЬ НЕПРОЙДЕННЫЕ ТЕСТЫ\n")

        self.test_output.see(tk.END)

    def run_edge_cases(self):
        self.test_output.delete(1.0, tk.END)
        self.test_output.insert(tk.END, "ТЕСТИРОВАНИЕ ГРАНИЧНЫХ СЛУЧАЕВ:\n")
        self.test_output.insert(tk.END, "=" * 50 + "\n")

        edge_cases = [
            (0.01, 20, "Минимальная цена"),
            (999.99, 20, "Большая цена"),
            (1.00, 0, "НДС 0%"),
            (1.00, 99, "Максимальный НДС"),
            (1.23, 10, "Обычный случай"),
        ]

        for price, nds, description in edge_cases:
            self.test_output.insert(tk.END, f"\n{description}: цена={price}, НДС={nds}%\n")

            try:
                result = self.calculate_full(price, nds)
                diff = abs(result[0] - price)

                self.test_output.insert(tk.END,
                                        f"  Результат: {result[0]:.2f}, {result[1]:.2f} (разница: {diff:.6f})\n")

            except Exception as e:
                self.test_output.insert(tk.END, f"  ОШИБКА: {str(e)}\n")

        self.test_output.see(tk.END)


def main():
    root = tk.Tk()
    app = NDSCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
