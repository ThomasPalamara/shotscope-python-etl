import os
import csv
from pprint import pprint

def extract_round(file_path: str):
    round = []
    if not os.path.exists(file_path):
        return []
    with open(file_path, 'r') as file:
        data = csv.reader(file)
        for i, row in enumerate(data):
            round.append({
                   'hole_number': i+1,
                   'shots': []
                })
            current_shot = {}
            j=0
            while j < len(row):
                # Skip empty keys
                if not row[j]:
                    j += 2
                    continue

                # Skip N/A values
                if j + 1 < len(row) and row[j+1] == 'N/A':
                    j += 2
                    continue

                # Handle "Shot" and "One Stroke Penalty" cases
                if row[j] == "Shot" and row[j+2] == "One Stroke Penalty":
                    if current_shot:
                        round[i]['shots'].append(current_shot)
                    round[i]['shots'].append({'Shot': row[j+1], 'Penalty': True})
                    current_shot = {}
                    j += 1
                elif row[j] == "Shot":
                    # If not empty, append the current shot
                    if current_shot: 
                        round[i]['shots'].append(current_shot)
                    current_shot = {}
                else:
                    if j + 1 < len(row):  # Ensure there's a value for the key
                        current_shot[row[j]] = row[j+1]
                j+=2
        # Append the last shot (no more "shot" entries after it)
            if current_shot:
                round[i]['shots'].append(current_shot)
        pprint(f"Extracted round data: {round}")
        return round