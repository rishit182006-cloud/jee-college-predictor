import os
import psycopg2
from dotenv import load_dotenv

def percentile_to_rank(percentile):
    """
    Converts a JEE Mains percentile to a predicted rank.
    Assumes a total of 11,00,000 candidates.
    """
    if not (0 <= percentile <= 100):
        raise ValueError("Percentile must be between 0 and 100.")
    return round((100 - percentile) / 100 * 1100000)

def predict_colleges(percentile, category):
    """
    Predicts possible colleges based on percentile and category.
    Queries the database to find matching cutoffs for round 6.
    Returns a sorted list of dictionaries with match results.
    """
    valid_categories = ['OPEN', 'OBC-NCL', 'SC', 'ST', 'EWS']
    if category not in valid_categories:
        raise ValueError(f"Invalid category. Must be one of: {', '.join(valid_categories)}")

    predicted_rank = percentile_to_rank(percentile)
    
    load_dotenv()
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.getenv("DB_NAME", "college_predictor"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "yourpassword")
        )
    except psycopg2.OperationalError as e:
        print(f"Error connecting to database: {e}")
        return [], predicted_rank

    cur = conn.cursor()
    
    # Log the prediction query into students table
    cur.execute('''
        INSERT INTO students (percentile, predicted_rank, category)
        VALUES (%s, %s, %s)
    ''', (percentile, predicted_rank, category))
    conn.commit()

    cur.execute('''
        SELECT c.college_name, cu.branch_name, cu.opening_rank, cu.closing_rank
        FROM cutoffs cu
        JOIN colleges c ON cu.college_id = c.college_id
        WHERE cu.category = %s AND cu.round = 6 AND cu.year = 2024
    ''', (category,))
    
    results = []
    
    for row in cur.fetchall():
        college_name, branch_name, opening_rank, closing_rank = row
        
        label = None
        if predicted_rank <= closing_rank:
            # We treat any rank better than closing as Likely 
            # including those better than opening rank
            label = "Likely"
        elif predicted_rank <= closing_rank * 1.10:
            label = "Possible"
        elif predicted_rank <= closing_rank * 1.25:
            label = "Reach"
            
        if label:
            if closing_rank != opening_rank:
                match_score = 1 - (predicted_rank - opening_rank) / (closing_rank - opening_rank)
            else:
                match_score = 1 if predicted_rank <= closing_rank else 0
                
            # Clamp between 0 and 1
            match_score = max(0.0, min(1.0, match_score))
            
            results.append({
                'college_name': college_name,
                'branch_name': branch_name,
                'category': category,
                'opening_rank': opening_rank,
                'closing_rank': closing_rank,
                'label': label,
                'match_score': round(match_score, 2)
            })

    cur.close()
    conn.close()

    # Sort results by match score descending
    results.sort(key=lambda x: x['match_score'], reverse=True)
    return results, predicted_rank
