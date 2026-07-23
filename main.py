from google import genai
from google.genai import types
from dotenv import load_dotenv
import json
from functions.functions import spawnAgent
from functions.prompts import MASTER_PROMPT_1, MASTER_PROMPT_2
from ai.client import client

taskqueue = []
resultqueue = []

task: {}


def TodoAdd(task):
    taskqueue.append(task)


def TodoRead(id):
    for task in taskqueue:
        if task.get("id") == id:
            return task
    return None


task = "Plan a 5-day trip to Japan for two people with a budget of $3000. Include flights, hotels, daily itinerary, food recommendations, estimated costs, and packing suggestions."


print("Before the loop the task queue looks like - ")
print(taskqueue)


print("================= Call-1 =================")
response1 = client.models.generate_content(
    model="gemini-3.6-flash",
    contents=[
        types.Part.from_text(text=MASTER_PROMPT_1),
        types.Part.from_text(text=MASTER_PROMPT_2),
        types.Part.from_text(text=task),
    ],
)


print(response1.text)
text = response1.text.strip()

if text.startswith("```"):
    text = text.removeprefix("```json").removeprefix("```")
    text = text.removesuffix("```").strip()

plan = json.loads(text)


for task in plan["tasks"]:
    TodoAdd(task)


for task in taskqueue:
    print("id of this task is - ", task["id"])
    print("agent is - ", task["agent_assigned_name"])
    spawnAgent(
        task["id"],
        task["agent_assigned_name"],
        task["agent_assigned_desc"],
        task["problem_description"],
    )

print("After the loop the task queue looks like - ")
print(taskqueue)


# for step in range(int(steps)):
#     print("================= Call-2 =================")
#     response2 = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents=[
#             types.Part.from_text(text=MASTER_PROMPT_1),
#             types.Part.from_text(
#                 text="This is the second call,along with the instructions, the task is also sent to you, in this step you need to tell what are the parts the problem is broken into, what each task is and is about you just need to return the broken parts and info about them and everything, you don't have to add these to the queue, the next agent  will do the work of adding them to the queue, you have to also propose the workers required, like for example if a task is about searching for flights from india to USA, then along with this task and about it, you also later have to define a agent or worker for this task, name the worker and label and give instructions and description of this worker, for each task. The immediate next call after you will always be to the worker which will add these tasks to the queue and kick off the process, so u need to also name and instruct it about who it is and what it needs to do.  "
#             ),
#             types.Part.from_text(text=task),
#         ],
#     )
#     print(response2.text)
#     print("================= Call-3 =================")
#     response3 = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents=[
#             types.Part.from_text(text=response2.text),
#             types.Part.from_text(
#                 text="This is the third call,along with the instructions, the task is also sent to you, in this step you need to add these tasks to the queue, fill up the queue with all the sub-parts i.e. tasks that u came up with in the previous call, so that they can be picked up and finished by workers "
#             ),
#         ],
#     )
#     print(response3.text)

#     if response3.text is not None:
#         break
