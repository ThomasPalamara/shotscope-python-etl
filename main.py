import os
import sys
import datetime
from extract import extract_round
from transform import transform_shots, transform_score
from load import delete_round, get_course_tee, create_round, insert_scores, insert_shots, get_holes, get_clubs
from pprint import pprint
import inquirer


def main():
    if len(sys.argv) == 1 :
        print("""
            Usage: python main.py <command>
            Commands:
            extract   Extract round data
            debug     Run in debug mode""")
        return
    command = sys.argv[1]
    match command:
        case "extract":
            csv_files = [f for f in os.listdir('./csvs') if f.endswith('.csv')]
            questions = [
                inquirer.List('file', message="Select a round file", choices=csv_files)
            ]
            answer = inquirer.prompt(questions)
            selected_file = answer['file']
            course_id_input = input("Enter course ID or press Enter for default is Harrogate GC[6dcb49b0-f0c8-48fe-946a-2648e1084525]: ")
            course_id = course_id_input if course_id_input else "6dcb49b0-f0c8-48fe-946a-2648e1084525"
            tee_color = input("yellow, red, white, blue, black: ")
            date_input = input("Enter date (YYYY-MM-DD) or press Enter for today: ")
            date = date_input if date_input else str(datetime.date.today())
            holes = get_holes(course_id, tee_color)
            clubs = get_clubs()  # Assuming you have a user_id available

            print("Extracting round data...")
            extracted_round = extract_round(f"./csvs/{selected_file}")

            print("transforming round data...")
            transformed_shots = transform_shots(extracted_round, holes, clubs)
            transformed_scores = [
                transform_score(
                    [shot for shot in transformed_shots if shot['hole_id'] == hole['id']], 
                    hole
                ) 
                for hole in holes
            ]

            round_id = None
            try:
                print("Inserting round data...")
                create_round_response = create_round(get_course_tee(course_id, tee_color)['id'], course_id, date)
                round_id = create_round_response['id']
                print("Inserting scores...")
                insert_scores(create_round_response['id'], transformed_scores)
                print("Inserting shots...")
                insert_shots(create_round_response['id'], transformed_shots)
                print("Round data inserted successfully.")
            except Exception as e:
                    if round_id:
                        delete_round(round_id)
                    print(f"Error: {e}")
                    sys.exit(1)
    
        case "debug":
            print("Debug mode enabled")
        case _:
            print("unknown command")

if __name__ == "__main__":
    main()
