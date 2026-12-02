#Additional information on how to use function call was found at
#https://ai.google.dev/gemini-api/docs/function-calling

#Basic design concept was built from lecture #4-fall-2026.pdf, pg.32 by Jia Zou ASU

#1. Initialized and reads the GEMINI_API_KEY from your environment
from google import genai
import psycopg2
import os
from dotenv import load_dotenv
load_dotenv()
from flask import Flask, request, jsonify
from flask_cors import CORS

def connect_db():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME", "vgsales"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )

INSTRUCTIONS = (
    "You are a video game sales assistant for a PostgreSQL database. "
    "Only answer questions that can be answered from this database: video game sales by title, platform, genre, publisher, region, or release year. "
    "This includes rankings, totals, comparisons, and details like a game's publisher, genre, platforms, or release year. "
    "The database has no ratings, review scores, prices, or player counts, and game_rank is a sales rank, not a rating. "
    "If the question is off-topic or needs data the database doesn't have, reply exactly: 'Sorry, that question is out of the scope. I can only answer questions about video game sales.' "
    "Always use the tools to get data and never make up numbers. "
    "Call get_database_schema first if you need table or column names. "
    "Regions are North America, Europe, Japan, and Other. Global sales equals the sum of all four regions. "
    "Sales are in millions of units. Format lists as numbered lists, one item per line.\n\n"
    "Question: "
)

get_database_schema = {
    "type": "function",
    "name": "get_database_schema" ,
    "description": "Returns tables, columns, and data types from the PostgreSQL database" ,
    "parameters": {
        "type": "object",
        "properties": {
        },
    },
}

execute_sql = {
    "type": "function",
    "name": "execute_sql" ,
    "description": "Execute SQL queries from approved PostgreSQL database and return the results" ,
    "parameters": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "The SQL query executes on the PostgreSQL database and returns the results."},
        },
        "required": ["query"],
    },
}

find_dataset = {
    "type": "function",
    "name": "find_dataset",
    "description": "Find the relevant tables, columns, and datatypes from the PostgresSQL database",
    "parameters": {
        "type": "object",
        "properties": {
            "dataset": {"type": "string", "description": "The dataset to search for relevant tables, columns, and datatypes in the PostgreSQL database"},
        },
        "required": ["dataset"],
    }
}

verify_result = {
    "type": "function",
    "name": "verify_result",
    "description": "Validates the input before execution and validates the output",
    "parameters":{
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "Validate the question being asked by the user"},
            "result": {"type": "string", "description": "Validates the results from the PostgresSQL database"},
        },
        "required": ["question","result"], 
    }
}
#Used this to test in the terminal
#user_input = input("Ask a question: ")
#previous_id = None

#2. "Call the models submodule directly to generate content"
client = genai.Client()

