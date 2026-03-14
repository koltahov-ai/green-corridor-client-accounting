import tkinter as tk
from tkinter import ttk, messagebox
from models import ClientModel
from contract_dialog import ContractListWindow

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Зелёный коридор - Учёт клиентов")
        self.root.geometry("800x600")
        
        self.create_menu()
        self.create_toolbar()
        self.create_treeview()
        self.load_clients()
    
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выход", command=self.root.quit)
        
        client_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Клиенты", menu=client_menu)
        client_menu.add_command(label="Добавить клиента", command=self.add_client)
        client_menu.add_command(label="Редактировать клиента", command=self.edit_client)
        client_menu.add_command(label="Удалить клиента", command=self.delete_client)
        client_menu.add_separator()
        client_menu.add_command(label="Договоры клиента", command=self.show_contracts)
    
    def create_toolbar(self):
        toolbar = tk.Frame(self.root, bd=1, relief=tk.RAISED)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        tk.Button(toolbar, text="Добавить клиента", command=self.add_client).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Редактировать", command=self.edit_client).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Удалить", command=self.delete_client).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Договоры", command=self.show_contracts).pack(side=tk.LEFT, padx=2)
    
    def create_treeview(self):
        columns = ("ID", "Компания", "Контактное лицо", "Телефон", "Email")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Компания", text="Компания")
        self.tree.heading("Контактное лицо", text="Контактное лицо")
        self.tree.heading("Телефон", text="Телефон")
        self.tree.heading("Email", text="Email")
        self.tree.column("ID", width=50)
        self.tree.column("Компания", width=200)
        self.tree.column("Контактное лицо", width=150)
        self.tree.column("Телефон", width=100)
        self.tree.column("Email", width=150)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar = ttk.Scrollbar(self.tree, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def load_clients(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        clients = ClientModel.get_all_clients()
        for client in clients:
            self.tree.insert("", tk.END, values=(
                client.ClientID,
                client.CompanyName,
                client.ContactPerson,
                client.Phone,
                client.Email
            ))
    
    def add_client(self):
        self._client_dialog("add")
    
    def edit_client(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите клиента для редактирования")
            return
        item = self.tree.item(selected[0])
        client_id = item['values'][0]
        self._client_dialog("edit", client_id)
    
    def _client_dialog(self, mode, client_id=None):
        """Общий диалог для добавления/редактирования клиента"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить клиента" if mode == "add" else "Редактировать клиента")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        dialog.grab_set()
        
        fields = [
            ("Компания:*", "company"),
            ("Контактное лицо:", "contact"),
            ("Телефон:", "phone"),
            ("Email:", "email"),
            ("Адрес:", "address"),
            ("ИНН:", "inn"),
            ("КПП:", "kpp")
        ]
        entries = {}
        for i, (label_text, key) in enumerate(fields):
            tk.Label(dialog, text=label_text).grid(row=i, column=0, sticky="e", padx=5, pady=5)
            entry = tk.Entry(dialog, width=30)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entries[key] = entry
        
        # Если редактирование, загружаем данные
        if mode == "edit" and client_id:
            client = ClientModel.get_client_by_id(client_id)
            if client:
                entries["company"].insert(0, client.CompanyName)
                entries["contact"].insert(0, client.ContactPerson)
                entries["phone"].insert(0, client.Phone)
                entries["email"].insert(0, client.Email)
                entries["address"].insert(0, client.Address)
                entries["inn"].insert(0, client.INN)
                entries["kpp"].insert(0, client.KPP)
        
        def save():
            company = entries["company"].get().strip()
            if not company:
                messagebox.showerror("Ошибка", "Название компании обязательно")
                return
            data = {k: entries[k].get().strip() for k in entries}
            if mode == "add":
                success = ClientModel.add_client(
                    company, data["contact"], data["phone"], data["email"],
                    data["address"], data["inn"], data["kpp"]
                )
            else:
                success = ClientModel.update_client(
                    client_id, company, data["contact"], data["phone"], data["email"],
                    data["address"], data["inn"], data["kpp"]
                )
            if success:
                messagebox.showinfo("Успех", "Данные сохранены")
                dialog.destroy()
                self.load_clients()
            else:
                messagebox.showerror("Ошибка", "Не удалось сохранить данные")
        
        tk.Button(dialog, text="Сохранить", command=save).grid(row=len(fields), column=0, columnspan=2, pady=10)
    
    def delete_client(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите клиента для удаления")
            return
        item = self.tree.item(selected[0])
        client_id = item['values'][0]
        client_name = item['values'][1]
        if messagebox.askyesno("Подтверждение", f"Удалить клиента '{client_name}'? Это также удалит все его договоры, грузы и платежи."):
            if ClientModel.delete_client(client_id):
                messagebox.showinfo("Успех", "Клиент удалён")
                self.load_clients()
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить клиента")
    
    def show_contracts(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите клиента для просмотра договоров")
            return
        item = self.tree.item(selected[0])
        client_id = item['values'][0]
        client_name = item['values'][1]
        ContractListWindow(self.root, client_id, client_name)

if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()