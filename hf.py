import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

JSON_FILE = "quotes_history.json"

# Предопределенный список цитат
INITIAL_QUOTES = [
    {"text": "Жизнь — это то, что с вами происходит, пока вы строите другие планы.", "author": "Джон Леннон", "theme": "Жизнь"},
    {"text": "Действие — это основной ключ к любому успеху.", "author": "Пабло Пикассо", "theme": "Успех"},
    {"text": "Там, где есть любовь, есть жизнь.", "author": "Махатма Ганди", "theme": "Любовь"},
    {"text": "Сложнее всего начать действовать, все остальное зависит только от упорства.", "author": "Амелия Эрхарт", "theme": "Мотивация"},
    {"text": "Умные мысли приходят тогда, когда уже сделаны все глупости.", "author": "Эрих Мария Ремарк", "theme": "Жизнь"}
]

class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор случайных цитат")
        self.root.geometry("600x500")
        
        self.quotes = INITIAL_QUOTES.copy()
        self.history = []
        self.load_history()

        self.create_widgets()

    def create_widgets(self):
        # 1. Отображение текущей цитаты
        self.quote_frame = ttk.LabelFrame(self.root, text="Случайная цитата", padding=15)
        self.quote_frame.pack(fill="x", padx=10, pady=10)

        self.lbl_quote = ttk.Label(self.quote_frame, text="Нажмите кнопку, чтобы получить цитату", wraplength=500, font=("Helvetica", 12))
        self.lbl_quote.pack(pady=10)

        self.lbl_author_theme = ttk.Label(self.quote_frame, text="", font=("Helvetica", 10, "italic"))
        self.lbl_author_theme.pack()

        # 2. Кнопка генерации
        ttk.Button(self.root, text="Сгенерировать цитату", command=self.generate_quote).pack(pady=5)

        # Блок добавления и фильтрации (вкладки)
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Вкладка истории и фильтров
        history_tab = ttk.Frame(notebook)
        add_tab = ttk.Frame(notebook)
        notebook.add(history_tab, text="История и фильтры")
        notebook.add(add_tab, text="Добавить цитату")

        # --- Вкладка Истории ---
        self.create_history_tab(history_tab)

        # --- Вкладка Добавления ---
        self.create_add_tab(add_tab)

    def create_history_tab(self, tab):
        # Фильтры
        filter_frame = ttk.Frame(tab)
        filter_frame.pack(fill="x", pady=5)

        ttk.Label(filter_frame, text="Автор:").pack(side="left", padx=5)
        self.cmb_author = ttk.Combobox(filter_frame, state="readonly")
        self.cmb_author.pack(side="left", padx=5)
        self.cmb_author.bind("<<ComboboxSelected>>", self.apply_filters)

        ttk.Label(filter_frame, text="Тема:").pack(side="left", padx=5)
        self.cmb_theme = ttk.Combobox(filter_frame, state="readonly")
        self.cmb_theme.pack(side="left", padx=5)
        self.cmb_theme.bind("<<ComboboxSelected>>", self.apply_filters)

        ttk.Button(tab, text="Сбросить фильтры", command=self.reset_filters).pack(pady=5)

        # Список истории
        self.history_listbox = tk.Listbox(tab, height=12)
        self.history_listbox.pack(fill="both", expand=True, padx=5, pady=5)
        self.history_listbox.bind("<<ListboxSelect>>", self.show_selected_history)
        self.update_filter_dropdowns()

    def create_add_tab(self, tab):
        ttk.Label(tab, text="Текст цитаты:").pack(pady=2)
        self.ent_text = tk.Text(tab, height=4, width=50)
        self.ent_text.pack(pady=2)

        ttk.Label(tab, text="Автор:").pack(pady=2)
        self.ent_author = ttk.Entry(tab, width=50)
        self.ent_author.pack(pady=2)

        ttk.Label(tab, text="Тема:").pack(pady=2)
        self.ent_theme = ttk.Entry(tab, width=50)
        self.ent_theme.pack(pady=2)

        ttk.Button(tab, text="Добавить цитату", command=self.add_quote).pack(pady=10)

    # Логика приложения
    def generate_quote(self):
        if not self.quotes:
            return
        quote = random.choice(self.quotes)
        self.lbl_quote.config(text=f"«{quote['text']}»")
        self.lbl_author_theme.config(text=f"— {quote['author']} ({quote['theme']})")

        self.history.append(quote)
        self.history_listbox.insert(0, f"{quote['author']} - {quote['theme']}")
        self.save_history()

    def add_quote(self):
        text = self.ent_text.get("1.0", tk.END).strip()
        author = self.ent_author.get().strip()
        theme = self.ent_theme.get().strip()

        # Проверка на пустые строки
        if not text or not author or not theme:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return

        new_quote = {"text": text, "author": author, "theme": theme}
        self.quotes.append(new_quote)
        self.update_filter_dropdowns()

        # Очистка полей ввода
        self.ent_text.delete("1.0", tk.END)
        self.ent_author.delete(0, tk.END)
        self.ent_theme.delete(0, tk.END)
        messagebox.showinfo("Успех", "Цитата успешно добавлена!")

    def update_filter_dropdowns(self):
        authors = list(set(q["author"] for q in self.quotes))
        themes = list(set(q["theme"] for q in self.quotes))
        
        self.cmb_author['values'] = ["Все"] + authors
        self.cmb_theme['values'] = ["Все"] + themes

    def apply_filters(self, event=None):
        author_filter = self.cmb_author.get()
        theme_filter = self.cmb_theme.get()

        self.history_listbox.delete(0, tk.END)
        for q in reversed(self.history):
            match_author = (author_filter == "Все" or author_filter == "" or q["author"] == author_filter)
            match_theme = (theme_filter == "Все" or theme_filter == "" or q["theme"] == theme_filter)
            
            if match_author and match_theme:
                self.history_listbox.insert(tk.END, f"{q['author']} - {q['theme']}")

    def reset_filters(self):
        self.cmb_author.set("Все")
        self.cmb_theme.set("Все")
        self.apply_filters()

    def show_selected_history(self, event):
        selection = self.history_listbox.curselection()
        if not selection:
            return
        
        # Получаем выбранный элемент
        index = selection[0]
        display_text = self.history_listbox.get(index)
        
        # Ищем в истории (учитывая обратный порядок)
        filtered_history = []
        for q in reversed(self.history):
            match_author = (self.cmb_author.get() in ["Все", "", q["author"]])
            match_theme = (self.cmb_theme.get() in ["Все", "", q["theme"]])
            if match_author and match_theme:
                filtered_history.append(q)

        target_q = filtered_history[index]
        messagebox.showinfo("Детали цитаты", f"Автор: {target_q['author']}\nТема: {target_q['theme']}\n\n«{target_q['text']}»")

    def save_history(self):
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=4)

    def load_history(self):
        if os.path.exists(JSON_FILE):
            try:
                with open(JSON_FILE, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except json.JSONDecodeError:
                self.history = []

if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()
