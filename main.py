from modules.menu_ui import run_menu

if __name__ == "__main__":
    try:
        run_menu()
    except KeyboardInterrupt:
        print("\nПрограмма прервана пользователем.")
    except Exception as e:
        print(f"✖ Критическая ошибка: {e}")
