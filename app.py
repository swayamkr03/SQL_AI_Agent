from langchain_ollama import OllamaLLM
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent

llm = OllamaLLM(
    model="llama3.2",
    temperature=0,
)

db = SQLDatabase.from_uri("sqlite:///Chinook_Sqlite.sqlite")

agent = create_sql_agent(
    llm=llm,
    db=db,
    verbose=True,
    agent_executor_kwargs={"return_intermediate_steps": True},
)


def get_sql_queries(response):
    queries = []

    for action, _observation in response.get("intermediate_steps", []):
        if action.tool == "sql_db_query":
            queries.append(action.tool_input)

    return queries


print("Ask questions about the Chinook database.")
print("Type 'exit' to quit.\n")

while True:
    question = input("Question: ").strip()

    if question.lower() in {"exit", "quit"}:
        break

    if not question:
        continue

    response = agent.invoke({"input": question})
    sql_queries = get_sql_queries(response)

    if sql_queries:
        print("\nSQL:")
        for query in sql_queries:
            print(query)

    print("\nAnswer:")
    print(response["output"])
    print()
