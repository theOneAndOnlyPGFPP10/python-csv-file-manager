import os
from InquirerPy import inquirer
from dotenv import load_dotenv
import pandas as pd
import re
from colorama import Fore, Style


def show_navigation_help():
    """Wyświetla podpowiedzi nawigacji"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("🧭 NAWIGACJA PROGRAMU:")
    print("   • Strzałkami ↑↓ wybierz opcję")
    print("   • ENTER - potwierdź wybór")
    print("   • CTRL+C - powrót do menu głównego")
    print("   • W edycji plików: ENTER - sprawdź zmiany, Q - anuluj")
    print(f"{'='*60}{Style.RESET_ALL}\n")

def welcome(func):
    def wrapper():
        print(f"\n\n\n>>>>>Hello, {os.getenv('USER')}!<<<<<\n\n\n")
        print("Welcome to Data Engineers Machine.\n")
        show_navigation_help()
        func()
    return wrapper