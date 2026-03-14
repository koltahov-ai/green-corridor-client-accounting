import tkinter as tk
from tkinter import ttk, messagebox
from db_connection import get_connection
from datetime import date
import re

# Импорты для вызова окон грузов и платежей (если нужны переходы)
from cargo_dialog import CargoListWindow
from payment_dialog import PaymentListWindow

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

class ContractDialog(tk.Toplevel):
    """Диалог добавления/редактирования договора"""
    def __init__(self, parent, client_id, callback, contract_id=None):
        super().__init__(parent)
        self.parent = parent
        self.client_id = client_id
        self.callback = callback
        self.contract_id = contract_id
        self.title('Добавление договора' if contract_id is None else 'Редактирование договора')
        self.geometry('500x350')
        self.resizable(False, False)
        self.grab_set()

        # Поля ввода
        tk.Label(self, text="Номер договора:*").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.entry_number = tk.Entry(self, width=30)
        self.entry_number.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self, text="Дата договора:*").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.entry_date = tk.Entry(self, width=30)
        self.entry_date.grid(row=1, column=1, padx=5, pady=5)
        self.entry_date.insert(0, date.today().strftime('%Y-%m-%d'))

        tk.Label(self, text="Дата окончания:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.entry_expiry = tk.Entry(self, width=30)
        self.entry_expiry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(self, text="Сумма договора:").grid(row=3, column=0, sticky='e', padx=5, pady=5)
        self.entry_amount = tk.Entry(self, width=30)
        self.entry_amount.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(self, text="Описание:").grid(row=4, column=0, sticky='e', padx=5, pady=5)
        self.entry_desc = tk.Entry(self, width=30)
        self.entry_desc.grid(row=4, column=1, padx=5, pady=5)

        # Кнопки
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text='Сохранить', command=self.save).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text='Отмена', command=self.destroy).pack(side=tk.LEFT, padx=5)

        if contract_id:
            self.load_data()

    def load_data(self):
        """Загружает данные договора для редактирования"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT ContractNumber, ContractDate, ExpiryDate, TotalAmount, Description
                FROM Contracts WHERE ContractID = ?
            ''', self.contract_id)
            row = cursor.fetchone()
            conn.close()
            if row:
                self.entry_number.insert(0, row[0] or '')
                self.entry_date.delete(0, tk.END)
                self.entry_date.insert(0, row[1].strftime('%Y-%m-%d') if row[1] else '')
                self.entry_expiry.insert(0, row[2].strftime('%Y-%m-%d') if row[2] else '')
                if row[3] is not None:
                    self.entry_amount.insert(0, str(row[3]))
                self.entry_desc.insert(0, row[4] or '')
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось загрузить данные: {e}')
            self.destroy()

    def save(self):
        """Сохраняет договор в БД"""
        number = self.entry_number.get().strip()
        if not number:
            messagebox.showwarning('Предупреждение', 'Номер договора обязателен!')
            return

        date_str = self.entry_date.get().strip()
        if not date_str:
            messagebox.showwarning('Предупреждение', 'Дата договора обязательна!')
            return

        expiry_str = self.entry_expiry.get().strip()
        amount_str = self.entry_amount.get().strip()
        desc = self.entry_desc.get().strip()

        # Обработка суммы
        amount_val = clean_number(amount_str)
        if amount_str and amount_val is None:
            messagebox.showwarning('Предупреждение', 'Сумма должна быть числом (можно использовать пробелы, запятые, знаки валют)')
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()
            if self.contract_id is None:
                cursor.execute('''
                    INSERT INTO Contracts (ClientID, ContractNumber, ContractDate, ExpiryDate, TotalAmount, Description)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', self.client_id, number, date_str, expiry_str or None, amount_val, desc or None)
            else:
                cursor.execute('''
                    UPDATE Contracts 
                    SET ContractNumber=?, ContractDate=?, ExpiryDate=?, TotalAmount=?, Description=?
                    WHERE ContractID = ?
                ''', number, date_str, expiry_str or None, amount_val, desc or None, self.contract_id)
            conn.commit()
            conn.close()
            self.callback()
            self.destroy()
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось сохранить: {e}')


class ContractListWindow(tk.Toplevel):
    """Окно со списком договоров выбранного клиента"""
    def __init__(self, parent, client_id, client_name):
        super().__init__(parent)
        self.parent = parent
        self.client_id = client_id
        self.client_name = client_name
        self.title(f'Договоры клиента: {client_name}')
        self.geometry('950x500')

        # Панель инструментов
        toolbar = tk.Frame(self)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        tk.Button(toolbar, text='Добавить договор', command=self.add_contract).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Редактировать', command=self.edit_contract).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Удалить', command=self.delete_contract).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Обновить', command=self.load_contracts).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Грузы', command=self.show_cargos).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Платежи', command=self.show_payments).pack(side=tk.LEFT, padx=2)

        # Таблица договоров
        columns = ('ID', 'Номер', 'Дата', 'Окончание', 'Сумма', 'Описание')
        self.tree = ttk.Treeview(self, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.column('ID', width=50)
        self.tree.column('Номер', width=120)
        self.tree.column('Дата', width=100)
        self.tree.column('Окончание', width=100)
        self.tree.column('Сумма', width=140)
        self.tree.column('Описание', width=200)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        scrollbar = ttk.Scrollbar(self.tree, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_contracts()

    def load_contracts(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT ContractID, ContractNumber, ContractDate, ExpiryDate, TotalAmount, Description
                FROM Contracts WHERE ClientID = ?
                ORDER BY ContractDate DESC
            ''', self.client_id)
            rows = cursor.fetchall()
            for row in rows:
                contract_id = row[0]
                number = row[1]
                date_start = row[2].strftime('%Y-%m-%d') if row[2] else ''
                date_end = row[3].strftime('%Y-%m-%d') if row[3] else ''
                amount = format_currency(row[4])
                description = row[5] or ''
                self.tree.insert('', tk.END, values=(contract_id, number, date_start, date_end, amount, description))
            conn.close()
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось загрузить договоры: {e}')

    def add_contract(self):
        ContractDialog(self, self.client_id, self.load_contracts)

    def edit_contract(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Предупреждение', 'Выберите договор для редактирования')
            return
        item = self.tree.item(selected[0])
        contract_id = item['values'][0]
        ContractDialog(self, self.client_id, self.load_contracts, contract_id)

    def delete_contract(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Предупреждение', 'Выберите договор для удаления')
            return
        if messagebox.askyesno('Подтверждение', 'Удалить выбранный договор? Это также удалит все связанные грузы и платежи.'):
            item = self.tree.item(selected[0])
            contract_id = item['values'][0]
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute('DELETE FROM Contracts WHERE ContractID = ?', (contract_id,))
                conn.commit()
                conn.close()
                self.load_contracts()
            except Exception as e:
                messagebox.showerror('Ошибка', f'Не удалось удалить: {e}')

    def show_cargos(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Предупреждение', 'Выберите договор для просмотра грузов')
            return
        item = self.tree.item(selected[0])
        contract_id = item['values'][0]
        contract_number = item['values'][1]
        CargoListWindow(self, contract_id, contract_number)

    def show_payments(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Предупреждение', 'Выберите договор для просмотра платежей')
            return
        item = self.tree.item(selected[0])
        contract_id = item['values'][0]
        contract_number = item['values'][1]
        PaymentListWindow(self, contract_id, contract_number)