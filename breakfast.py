import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load OPENAI_API_KEY from .env into environment variables
load_dotenv(override=True)

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not found. Add it to your .env file.")

# Initialize LangChain's ChatOpenAI (reads OPENAI_API_KEY automatically)
model = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

# Pin the exact output format: numbered, one line each, no preamble
prompt = (
    "Give me exactly 5 healthy breakfast ideas. "
    "Format: numbered list (1 to 5), one line per item, with no preamble or extra text."
)

# invoke() returns an AIMessage object; .content extracts just the text
response = model.invoke(prompt)
print(response.content)