from urllib import response

from dotenv import load_dotenv
import os

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")
user_id = os.getenv("USER_ID")

from supabase import create_client

supabase = create_client(url, key)

def get_holes(course_id, tee_color):
    response = supabase.table("holes").select("*").eq("course_id", course_id).eq("tee_color", tee_color).execute()
    return response.data

def get_course_tee(course_id, tee_color):
    response = supabase.table("course_tees").select("id").eq("course_id", course_id).eq("tee_color", tee_color).execute()
    return response.data[0] if response.data else None

def create_round(course_tee_id, course_id, round_date):
    response = supabase.table("rounds").insert({"course_tee_id": course_tee_id, "course_id": course_id, "date": round_date, "status": "completed", "user_id": user_id}).execute()
    return response.data[0] if response.data else None\
    
def delete_round(round_id):
    response = supabase.table("rounds").delete().eq("id", round_id).execute()
    return response.data

def insert_scores(round_id, scores):
    scores_with_round_id = [{"round_id": round_id, **score} for score in scores]
    response = supabase.table("scores").insert(scores_with_round_id).execute()
    return response.data

def insert_shots(round_id, shots):
    shots_with_round_id = [{"round_id": round_id, **shot} for shot in shots]
    response = supabase.table("shots").insert(shots_with_round_id).execute()
    return response.data

def get_clubs():
    response = supabase.table("user_clubs").select("*").eq("user_id", user_id).execute()
    return response.data