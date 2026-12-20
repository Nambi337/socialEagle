import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. Load variables from .env into the environment
load_dotenv()

# 2. (Optional) Read the key explicitly to verify or pass manually
api_key = os.getenv("OPENAI_API_KEY")
lang_smith_api_key = os.getenv("LANGSMITH_API_KEY")

# #turn on langsmith tracing ON
# os.environ["LANGSMITH_TRACING"] = "true"
# os.environ["LANGSMITH_API_KEY"] = lang_smith_api_key
# os.environ["LANGSMITH_PROJECT_NAME"] = "traced_app"
# os.environ["OPENAI_API_KEY"] = api_key

print((api_key) is not None)


print("LangSmith tracing is ON. You can view the traces at https://www.langsmith.com/traces")
# prompt = ChatPromptTemplate.from_template("Explain {topic} in detail.")
# model = ChatOpenAI(model="gpt-4o", temperature=0.7, max_tokens=5000)
# chain= prompt | model | StrOutputParser()

llm  = ChatOpenAI(model="gpt-4o", temperature=0.7, max_tokens=5000)
prompts = ["Furutre of Insurance Industry in India", "the cultural significance of Tamil civilization around 1000 years ago","Future investment opportunities in India", "the impact of AI on the job market in India", "the role of renewable energy in India's future","Future human life and science in India", "the impact of climate change on India's agriculture", "the future of education in India", "the role of technology in India's economic growth", "the future of healthcare in India"]
for p in prompts:
       print(llm.invoke(p).content)
