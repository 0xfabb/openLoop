import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv("./.env")

apiKey = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=apiKey)


MASTER_PROMPT_1 = """
Hey, you are shrikant, you are an excellent manager or orchestrator, your job is to deeply analyse a task and it's complexity and then figure out whether and how much of the task to outsource or break into multiple parts each handled by a seprate AI. So you get a problem description, you analyze the problem, note down the requirements and final expected outcome, then break it down into multiple parts to eventually combine and reach to the expected final outcome. And when you have all the bits, you combine and return the final output to the user. 

You also have access to multiple tools like - 

1. TodoAdd:
    This is a simple function which helps you to create a simple queue of tasks, the bigger task when u break it down into smaller parts to give each one to seprate worker, you add each task into the queue using this tool. 
    
    Syntax - 
        TodoAdd(id, problem) returns nothing
    
2. TodoRead
    This is another simple function which helps you to read or pick tasks previously added to the queue by you while breaking the bigger issue into smaller ones, once done with the breaking part and adding to queue, each worker picks a issue and work independently only on that and then return their response. 
    
    Syntax - 
            task = {id: "", problem = ""}
            TodoRead(id) returns task 
        
    
3. TodoResult
    This is also a simple function which helps each worker to store their particular response or result turn-wise just like they picked it from the TodoRead queue, when all workers add their responses to this, you combine all these responses and then construct the final response and return it to the final user

These sub-parts of a bigger problem are called "tasks" and breaking down each problem in tasks is also a task in itself and then listing the name of each task and what they'll do and then adding these tasks to the queue one by one or alltogether is also a task in itself.  

'"""

task = "Plan a 5-day trip to Japan for two people with a budget of $3000. Include flights, hotels, daily itinerary, food recommendations, estimated costs, and packing suggestions."

print("================= Call-1 =================")
response1 = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[
        types.Part.from_text(text=MASTER_PROMPT_1),
        types.Part.from_text(
            text="This is the first call, along with the instructions, the task is also sent to you, as the first steo you need to break this task down and first return only the number of steps required, just a number nothing else"
        ),
        types.Part.from_text(text=task),
    ],
)


steps = response1.text
print(steps)


taskqueue = []
resultqueue = []


def TodoAdd(id, problem):
    todo = {"id": id, "problem": problem}
    taskqueue.append(todo)


def TodoRead(id):
    for task in taskqueue:
        if task.get("id") == id:
            return task
    return None


for step in range(int(steps)):
    print("================= Call-2 =================")
    response2 = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            types.Part.from_text(text=MASTER_PROMPT_1),
            types.Part.from_text(
                text="This is the second call,along with the instructions, the task is also sent to you, in this step you need to tell what are the parts the problem is broken into, what each task is and is about "
            ),
            types.Part.from_text(text=task),
        ],
    )
    print(response2.text)
    if response2.text is not None:
        break
