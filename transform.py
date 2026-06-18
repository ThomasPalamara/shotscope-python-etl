CLUB_MAP = {
    "D": "Driver",
    "P": "Putter",
    "56": "56°",
    "50": "50°",
    "60": "60°",
    "Pw": "PW",
    "H22": "4h",
    "5i": "5i",
    "6i": "6i",
    "7i": "7i",
    "8i": "8i",
    "9i": "9i",
    "3w": "3w",
    "5w": "5w",
}

CHIP_SHOT_THRESHOLD_MM = 54864

def map_lies(lie):
    if lie is None:
        return None
    lie_mapping = {
        "Tee": "tee",
        "Fairway": "fairway",
        "Rough": "rough",
        "Bunker": "sand",
        "Green": "green",
    }
    if lie not in lie_mapping:
        raise ValueError(f"Unknown lie type: {lie}")
    return lie_mapping[lie]

def get_club_id(club_name, clubs):

    if club_name in CLUB_MAP:
        club_name = CLUB_MAP[club_name]
    else:
        raise ValueError(f"Unknown club name: {club_name}")
    for club in clubs:
        if club['name'] == club_name:
            return club['id']
    raise ValueError(f"Club name '{club_name}' not found in user's clubs.")

def convert_distance(distance_str):
    if distance_str is None:
        return None
    else:
        split_distance = distance_str.split()
        distance_value = ''
        unit = split_distance[-1].lower()  # Get the last part as the unit
        if len(split_distance) == 2:
            distance_value = int(split_distance[0])  # Convert yards to millimeters
        elif len(split_distance) == 3:
            distance_value = int(split_distance[1])  # Already in millimeters
        else:
            raise ValueError(f"Unexpected distance format: {distance_str}")
    return distance_value * 914.4 if unit == 'yds' else distance_value * 304.8

def transform_shots(round_data, holes_data, clubs):
    transformed_data = []
    for hole in round_data:
        hole_number = hole['hole_number']
        shots = hole['shots']
        hole_id = next((h['id'] for h in holes_data if h['hole_number'] == hole_number), None)
        for i, shot in enumerate(shots):
            penalty = 0
            starting_distance = shot.get('Starting Distance', None)
            end_distance = shot.get('Remaining', None) if shot.get('Remaining', None) != 'Holed' else None
            end_lie =  shots[i+1].get('Lie', None) if i + 1 < len(shots) else None
            if shot.get('Penalty') == True:
                continue
            if i + 1 < len(shots) and i+2 < len(shots) and shots[i+1].get('Penalty') == True and shot.get('Remaining') == None and shot.get('Starting Distance') == None :
                if i == 0:
                    
                    starting_distance = shots[i+2].get('Starting Distance', None)
                    end_distance = starting_distance
                else:
                    starting_distance = shots[i-1].get('Remaining', None)
                    end_distance = shots[i+2].get('Starting Distance', None)
                end_lie = 'Rough'
                penalty = 1
            transformed_shot = {
                'shot_number': i + 1,
                'hole_id': hole_id,
                'start_distance': convert_distance(starting_distance),
                'end_distance': convert_distance(end_distance),
                'club_id': get_club_id(shot.get('Club', None), clubs),
                'start_lie': map_lies(shot.get('Lie', None)),
                'end_lie': map_lies(end_lie),
                'is_holed': True if shot.get('Remaining', None) == 'Holed' else False,
                'penalties': penalty
            }
            transformed_data.append(transformed_shot)
    return transformed_data


def transform_score(shots,hole):
    par = hole['par']
    chip_shots = [shot for shot in shots if shot['start_lie'] != 'green' and shot['start_lie'] != 'sand' and shot['start_distance'] < CHIP_SHOT_THRESHOLD_MM]
    putts = [shot for shot in shots if shot['start_lie'] == 'green']
    sand_shots = [shot for shot in shots if shot['start_lie'] == 'sand']
    fairway_hit = None if len(shots) < 2 else False if par == 3 else shots[1]['start_lie'] == 'fairway' and shots[0]['penalties'] == 0 and par > 3
    penalty_strokes = sum(shot['penalties'] for shot in shots)
    shots_before_green = len([shot for shot in shots if shot['start_lie'] != 'green']) + penalty_strokes
    green_in_regulation = shots_before_green <= par - 2

    score = {
        'hole_id': hole['id'],
        'strokes': len(shots) + penalty_strokes,
        'putts': len(putts),
        'fairway_hits': fairway_hit,
        'gir': green_in_regulation,
        'chip_shots': len(chip_shots),
        'greenside_sand_shots': len(sand_shots),
        'penalties': penalty_strokes,
    }
    return score