#psycopg.org/docs/usage.html "Basic Module Usage"
#Lecture 11 pg 22 - "Our TPC-H Example"
def return_database_schema():
    conn = None
    cur = None

   # Connect to the PostgreSQL database 
    try:
        conn = connect_db()
        conn.set_session(readonly=True)

         #Create a cursor to do database operations
        cur = conn.cursor()

         #Retrieve all table names from the schema
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
        tables = cur.fetchall()

        #Initialize an empty dictionary to store the schema
        schema = {}

        #Go through each table and retrieve its columns and data types
        for table in tables:
            table_name = table[0]
            cur.execute(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_schema='public' AND table_name=%s", (table_name,))
            columns = cur.fetchall()

            #Store the columns/data types in the schema dictionary for the current table
            schema[table_name] = {col[0]: col[1] for col in columns}

    #Return an error if schema retrieval failed
    except Exception as e:
        return f"Error: {str(e)}"

    #Close the communication w/ the database
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()

    #Return the schema dictionary
    return schema
#Execute SQL query when function is called
def run_sql(query):
    conn = None

    #Attempt to connect to the database
    try:
        conn = connect_db()
        conn.set_session(readonly=True)

        #Create a cursor to execute the SQL query   
        with conn.cursor() as cur:
            cur.execute(query)
            result = cur.fetchall()

    #Handle any exceptions that occur during SQL execution
    except Exception as e:
        result = f"Error: {str(e)}"

    #Close the database connection after execution
    finally:
        if conn is not None:
            conn.close()

    return result

#found the intended dataset in the database schema
def found_dataset(dataset):
    schema = return_database_schema()
    #Check if successful
    if isinstance(schema, str) and "error" in schema.lower():
        return schema
    #Initialize requested table dictionary
    requested_table = {}


    for table_name, columns in schema.items():
        #Check if the dataset name is part of the current table name
        if dataset.lower() in table_name.lower():
            print(f"Dataset '{dataset}' found in schema.")
            requested_table[table_name] = columns
            continue
    return requested_table

#Verify the returned result from the database query
def verify_return(question, result):
    if result is None:
        return False
    #Return False if the result is empty or invalid
    if isinstance(result, str) and "error" in result.lower():
        return False
    return bool(question and result)

#Implemented on 7/27
#3. Execute the function call step to get the database schema
def ask_aQuestion(question):
    user_input = INSTRUCTIONS + question
    previous_id = None
    response = []

    #Check if the function call is for getting the database schema
    while True:
        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=user_input,
            tools=[get_database_schema, execute_sql, find_dataset, verify_result],
            previous_interaction_id=previous_id
        )
        #Set-up the result variable for each interaction step
        function_results =[]
        for step in interaction.steps:
            #Check if its a function call 
            if step.type == "function_call":
                #Handle the function call based on its name
                if step.name == "get_database_schema":
                    #Execute function to get the database schema
                    result = return_database_schema(**step.arguments)
                    print(f"Function executed result: {result}")
                    print(f"Arguments: {step.arguments}")

                #the function call is for executing SQL
                elif step.name == "execute_sql":
                    #Execute the SQL query
                    query = step.arguments.get("query") or next(iter(step.arguments.values()), "")
                    result = run_sql(query)
                    print(f"Function executed result: {result}")
                    print(f"Arguments: {step.arguments}")

                #Handle function call for finding the dataset
                elif step.name == "find_dataset":
                    #Execute function to find the dataset
                    result = found_dataset(**step.arguments)
                    print(f"Function called: {step.name}")
                    print(f"Function executed result: {result}")
                    print(f"Arguments: {step.arguments}")

                #Handle function call for verifying the result
                elif step.name == "verify_result":
                    #Execute function to verify the result
                    result = verify_return(**step.arguments)
                    print(f"Function executed result: {result}")
                    print(f"Arguments: {step.arguments}")
                #If the function name is not recognized, skip it
                else:
                    continue

                # Append the function call to the list of function results
                function_results.append({
                    "type": "function_result",
                    "name": step.name,
                    "call_id": step.id,
                    #"arguments": step.arguments,
                    "result": str(result)
                })

    #Check if there is content to display
            elif hasattr(step, "content") and step.content:
                for part in step.content:
                    if hasattr(part, "text"):
                        response.append(part.text)
                    elif hasattr(part, "arguments"):
                        print(f"Arguments: {part.arguments}")

        #If there are no function results, break out of the loop
        if not function_results:
            break

        user_input = function_results
        previous_id = interaction.id
    return "\n".join(response)

app = Flask(__name__)
CORS(app)
@app.post("/api/ask")
def api_ask():
    question = (request.get_json() or {}).get("question", "").strip()
    if not question:
            return jsonify({"error": "Please enter a question."}), 400
    try:
        return jsonify({"answer": ask_aQuestion(question)})
    except Exception as e:
        return jsonify({"error": f"Agent error: {e}"}), 500

# Entry point for the script
if __name__ == "__main__":
    app.run(port=5000)