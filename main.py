import argparse
from tabulate import tabulate
from predictor import predict_colleges

def main():
    """
    Main entry point for the JEE Mains College Predictor.
    Parses CLI arguments and prints the predicted results.
    """
    parser = argparse.ArgumentParser(description="JEE Mains College Predictor")
    parser.add_argument("percentile", type=float, help="Student's JEE Mains Percentile (0-100)")
    parser.add_argument("category", type=str, help="Student's Category (OPEN, OBC-NCL, SC, ST, EWS)")
    args = parser.parse_args()

    try:
        results, predicted_rank = predict_colleges(args.percentile, args.category)
        
        print("\nJEE Mains College Predictor")
        print("============================")
        print(f"Percentile     : {args.percentile}")
        print(f"Predicted Rank : ~{predicted_rank}")
        print(f"Category       : {args.category}\n")

        if not results:
            print("No matching colleges found for this rank and category.")
            return

        table_data = []
        for r in results:
            table_data.append([
                r['college_name'], 
                r['branch_name'], 
                r['label'], 
                r['match_score'], 
                r['opening_rank'], 
                r['closing_rank']
            ])

        headers = ["College", "Branch", "Label", "Score", "Open", "Close"]
        print(tabulate(table_data, headers=headers, tablefmt="simple"))

    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
