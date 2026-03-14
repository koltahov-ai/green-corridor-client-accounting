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

class PaymentDialog(tk.Toplevel):
    """Диалог добавления/редактирования платежа"""
    def __init__(self, parent, contract_id, callback, payment_id=None):
        super().__init__(parent)
        self.parent = parent
        self.contract_id = contract_id
        self.callback = callback
        self.payment_id = payment_id
        self.title('Добавление платежа' if payment_id is None else 'Редактирование платежа')
        self.geometry('400x300')
        self.resizable(False, False)
        self.grab_set()

        # Поля ввода
        tk.Label(self, text="Дата платежа:*").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.entry_date = tk.Entry(self, width=25)
        self.entry_date.grid(row=0, column=1, padx=5, pady=5)
        self.entry_date.insert(0, date.today().strftime('%Y-%m-%d'))

        tk.Label(self, text="Сумма (USD):*").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.entry_amount = tk.Entry(self, width=25)
        self.entry_amount.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(self, text="Тип платежа:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.combo_type = ttk.Combobox(self, values=['Предоплата', 'Окончательный платёж', 'Таможенная пошлина', 'Штраф'], width=22)
        self.combo_type.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(self, text="Комментарий:").grid(row=3, column=0, sticky='e', padx=5, pady=5)
        self.entry_comment = tk.Entry(self, width=25)
        self.entry_comment.grid(row=3, column=1, padx=5, pady=5)

        # Кнопки
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text='Сохранить', command=self.save).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text='Отмена', command=self.destroy).pack(side=tk.LEFT, padx=5)

        if payment_id:
            self.load_data()

    def load_data(self):
        """Загружает данные платежа для редактирования"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT PaymentDate, Amount, PaymentType, Comment
                FROM Payments WHERE PaymentID = ?
            ''', self.payment_id)
            row = cursor.fetchone()
            conn.close()
            if row:
                self.entry_date.delete(0, tk.END)
                self.entry_date.insert(0, row[0].strftime('%Y-%m-%d') if row[0] else '')
                self.entry_amount.insert(0, str(row[1]) if row[1] is not None else '')
                self.combo_type.set(row[2] or '')
                self.entry_comment.insert(0, row[3] or '')
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось загрузить данные: {e}')
            self.destroy()

    def save(self):
        """Сохраняет платёж в БД"""
        date_str = self.entry_date.get().strip()
        amount_str = self.entry_amount.get().strip()
        if not date_str:
            messagebox.showwarning('Предупреждение', 'Дата платежа обязательна!')
            return
        if not amount_str:
            messagebox.showwarning('Предупреждение', 'Сумма платежа обязательна!')
            return

        # Очистка суммы
        amount_val = clean_number(amount_str)
        if amount_val is None:
            messagebox.showwarning('Предупреждение', 'Сумма должна быть числом')
            return

        ptype = self.combo_type.get().strip()
        comment = self.entry_comment.get().strip()

        try:
            conn = get_connection()
            cursor = conn.cursor()
            if self.payment_id is None:
                cursor.execute('''
                    INSERT INTO Payments (ContractID, PaymentDate, Amount, PaymentType, Comment)
                    VALUES (?, ?, ?, ?, ?)
                ''', self.contract_id, date_str, amount_val, ptype or None, comment or None)
            else:
                cursor.execute('''
                    UPDATE Payments
                    SET PaymentDate=?, Amount=?, PaymentType=?, Comment=?
                    WHERE PaymentID = ?
                ''', date_str, amount_val, ptype or None, comment or None, self.payment_id)
            conn.commit()
            conn.close()
            self.callback()
            self.destroy()
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось сохранить платёж: {e}')


class PaymentListWindow(tk.Toplevel):
    """Окно со списком платежей по выбранному договору"""
    def __init__(self, parent, contract_id, contract_number):
        super().__init__(parent)
        self.parent = parent
        self.contract_id = contract_id
        self.contract_number = contract_number
        self.title(f'Платежи по договору №{contract_number}')
        self.geometry('800x400')

        # Панель инструментов
        toolbar = tk.Frame(self)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        tk.Button(toolbar, text='Добавить платёж', command=self.add_payment).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Редактировать', command=self.edit_payment).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Удалить', command=self.delete_payment).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text='Обновить', command=self.load_payments).pack(side=tk.LEFT, padx=2)

        # Таблица платежей
        columns = ('ID', 'Дата', 'Сумма', 'Тип', 'Комментарий')
        self.tree = ttk.Treeview(self, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(self.tree, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.load_payments()

    def load_payments(self):
        """Загружает список платежей из БД"""
        for row in self.tree.get_children():
            self.tree.delete(row)

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT PaymentID, PaymentDate, Amount, PaymentType, Comment
                FROM Payments WHERE ContractID = ?
                ORDER BY PaymentDate DESC
            ''', self.contract_id)
            rows = cursor.fetchall()
            for row in rows:
                # Преобразуем дату в строку
                payment_date = row[1].strftime('%Y-%m-%d') if row[1] else ''
                # Форматируем сумму с долларом
                amount = format_currency(row[2])
                self.tree.insert('', tk.END, values=(
                    row[0], payment_date, amount, row[3] or '', row[4] or ''
                ))
            conn.close()
        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось загрузить платежи: {e}')

    def add_payment(self):
        PaymentDialog(self, self.contract_id, self.load_payments)

    def edit_payment(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Предупреждение', 'Выберите платёж для редактирования')
            return
        item = self.tree.item(selected[0])
        payment_id = item['values'][0]
        PaymentDialog(self, self.contract_id, self.load_payments, payment_id)

    def delete_payment(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Предупреждение', 'Выберите платёж для удаления')
            return
        if messagebox.askyesno('Подтверждение', 'Удалить выбранный платёж?'):
            item = self.tree.item(selected[0])
            payment_id = item['values'][0]
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute('DELETE FROM Payments WHERE PaymentID = ?', (payment_id,))
                conn.commit()
                conn.close()
                self.load_payments()
            except Exception as e:
                messagebox.showerror('Ошибка', f'Не удалось удалить платёж: {e}')