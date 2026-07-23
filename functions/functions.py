from ai.client import client
from google.genai import types
from constants.values import taskqueue, resultqueue
from fpdf import FPDF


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

    response = client.responses.create(
        model="gpt-5.5",
        input=[
            {
                "role": "system",
                "content": [
                    {
                        "type": "input_text",
                        "text": MASTER_PROMPT_AGENT,
                    }
                ],
            }
        ],
        stream=True,
    )

    print(f"================= Call - subagent: {agent_name} =================")
    print(response.output_text)

    return response.output_text


def TodoAdd(task):
    taskqueue.append(task)


def TodoRead(id):
    for task in taskqueue:
        if task.get("id") == id:
            return task
    return None


def pdfGen():
    pdf = FPDF()

    pdf.add_font(
        "DejaVu",
        "",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    )

    for result in resultqueue:

        pdf.add_page()

        pdf.set_font("DejaVu", size=16)
        pdf.cell(text=result["agent_name"])
        pdf.ln(10)

        pdf.set_font("DejaVu", size=12)

        pdf.multi_cell(
            w=0,
            h=8,
            text=result["agent_response"],
        )

    pdf.output("Agent_travel_plan.pdf")
