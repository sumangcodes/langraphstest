import os
from dotenv import load_dotenv

# This function searches for a .env file and loads its contents into
# environment variables
load_dotenv()

key = os.getenv("GOOGLE_API_KEY")

if key:
    print(f"✅ Success! Key found: {key[:5]}...")
else:
    print(
        "❌ Key not found. Check if your .env file is in the "
        "same folder as this script!"
    )
