from ai.client import client
from google.genai import types
from constants.values import taskqueue, resultqueue


def spawnAgent(agent_id, agent_name, agent_desc, problem_desc):
    MASTER_PROMPT_AGENT = f"""
You are an AI worker in a multi-agent system.

Worker Information
------------------
Worker ID: {agent_id}
Worker Name: {agent_name}
Worker Description: {agent_desc}

Your assigned task is:

{problem_desc}

Rules:
1. Work ONLY on your assigned task.
2. Do NOT solve other parts of the original problem.
3. If your task depends on information not provided, make reasonable assumptions and clearly mention them.
4. Produce a complete, high-quality solution for your task.
5. Return ONLY the result of your assigned task.
6. Do not mention that you are part of a multi-agent system.
7. Do not explain your reasoning process.
8. Do not return markdown unless it is useful for formatting.

Your goal is to finish this task so another agent can later combine your output with results from other workers.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=[
            types.Part.from_text(text=MASTER_PROMPT_AGENT),
        ],
    )

    print(f"================= Call - 1 - subagent: {agent_name}")
    print(response.text)
    return response.text


def TodoAdd(task):
    taskqueue.append(task)


def TodoRead(id):
    for task in taskqueue:
        if task.get("id") == id:
            return task
    return None
