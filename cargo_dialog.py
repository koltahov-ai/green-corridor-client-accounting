import tkinter as tk
from tkinter import ttk, messagebox
from db_connection import get_connection
from datetime import date
import re

def clean_number(value):
    """
    Преобразует строку в число или возвращает None.
    Удаляет все символы, кроме цифр, точки, запятой и минуса.
    Заменяет запятую на точку.
    """
    if not value or not isinstance(value, str):
        return None
    # Удаляем всё, кроме цифр, точки, запятой и минуса
    cleaned = re.sub(r'[^\d.,-]', '', value)
    # Убираем лишние минусы (оставляем только первый)
    if cleaned.count('-') > 1:
        cleaned = cleaned.replace('-', '', cleaned.count('-') - 1)
    # Если после очистки ничего не осталось
    if not cleaned:
        return None
    # Заменяем запятую на точку
    cleaned = cleaned.replace(',', '.')
    # Если есть несколько точек, оставляем только первую
    parts = cleaned.split('.')
    if len(parts) > 2:
        cleaned = parts[0] + '.' + ''.join(parts[1:])
    try:
        return float(cleaned)
    except ValueError:
        return None

def format_currency(value):
    """Форматирует число как доллары: 1,234,567.89 $ (пробел перед знаком)"""
    if value is None:
        return ""
    return f"{value:,.2f} $"

