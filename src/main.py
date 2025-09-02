
import os
from random import choices
from InquirerPy import inquirer
from dotenv import load_dotenv
import pandas as pd
from classes import DFToolKit, detect_problems
from decorators import welcome
from colorama import Fore, Style
import boto3


load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("aws_access_key_id")
AWS_SECRET_ACCESS_KEY = os.getenv("aws_secret_access_key")
AWS_REGION = os.getenv("aws_service_region", "eu-central-1")  # default jak nie ustawisz
BUCKET_NAME = os.getenv("aws_bucket_default_name")

dftk = DFToolKit()


@welcome
def start_program():
    while True:
        try:
            print(f"\n{Fore.GREEN}🏠 MAIN MENU{Style.RESET_ALL}")
            choice = inquirer.select(
                message="What would you like to do?",
                choices=[
                    "Test program with mock data", 
                    "Test program on actual data",
                    "Exit program"
                ],
                default="Test program with mock data",
            ).execute()
            
            if choice == "Exit program":
                print(f"\n{Fore.YELLOW}👋 Thank you for using the program!{Style.RESET_ALL}")
                break
            elif choice == "Test program with mock data":
                process_csv_data()
            else:
                load_aws()
                # print(f"\n{Fore.BLUE}🔧 This function is not yet implemented.{Style.RESET_ALL}")
                input("\nPress ENTER to continue...")
                
        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}👋 Program interrupted by user.{Style.RESET_ALL}")
            break
        except Exception as e:
            print(f"\n{Fore.RED}❌ Unexpected error: {e}{Style.RESET_ALL}")
            input("\nPress ENTER to continue...")

def load_aws():
    try:
        # Sprawdź credentials
        if not AWS_ACCESS_KEY_ID or not AWS_SECRET_ACCESS_KEY:
            print("❌ Found no Credentials in .env")
            return
            
        # Połącz z S3
        s3 = boto3.client(
            "s3",
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=AWS_REGION
        )

        choices=["Upload file to one of AWS buckets", "Load file from one of AWS buckets","🔙  Go Back"]

        while True:
            choice=inquirer.select(
                message="What'd you like to do with AWS?",
                choices=choices,
                default=choices[0]
            ).execute()

            if choice == "🔙  Go Back":
                return
            
            bucket=choose_bucket(s3)

            if choice == "Upload file to one of AWS buckets":
                print("Here You should select CSV file from databases and upload it to the bucket of your choice")
            elif choice == "Load file from one of AWS buckets":
                print("Here You should select bucket and then choose a file that you are interested in")
                # show_bucket_files(s3, bucket)
                    
            

    except Exception as e:
        print(f"❌ AWS error: {e}")

def choose_bucket(s3):
    response = s3.list_buckets()
    buckets = [bucket["Name"] for bucket in response.get('Buckets', [])]

    if not buckets:
        print("ℹ️ Found no available buckets in S3")
        return
    
    buckets.append("🔙 Go Back")

    choice = inquirer.select(
        message="Choose bucket:",
        choices=buckets
    ).execute()

    if choice == "🔙 Go Back":
        return
    else:
        print(f"✅ Selected bucket: {choice}")
        return choice


def show_bucket_files(s3, bucket_name):
    try:
        response = s3.list_objects_v2(Bucket=bucket_name)
        
        if 'Contents' not in response:
            print(f"ℹ️ Bucket '{bucket_name}' is empty")
            return
            
        files = [obj['Key'] for obj in response['Contents']]
        print(f"📁 Files in '{bucket_name}': {files}")
        
    except Exception as e:
        print(f"❌ Error bucket files: {e}")


def find_csv_files():
    """Znajduje wszystkie pliki CSV w różnych lokalizacjach"""
    csv_files = []
    
    # 1. Sprawdź root directory
    try:
        root_csv = [f for f in os.listdir('.') if f.endswith('.csv')]
        for file in root_csv:
            csv_files.append(('root', file))
    except PermissionError:
        pass
    
    # 2. Sprawdź folder /databases
    if os.path.exists('databases'):
        try:
            db_csv = [f for f in os.listdir('databases') if f.endswith('.csv')]
            for file in db_csv:
                csv_files.append(('databases', file))
        except PermissionError:
            pass
    # 3. Sprawdź podfoldery /databases/*
    if os.path.exists('databases'):
        for subdir in os.listdir('databases'):
            subdir_path = os.path.join('databases', subdir)
            if os.path.isdir(subdir_path):
                subdir_csv = [f for f in os.listdir(subdir_path) if f.endswith('.csv')]
                for file in subdir_csv:
                    csv_files.append((f'databases/{subdir}', file))
    
    return csv_files


