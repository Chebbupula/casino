import random
import time
import os # Импортируем модуль os для проверки существования файла

# --- НАСТРОЙКИ ИГРЫ ---
initial_bl = 1000  # Начальный баланс (используется только при первом запуске)
bl = initial_bl    # Текущий баланс
min_bet = 10
max_bet = 500
balance_filename = "balance.txt" # Файл для хранения баланса

# Список доступных символов (чем реже символ, тем меньше его в списке)
slots_symbols = ["cherry", "lemon", "orange", "bell", "star", "bar", "seven", "diamond", "diamond", "jackpot"]

# Определяем коэффициенты выигрыша за комбинации
multipliers = {
    # 3 одинаковых символа (Triple Match)
    ("jackpot", 3): 5000,
    ("diamond", 3): 500, # Выигрыш за три алмаза
    ("seven", 3): 200,
    ("bar", 3): 100,
    ("star", 3): 80,
    ("bell", 3): 50,
    ("orange", 3): 30,
    ("lemon", 3): 20,
    ("cherry", 3): 10,
    # 2 одинаковых символа (Double Match)
    ("cherry", 2): 2,
    ("lemon", 2): 1.5,
}

def calculate_win(results, bet):
    """
    Рассчитывает выигрыш на основе результатов вращения и ставки.
    Добавлена логика "дикого" символа (wild), который заменяет diamond.
    """
    
    # 1. Сначала проверяем на 3 одинаковых символа без всяких замен
    counts = {symbol: results.count(symbol) for symbol in set(results)}
    for symbol, count in counts.items():
        if count == 3:
            if (symbol, 3) in multipliers:
                multiplier = multipliers[(symbol, 3)]
                win_amount = bet * multiplier
                return win_amount, multiplier

    # 2. Логика "дикого" символа (wild symbol)
    wild_symbol = "diamond"
    if wild_symbol in results:
        other_symbols = [s for s in results if s != wild_symbol]
        
        if len(set(other_symbols)) == 1 and len(other_symbols) == 2:
            winning_symbol = other_symbols[0]
            if (winning_symbol, 3) in multipliers:
                multiplier = multipliers[(winning_symbol, 3)]
                win_amount = bet * multiplier 
                # print(f"[WILD]: Алмаз заменил собой {winning_symbol} для формирования комбинации из 3х!")
                return win_amount, multiplier

        if len(other_symbols) == 1:
             winning_symbol = other_symbols[0]
             if (winning_symbol, 2) in multipliers:
                 multiplier = multipliers[(winning_symbol, 2)]
                 win_amount = bet * multiplier
                 # print(f"[WILD]: Алмаз помог сформировать комбинацию из 2х {winning_symbol}!")
                 return win_amount, multiplier

    # 3. Базовая логика 2х совпадений (если wild не помог или его не было)
    for symbol, count in counts.items():
        if count == 2:
            if (symbol, 2) in multipliers:
                multiplier = multipliers[(symbol, 2)]
                win_amount = bet * multiplier
                return win_amount, multiplier
                
    return 0, 0 # Если совпадений нет

def initialize_balance():
    """Проверяет наличие файла баланса и создает его, если нужно."""
    if not os.path.exists(balance_filename):
        save_balance(initial_bl)
        print(f"Файл баланса не найден. Создан новый файл с {initial_bl} деньгами.")

def load_balance():
    """Загружает баланс из файла."""
    try:
        with open(balance_filename, "r") as f:
            return int(f.read())
    except (ValueError, FileNotFoundError):
        # Если файл поврежден или пуст, возвращаем стартовый баланс
        print("Ошибка чтения файла баланса. Баланс сброшен до начального значения.")
        return initial_bl

def save_balance(balance):
    """Сохраняет баланс в файл."""
    try:
        with open(balance_filename, "w") as f:
            f.write(str(balance))
    except IOError as e:
        print(f"Ошибка сохранения файла: {e}")


# --- ОСНОВНОЙ ЦИКЛ ПРОГРАММЫ ---

print("Приветствую в игре 'Много денег?'")
initialize_balance() # Убеждаемся, что файл существует
bl = load_balance() # Загружаем актуальный баланс

while True:
    print("-" * 40)
    print(f"Ваш текущий баланс: {bl}")
    print("1. Играть (Play)")
    print("2. Посмотреть иксы (X values)")
    print("3. Выйти (Quit)")
    print("-" * 40)
    
    choice = input("Выберите действие (1/2/3 или 'quit'): ").lower()

    if choice == 'quit' or choice == '3':
        save_balance(bl) # Сохраняем баланс перед выходом
        print(f"Спасибо за игру! Ваш финальный баланс: {bl}. До свидания.")
        break

    elif choice == '2':
        print("\n--- Таблица иксов (за 3 совпадения) ---")
        for key, value in multipliers.items():
            if key[1] == 3:
                print(f"{key[0].ljust(10)} = x{value}")
        print("\n")

    elif choice == '1' or choice == choice == 'play':
        if bl < min_bet:
            print(f"У вас недостаточно денег для игры (минимум {min_bet})!")
            continue
        
        st = 0 
        
        while True:
            st_str = input(f"Введите ставку от {min_bet} до {max_bet} (или 'allin'): ").lower()
            
            if st_str == 'allin':
                st = bl 
                print(f"Вы выбрали 'All-in'! Ваша ставка: {st}")
                break 
            
            try:
                st = int(st_str)
                if not (min_bet <= st <= max_bet):
                    print(f"Ошибка: Ставка должна быть между {min_bet} и {max_bet}. Попробуйте еще раз.")
                    continue
                if st > bl:
                    print(f"Недостаточно денег на балансе! Ваша ставка {st}, баланс {bl}. Попробуйте еще раз.")
                    continue
                break
            except ValueError:
                print("Ошибка ввода. Пожалуйста, введите корректное целое число или 'allin'.")
                continue

        bl -= st
        print(f"Ставка {st} принята. Крутим барабаны...")
        time.sleep(1)

        result1 = random.choice(slots_symbols)
        result2 = random.choice(slots_symbols)
        result3 = random.choice(slots_symbols)
        results = [result1, result2, result3]

        print(f"| {result1.center(8)} | {result2.center(8)} | {result3.center(8)} |")
        
        win_amount, multiplier = calculate_win(results, st)

        if win_amount > 0:
            bl += win_amount
            print(f"!!! ПОБЕДА !!! Выиграно {win_amount} (x{multiplier})")
        else:
            print("--- Проигрыш. Попробуйте еще раз. ---")
        
        print(f"Новый баланс: {bl}\n")
        
        # --- ГЛАВНОЕ ИЗМЕНЕНИЕ: СОХРАНЕНИЕ ПОСЛЕ КАЖДОЙ ИГРЫ ---
        save_balance(bl) 

    else:
        print("Неверный выбор. Пожалуйста, введите 1, 2, 3 или 'quit'.")