class CargoDialog(tk.Toplevel):
    """Диалог добавления/редактирования груза"""
    def __init__(self, parent, contract_id, callback, cargo_id=None):
        super().__init__(parent)
        self.parent = parent
        self.contract_id = contract_id
        self.callback = callback
        self.cargo_id = cargo_id
        self.title('Добавление груза' if cargo_id is None else 'Редактирование груза')
        self.geometry('500x500')
        self.resizable(False, False)
        self.grab_set()

        # Поля ввода
        tk.Label(self, text="Наименование груза:*").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.entry_name = tk.Entry(self, width=30)
        self.entry_name.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self, text="Количество:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.entry_quantity = tk.Entry(self, width=30)
        self.entry_quantity.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(self, text="Единица измерения:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.entry_unit = tk.Entry(self, width=30)
        self.entry_unit.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(self, text="Вес (кг):").grid(row=3, column=0, sticky='e', padx=5, pady=5)
        self.entry_weight = tk.Entry(self, width=30)
        self.entry_weight.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(self, text="Объём (м³):").grid(row=4, column=0, sticky='e', padx=5, pady=5)
        self.entry_volume = tk.Entry(self, width=30)
        self.entry_volume.grid(row=4, column=1, padx=5, pady=5)

        tk.Label(self, text="Таможенная стоимость (USD):").grid(row=5, column=0, sticky='e', padx=5, pady=5)
        self.entry_value = tk.Entry(self, width=30)
        self.entry_value.grid(row=5, column=1, padx=5, pady=5)

        tk.Label(self, text="Статус:").grid(row=6, column=0, sticky='e', padx=5, pady=5)
        self.combo_status = ttk.Combobox(self, values=['Ожидание', 'В пути', 'На таможне', 'Оформлен', 'Выдан', 'Проблемы'], width=27)
        self.combo_status.grid(row=6, column=1, padx=5, pady=5)

        tk.Label(self, text="Дата прибытия (ГГГГ-ММ-ДД):").grid(row=7, column=0, sticky='e', padx=5, pady=5)
        self.entry_arrival = tk.Entry(self, width=30)
        self.entry_arrival.grid(row=7, column=1, padx=5, pady=5)

        tk.Label(self, text="Дата выпуска (ГГГГ-ММ-ДД):").grid(row=8, column=0, sticky='e', padx=5, pady=5)
        self.entry_release = tk.Entry(self, width=30)
        self.entry_release.grid(row=8, column=1, padx=5, pady=5)

        # Кнопки
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=9, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text='Сохранить', command=self.save).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text='Отмена', command=self.destroy).pack(side=tk.LEFT, padx=5)

        if cargo_id:
            self.load_data()

    def load_data(self):
        """Загружает данные груза для редактирования"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT CargoName, Quantity, Unit, WeightKg, VolumeM3, CustomsValue, Status, ArrivalDate, ReleaseDate
                FROM Cargos WHERE CargoID = ?
            ''', self.cargo_id)
            row = cursor.fetchone()
            conn.close()
            if row:
                self.entry_name.insert(0, row[0] or '')
                self.entry_quantity.insert(0, str(row[1]) if row[1] is not None else '')
                self.entry_unit.insert(0, row[2] or '')
                self.entry_weight.insert(0, str(row[3]) if row[3] is not None else '')
                self.entry_volume.insert(0, str(row[4]) if row[4] is not None else '')
                self.entry_value.insert(0, str(row[5]) if row[5] is not None else '')
                self.combo_status.set(row[6] or '')
                self.entry_arrival.insert(0, row[7].strftime('%Y-%m-%d') if row[7] else '')
                self.entry_release.insert(0, row[8].strftime('%Y-%m-%d') if row[8] else '')
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось загрузить данные: {e}')
            self.destroy()

    def save(self):
        """Сохраняет груз в БД"""
        name = self.entry_name.get().strip()
        if not name:
            messagebox.showwarning('Предупреждение', 'Наименование груза обязательно!')
            return

        # Очистка числовых полей
        quantity_val = clean_number(self.entry_quantity.get())
        weight_val = clean_number(self.entry_weight.get())
        volume_val = clean_number(self.entry_volume.get())
        value_val = clean_number(self.entry_value.get())

        # Проверка корректности ввода
        if self.entry_quantity.get().strip() and quantity_val is None:
            messagebox.showwarning('Предупреждение', 'Количество должно быть числом')
            return
        if self.entry_weight.get().strip() and weight_val is None:
            messagebox.showwarning('Предупреждение', 'Вес должен быть числом')
            return
        if self.entry_volume.get().strip() and volume_val is None:
            messagebox.showwarning('Предупреждение', 'Объём должен быть числом')
            return
        if self.entry_value.get().strip() and value_val is None:
            messagebox.showwarning('Предупреждение', 'Таможенная стоимость должна быть числом')
            return

        unit = self.entry_unit.get().strip()
        status = self.combo_status.get().strip()
        arrival = self.entry_arrival.get().strip()
        release = self.entry_release.get().strip()

        try:
            conn = get_connection()
            cursor = conn.cursor()
            if self.cargo_id is None:
                cursor.execute('''
                    INSERT INTO Cargos (ContractID, CargoName, Quantity, Unit, WeightKg, VolumeM3, CustomsValue, Status, ArrivalDate, ReleaseDate)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', self.contract_id, name, quantity_val, unit or None, weight_val, volume_val, value_val, status or None, arrival or None, release or None)
            else:
                cursor.execute('''
                    UPDATE Cargos
                    SET CargoName=?, Quantity=?, Unit=?, WeightKg=?, VolumeM3=?, CustomsValue=?, Status=?, ArrivalDate=?, ReleaseDate=?
                    WHERE CargoID = ?
                ''', name, quantity_val, unit or None, weight_val, volume_val, value_val, status or None, arrival or None, release or None, self.cargo_id)
            conn.commit()
            conn.close()
            self.callback()
            self.destroy()
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось сохранить груз: {e}')


class CargoListWindow(tk.Toplevel):
    """Окно со списком грузов по выбранному договору"""
    def __init__(self, parent, contract_id, contract_number):
        super().__init__(parent)
        self.parent = parent
        self.contract_id = contract_id
        self.contract_number = contract_number
        self.title(f'Грузы по договору №{contract_number}')
        self.geometry('950x500')

        # Панель инструментов
        toolbar = tk.Frame(self)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        tk.Button(toolbar, text='Добавить груз', command=self.add_cargo).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Редактировать', command=self.edit_cargo).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Удалить', command=self.delete_cargo).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Обновить', command=self.load_cargos).pack(side=tk.LEFT, padx=2)

        # Таблица грузов
        columns = ('ID', 'Наименование', 'Количество', 'Ед.изм', 'Вес(кг)', 'Объём(м³)', 'Стоимость (USD)', 'Статус', 'Дата приб.', 'Дата вып.')
        self.tree = ttk.Treeview(self, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=95)  # немного увеличил ширину для столбца с валютой
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(self.tree, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_cargos()

    def load_cargos(self):
        """Загружает список грузов из БД"""
        for row in self.tree.get_children():
            self.tree.delete(row)

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT CargoID, CargoName, Quantity, Unit, WeightKg, VolumeM3, CustomsValue, Status, ArrivalDate, ReleaseDate
                FROM Cargos WHERE ContractID = ?
                ORDER BY CargoID
            ''', self.contract_id)
            rows = cursor.fetchall()
            for row in rows:
                # Преобразуем даты в строки
                arrival = row[8].strftime('%Y-%m-%d') if row[8] else ''
                release = row[9].strftime('%Y-%m-%d') if row[9] else ''
                # Форматируем стоимость с валютой
                customs_value = format_currency(row[6])
                self.tree.insert('', tk.END, values=(
                    row[0], row[1], row[2], row[3] or '',
                    row[4], row[5], customs_value, row[7] or '',
                    arrival, release
                ))
            conn.close()
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось загрузить грузы: {e}')

    def add_cargo(self):
        CargoDialog(self, self.contract_id, self.load_cargos)

    def edit_cargo(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Предупреждение', 'Выберите груз для редактирования')
            return
        item = self.tree.item(selected[0])
        cargo_id = item['values'][0]
        CargoDialog(self, self.contract_id, self.load_cargos, cargo_id)

    def delete_cargo(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Предупреждение', 'Выберите груз для удаления')
            return
        if messagebox.askyesno('Подтверждение', 'Удалить выбранный груз?'):
            item = self.tree.item(selected[0])
            cargo_id = item['values'][0]
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute('DELETE FROM Cargos WHERE CargoID = ?', (cargo_id,))
                conn.commit()
                conn.close()
                self.load_cargos()
            except Exception as e:
                messagebox.showerror('Ошибка', f'Не удалось удалить груз: {e}')