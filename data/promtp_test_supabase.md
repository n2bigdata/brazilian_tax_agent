1. Install dependencies
Run this command to install the required dependencies.
Code:
File: Code
```
pip install python-dotenv psycopg2
```

2. Add files
Add the following files to your project.
Details:
host:db.iwdyddskkhktwfkbpxac.supabase.co
port:5432
database:postgres
user:postgres
Code:
File: main.py
```
1import psycopg2
2from dotenv import load_dotenv
3import os
4
5# Load environment variables from .env
6load_dotenv()
7
8# Fetch variables
9DATABASE_URL = os.getenv("DATABASE_URL")
10
11# Connect to the database
12connection = psycopg2.connect(DATABASE_URL)
```

File: .env
```
SUPABASE_PASSWORD=?
DATABASE_URL=postgresql://postgres:SUPABASE_PASSWORD@db.iwdyddskkhktwfkbpxac.supabase.co:5432/postgres
```

3. Install Agent Skills (Optional)
Agent Skills give AI coding tools ready-made instructions, scripts, and resources for working with Supabase more accurately and efficiently.
Details:
npx skills add supabase/agent-skills
Code:
File: Code
```
npx skills add supabase/agent-skills
```