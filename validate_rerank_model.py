import os

api_key = os.getenv('GROQ_API_KEY')
model = os.getenv('GROQ_RERANK_MODEL')

print(f'Validating Groq model: {model}')

try:
    from langchain_groq import ChatGroq
    llm = ChatGroq(model=model, api_key=api_key, temperature=0)
    response = llm.invoke('Hello')
    print('Success:', response)
except Exception as e:
    print('Error during Groq request:', e)
