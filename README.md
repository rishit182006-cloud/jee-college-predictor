# JEE Mains College Predictor

A backend Python script for a proof-of-concept GovTech education platform. It predicts likely, possible, and reach colleges for a student based on their JEE Mains percentile and category.

## Prerequisites
- Python 3.8+
- PostgreSQL
- pip (Python package manager)

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install psycopg2 tabulate python-dotenv
   ```

2. **Database Setup**
   Ensure PostgreSQL is installed and running locally. Create a database for the project (e.g. `college_predictor`).

3. **Environment Configuration**
   Update the `.env` file with your PostgreSQL credentials:
   ```env
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=college_predictor
   DB_USER=postgres
   DB_PASSWORD=yourpassword
   ```

4. **Initialize Database**
   Run the setup script to create the necessary tables and seed mock data:
   ```bash
   python db_setup.py
   ```

## Usage

Run the predictor from the command line by providing the percentile and category.

```bash
python main.py 97.5 OBC-NCL
```

### Supported Categories:
- `OPEN`
- `OBC-NCL`
- `SC`
- `ST`
- `EWS`
