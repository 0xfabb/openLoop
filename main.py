import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv("./.env")

apiKey = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=apiKey)
taskqueue = []
resultqueue = []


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


print("Before the loop the task queue looks like - ")
print(taskqueue)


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
                text="This is the second call,along with the instructions, the task is also sent to you, in this step you need to tell what are the parts the problem is broken into, what each task is and is about you just need to return the broken parts and info about them and everything, you don't have to add these to the queue, the next agent  will do the work of adding them to the queue, you have to also propose the workers required, like for example if a task is about searching for flights from india to USA, then along with this task and about it, you also later have to define a agent or worker for this task, name the worker and label and give instructions and description of this worker, for each task. The immediate next call after you will always be to the worker which will add these tasks to the queue and kick off the process, so u need to also name and instruct it about who it is and what it needs to do.  "
            ),
            types.Part.from_text(text=task),
        ],
    )
    print(response2.text)
    print("================= Call-3 =================")
    response3 = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            types.Part.from_text(text=response2.text),
            types.Part.from_text(
                text="This is the third call,along with the instructions, the task is also sent to you, in this step you need to add these tasks to the queue, fill up the queue with all the sub-parts i.e. tasks that u came up with in the previous call, so that they can be picked up and finished by workers "
            )
        ],
    )
    print(response3.text)

    if response3.text is not None:
        break


print("After the loop the task queue looks like - ")
print(taskqueue)