def process_csv_data():
    while True:
        try:
                 
            print("=== Processing CSV Data ===")
        
            # Znajdź pliki CSV we wszystkich lokalizacjach
            csv_files = find_csv_files()

            if not csv_files:
                print("❌ No CSV files found in any location!")
                print("Searched in: root directory, /databases, /databases/*")

                choice = inquirer.select(
                message="What do you wanna do?",
                choices=[
                    "Test program with mock data",
                    "Go Back to Main Menu"
                ],
                default="Test program with mock data",
                ).execute()

                if choice == "Go Back to Main Menu":
                    return
                else: 
                    continue


            # Przygotuj listę wyboru z informacją o lokalizacji
            choice_labels = [f"{location}/{file}" for location, file in csv_files]
            choice_labels.append("🔙 Go Back to Main Menu")

            # Wybierz plik
            selected = inquirer.select(
                message="Select CSV file to process:",
                choices=choice_labels,
                default=choice_labels[0],
            ).execute()

            if selected == "🔙 Go Back to Main Menu":
                return

            selected_location, selected_file = csv_files[choice_labels.index(selected)]

            # Ustal ścieżki
            if selected_location == 'root':
                file_path = selected_file
                output_folder = f"output_{os.path.splitext(selected_file)[0]}"
            else:
                file_path = os.path.join(selected_location, selected_file)
                base_name = os.path.splitext(selected_file)[0]
                output_folder = os.path.join(selected_location, base_name)

            print(f"\n{Fore.CYAN}📋 Processing: {selected_location}/{selected_file}{Style.RESET_ALL}")

            # Sprawdź plik CSV
            file_errors = dftk.check_csv(file=file_path, delimiter=",")

            if file_errors:
                print(f"\n{Fore.RED}❌ CSV structure errors found: {len(file_errors)} rows{Style.RESET_ALL}")
                
                choice= inquirer.select(
                    message="What do you want to do?",
                    choices=["Continue despite errors", "Choose another file"],
                    default="Continue despite errors"
                ).execute()

                if choice=="Choose another file":
                    continue

            try:
                # Wczytaj i wyczyść dane
                df_raw = pd.read_csv(file_path).rename(columns=lambda c: c.strip())
                print(f"📊 Raw DataFrame shape: {df_raw.shape}")
                
                # Czyszczenie, sortowanie i analiza
                faulty_rows, df_cleaned = dftk.clean_df(df_raw)
                df_sorted = dftk.auto_sort(df_cleaned)
                
                
                if not faulty_rows.empty:
                    final_df = handle_faulty_rows(df_sorted, faulty_rows, output_folder, os.path.splitext(selected_file)[0])
                    final_df = dftk.auto_sort(final_df)
                    dftk.save_csv(final_df, f"clean_{os.path.splitext(selected_file)[0]}", output_folder)
                else:
                    print("✅ No faulty rows found - data is clean!")
                    # Zapisz tylko wyczyszczony DataFrame
                    dftk.save_csv(df_sorted, f"clean_{os.path.splitext(selected_file)[0]}", output_folder)

                continue_choice = inquirer.select(
                    message = "Alright, What do you want to do next?",
                    choices = [
                        "Process another CSV file",
                        "Go Back to Main Menu"
                    ],
                    default = "Process another CSV file"
                )

                if continue_choice == "Go Back to Main Menu":
                    return
                    
            except Exception as e:
                print(f"❌ Error processing data: {e}")
                input("Press Enter to continue")
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}🔙 Going Back to Main Menu...{Style.RESET_ALL}")
            return


