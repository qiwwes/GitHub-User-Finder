import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import requests
import json
import os

# Константы
FAVORITES_FILE = 'favorites.json'

# Загрузка избранных пользователей
def load_favorites():
    if os.path.exists(FAVORITES_FILE):
        with open(FAVORITES_FILE, 'r') as f:
            return json.load(f)
    return []

# Сохранение избранных пользователей
def save_favorites(favorites):
    with open(FAVORITES_FILE, 'w') as f:
        json.dump(favorites, f, indent=4)

# Поиск пользователя GitHub
def search_user():
    username = entry.get().strip()
    if not username:
        messagebox.showwarning("Ошибка", "Поле поиска не должно быть пустым.")
        return
    url = f"https://api.github.com/users/{username}"
    response = requests.get(url)
    if response.status_code == 200:
        user_data = response.json()
        display_results(user_data)
    else:
        messagebox.showerror("Ошибка", "Пользователь не найден.")

# Отображение результатов поиска
def display_results(user_data):
    results_list.delete(0, tk.END)
    user_info = f"{user_data['login']} ({user_data['name']})"
    results_list.insert(tk.END, user_info)
    results_list.bind('<Double-Button-1>', lambda e: add_to_favorites(user_data))

# Добавление пользователя в избранное
def add_to_favorites(user_data=None):
    if user_data is None:
        selected = results_list.curselection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пользователя.")
            return
        index = selected[0]
        username = results_list.get(index).split()[0]
        url = f"https://api.github.com/users/{username}"
        response = requests.get(url)
        if response.status_code == 200:
            user_data = response.json()
        else:
            messagebox.showerror("Ошибка", "Не удалось получить данные пользователя.")
            return
    favorites = load_favorites()
    # Проверка на наличие в избранных
    if any(f['login'] == user_data['login'] for f in favorites):
        messagebox.showinfo("Информация", "Пользователь уже в избранных.")
        return
    favorites.append(user_data)
    save_favorites(favorites)
    messagebox.showinfo("Успех", f"Добавлено {user_data['login']} в избранные.")

# Показать список избранных
def show_favorites():
    favorites = load_favorites()
    fav_window = tk.Toplevel(root)
    fav_window.title("Избранные пользователи")
    listbox = tk.Listbox(fav_window, width=50)
    listbox.pack(padx=10, pady=10)
    for user in favorites:
        listbox.insert(tk.END, f"{user['login']} ({user.get('name', 'Нет имени')})")
    def remove_selected():
        selected = listbox.curselection()
        if not selected:
            return
        index = selected[0]
        del favorites[index]
        save_favorites(favorites)
        listbox.delete(index)
    btn_remove = tk.Button(fav_window, text="Удалить выбранное", command=remove_selected)
    btn_remove.pack(pady=5)

# Основная часть GUI
root = tk.Tk()
root.title("GitHub User Finder")

frame = ttk.Frame(root, padding=10)
frame.pack(fill='x')

entry = ttk.Entry(frame, width=30)
entry.pack(side='left', padx=(0, 5))
search_btn = ttk.Button(frame, text="Поиск", command=search_user)
search_btn.pack(side='left')

results_frame = ttk.Frame(root)
results_frame.pack(fill='both', expand=True, padx=10, pady=10)

results_list = tk.Listbox(results_frame, height=10)
results_list.pack(side='left', fill='both', expand=True)

scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=results_list.yview)
scrollbar.pack(side='right', fill='y')
results_list.config(yscrollcommand=scrollbar.set)

buttons_frame = ttk.Frame(root, padding=10)
buttons_frame.pack()

add_fav_btn = ttk.Button(buttons_frame, text="Добавить в избранное", command=add_to_favorites)
add_fav_btn.pack(side='left', padx=5)

view_fav_btn = ttk.Button(buttons_frame, text="Показать избранных", command=show_favorites)
view_fav_btn.pack(side='left', padx=5)

root.mainloop()