"""LLM file assistant: lets a model call the fs_tools functions via function calling."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from fs_tools import list_files, read_file, search_in_file, write_file

load_dotenv()

MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"
MAX_STEPS = 10
PROJECT_ROOT = Path.cwd().resolve()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

SYSTEM_PROMPT = (
    "You are a file assistant for resumes. Use the tools to answer; never guess file contents. "
    "Resumes are in the 'resumes/' folder. Write any output files into 'output/'. "
    "Always call the tools for every new request, even if you saw the same data earlier "
    "in the conversation. "
    "To find resumes mentioning a skill, list the files first, then search each one with "
    "search_in_file and rely on its match counts. "
    "To summarize a resume, read it first, then write the summary with write_file "
    "(for example output/resume_john_doe_summary.txt). A summary may only contain facts that "
    "appear in the file. Do not infer years of experience or add responsibilities. "
    "Finish with a short, clear answer."
)

TOOLS = [
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a resume file (PDF, TXT or DOCX) and return its text content and metadata.",
        "parameters": {"type": "object",
                       "properties": {"filepath": {"type": "string", "description": "Path to the file, e.g. resumes/resume_john_doe.pdf"}},
                       "required": ["filepath"]}}},
    {"type": "function", "function": {
        "name": "list_files",
        "description": "List files in a directory with name, size and modified date. Optionally filter by extension.",
        "parameters": {"type": "object",
                       "properties": {"directory": {"type": "string", "description": "Directory path, e.g. resumes"},
                                      "extension": {"type": "string", "description": "Optional extension filter such as .pdf or txt"}},
                       "required": ["directory"]}}},
    {"type": "function", "function": {
        "name": "write_file",
        "description": "Write text content to a file, creating folders if needed. Overwrites an existing file.",
        "parameters": {"type": "object",
                       "properties": {"filepath": {"type": "string", "description": "Destination path, e.g. output/summary.txt"},
                                      "content": {"type": "string", "description": "Text to write"}},
                       "required": ["filepath", "content"]}}},
    {"type": "function", "function": {
        "name": "search_in_file",
        "description": "Case-insensitive keyword search inside one file. Returns match count and matches with surrounding context.",
        "parameters": {"type": "object",
                       "properties": {"filepath": {"type": "string", "description": "Path to the file to search"},
                                      "keyword": {"type": "string", "description": "Word or phrase to find"}},
                       "required": ["filepath", "keyword"]}}},
]

TOOL_FUNCTIONS = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file,
}


def _inside_project(p: str) -> bool:
    """Return True if the path resolves to somewhere inside the project folder."""
    try:
        return Path(p).resolve().is_relative_to(PROJECT_ROOT)
    except Exception:
        return False


def run_tool(name: str, args: dict):
    """Run a tool by name with a path-safety check. Never raises."""
    func = TOOL_FUNCTIONS.get(name)
    if func is None:
        return {"success": False, "error": f"Unknown tool: {name}"}
    for key in ("filepath", "directory"):
        if key in args and not _inside_project(args[key]):
            return {"success": False, "error": f"Access denied: {args[key]} is outside the project folder"}
    try:
        return func(**args)
    except Exception as e:
        return {"success": False, "error": str(e)}


def _summarize(result) -> str:
    """Short one-line description of a tool result for terminal output."""
    if isinstance(result, list):
        return f"list of {len(result)} item(s)"
    if not result.get("success"):
        return f"FAILED: {result.get('error')}"
    if "match_count" in result:
        return f"{result['match_count']} match(es)"
    if "content" in result:
        return f"read {result['metadata']['char_count']} chars"
    if "bytes_written" in result:
        return f"wrote {result['bytes_written']} bytes to {result['filepath']}"
    return "ok"


def chat(history: list, user_query: str) -> str:
    """Run the agent loop for one user query and return the final answer."""
    start_len = len(history)
    history.append({"role": "user", "content": user_query})

    for _ in range(MAX_STEPS):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
                tools=TOOLS,
            )
        except Exception as e:
            print(f"\nAPI error: {e}\n(Wait a bit or switch MODEL, then try again.)\n")
            del history[start_len:]   # roll back this query's messages
            return ""

        msg = response.choices[0].message
        history.append(msg.model_dump(exclude_none=True))

        if not msg.tool_calls:
            print(f"\nAssistant: {msg.content}\n")
            return msg.content or ""

        for call in msg.tool_calls:
            name = call.function.name
            try:
                args = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            print(f"  [tool call] {name}({json.dumps(args)})")
            result = run_tool(name, args)
            print(f"  [result]    {_summarize(result)}")
            history.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result),
            })

    print("\nAssistant: Stopped after reaching the step limit.\n")
    return ""

def main() -> None:
    print("Resume file assistant. Type 'quit' to exit.\n")
    history: list = []
    while True:
        query = input("You: ").strip()
        if query.lower() in ("quit", "exit"):
            break
        if query:
            chat(history, query)


if __name__ == "__main__":
    main()