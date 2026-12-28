import os
from dotenv import load_dotenv
load_dotenv()
token = os.getenv("SECRET_TOKEN")
print("SECRET_TOKEN:", "terisi (disembunyikan)" if token else "belum diisi")