def handle_faulty_rows(df_clean, faulty_rows, output_folder, base_name):
    print(f"\n{Fore.YELLOW}⚠️  Found {len(faulty_rows)} faulty rows{Style.RESET_ALL}")

    faulty_file="faulty_rows.csv"

    while True:
        try:
            print("")
            choice = inquirer.select(
                message="What do you want to do with the problematic rows?",
                choices=[
                    f"📝 Edit the file {faulty_file} manually",
                    "🗑️  Get rid of all faulty rows", 
                    # "🔄 Try automatically fix and merge",
                    "📊 Show sample of problematic data",
                    "✅ Finish handling this file"
                ],
                default=f"📝 Edit the file {faulty_file} manually",
            ).execute()

            if choice == "✅ Finish handling this file":
                # Zapisz tylko czyste dane
                dftk.save_csv(df_clean, f"clean_{base_name}", output_folder)
                return df_clean

            elif choice == f"📝 Edit the file {faulty_file} manually":
                print(f"\n{Fore.GREEN}📝 MANUAL EDITING MODE{Style.RESET_ALL}")

                print(f"\n{Fore.CYAN}{'='*60}")
                print(f"\n\nFOR YOUR INFORMATION\n\n")
                print(f"   • 📁 Open file: {os.path.abspath(faulty_file)}")
                print(f"   • 🛠️  Fix all faulty data")
                print(f"   • 💾 Save your progress") 
                print(f"{'='*60}{Style.RESET_ALL}\n")

                
                while True:
                    print(f"\n{Fore.YELLOW}⏳ I'll wait for You...{Style.RESET_ALL}")
                    user_input=input("Press ENTER if You're ready...")

                    if user_input=="q":
                        print(f"{Fore.YELLOW}You have canceled editing!{Style.RESET_ALL}")
                        break
                    try:
                        print(f"\n🔍 Checking changes in faulty file...")
                        edited_faulty= pd.read_csv(faulty_file)
                        if edited_faulty.empty:
                            print(f"{Fore.YELLOW}⚠️ THe file is empty!")
                            continue
                        print(f"✅  {len(edited_faulty)} have been loaded from the file you fixed")

                        # Sprawdź czy dane są poprawne
                        remaining_problems = detect_problems(edited_faulty)

                        if remaining_problems.empty:
                            print(f"{Fore.GREEN}🎉 Congrats! All issues have been eradicated! {Style.RESET_ALL}")

                            merged_df = pd.concat([df_clean, edited_faulty], ignore_index= True)

                            print(f"🔄 OK! Now We have merged two DFs into one! Isn't that great?")
                            return merged_df
                        else:
                            print(f"{Fore.YELLOW}⚠️  Oh no! There are still {len(remaining_problems)} problems in file {Style.RESET_ALL}")
                            print("🔄 Please Fix these issues!")

                    except Exception as e:
                        print(f"{Fore.RED}❌ An error occurred while verifying {e}{Style.RESET_ALL}")
                        print("🔄 Please check if the file was saved correctly and try again")

            elif choice == "🗑️  Get rid of all faulty rows":
                print(f"\n{Fore.BLUE}🗑️  Deleting problematic rows...{Style.RESET_ALL}")
                if os.path.exists("faulty_rows.csv"):
                  os.remove("faulty_rows.csv")
                  print("file with faulty rows shold be deleted")
                else:
                    print("The file with faulty rows does not exist")
                print(f"✅ Remaind {len(df_clean)} clean rows")
                dftk.save_csv(df_clean, f"clean_{base_name}", output_folder)

            # elif choice == "🔄 Try automatically fix and merge":
                # Tutaj trzeba opracować kod do automatycznego przekształcania danych.
                # Najlepsze do tego statystki i regex

            elif choice == "📊 Show sample of problematic data":
                print(f"\n{Fore.CYAN}📊 SAMPLE OF PROBLEMATIC DATA:{Style.RESET_ALL}")
                try:
                    print(faulty_rows.head().to_string(index=False))
                except:
                    print("Error displaying data")
                input("\nPress ENTER to continue...")
                
            
        except KeyboardInterrupt:
            print(f"\n{Fore.Yellow}🔙 Going Back to Main Menu")
        except Exception as e:
            print(f"\n{Fore.RED}❌ Error in handling: {e}{Style.RESET_ALL}")
            return df_clean
        
if __name__ == "__main__":
    start_program()