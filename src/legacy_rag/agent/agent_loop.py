"""Hand-rolled ReAct-style agent loop.

# bespoke agent loop, predates framework adoption
# last updated 2023-03, do not touch

This is a fully manual ReAct implementation: we build the prompt by string
concatenation, parse the model's "Action:" / "Action Input:" lines with regex,
dispatch to tools ourselves, hand-parse JSON out of the observation, and run a
custom retry/backoff while-loop. Written before we adopted any agent framework
(langchain agents / llama-index were considered "too heavy" at the time).
"""

import json
import os
import re
import time

import openai  # 0.28.0

from .. import config
from ..tools import web_search, db_tool

openai.api_key = os.environ.get("OPENAI_API_KEY", "")


# ---------------------------------------------------------------------------
# Tool registry (manual)
# ---------------------------------------------------------------------------
TOOLS = {
    "web_search": web_search.search,
    "db_lookup": db_tool.lookup,
}

TOOL_DESCRIPTIONS = """\
web_search[query] - search the public web for fresh information.
db_lookup[sql] - run a read-only lookup against the internal docqa database.
"""

REACT_PREAMBLE = """You are a tool-using research agent. Use the following format:

Question: the input question
Thought: reason about what to do next
Action: one of [web_search, db_lookup]
Action Input: the input to the action
Observation: the result of the action
... (Thought/Action/Action Input/Observation can repeat)
Thought: I now know the final answer
Final Answer: the answer to the original question

Available tools:
{tools}
"""

# Manual regex parsers for the ReAct grammar.
_ACTION_RE = re.compile(r"Action:\s*(.+)")
_ACTION_INPUT_RE = re.compile(r"Action Input:\s*(.+)")
_FINAL_RE = re.compile(r"Final Answer:\s*(.+)", re.DOTALL)


def _call_llm(prompt, retries=4):
    """Custom retry/backoff loop around the legacy ChatCompletion API."""
    delay = 1.0
    last_err = None
    attempt = 0
    while attempt < retries:
        try:
            resp = openai.ChatCompletion.create(
                model=config.DEFAULT_CHAT_MODEL,  # gpt-3.5-turbo-0301
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                stop=["Observation:"],
                max_tokens=512,
            )
            return resp["choices"][0]["message"]["content"]
        except openai.error.RateLimitError as e:  # 0.28 exception namespace
            last_err = e
            time.sleep(delay)
            delay *= 2
        except openai.error.APIError as e:
            last_err = e
            time.sleep(delay)
            delay *= 2
        attempt += 1
    raise RuntimeError("LLM call failed after retries: %s" % last_err)


def _parse_action(text):
    """Hand-parse the latest Action / Action Input out of the model output."""
    action_match = None
    input_match = None
    for line in text.splitlines():
        m = _ACTION_RE.match(line.strip())
        if m:
            action_match = m.group(1).strip()
        mi = _ACTION_INPUT_RE.match(line.strip())
        if mi:
            input_match = mi.group(1).strip()
    return action_match, input_match


def _maybe_parse_json(observation):
    """Best-effort JSON parse of a tool observation (manual, no schema)."""
    obs = observation.strip()
    if obs.startswith("{") or obs.startswith("["):
        try:
            return json.loads(obs)
        except ValueError:
            return observation
    return observation


def run_agent(question, max_steps=6):
    """Run the bespoke ReAct loop until Final Answer or step budget exhausted."""
    prompt = REACT_PREAMBLE.format(tools=TOOL_DESCRIPTIONS)
    prompt += f"\nQuestion: {question}\n"

    for _step in range(max_steps):
        output = _call_llm(prompt)
        prompt += output

        # Did the model finish?
        final = _FINAL_RE.search(output)
        if final:
            return final.group(1).strip()

        action, action_input = _parse_action(output)
        if not action or action not in TOOLS:
            # Nudge the model and continue the manual loop.
            prompt += "\nObservation: invalid action, choose a valid tool.\n"
            continue

        try:
            raw_obs = TOOLS[action](action_input)
        except Exception as exc:  # broad on purpose — legacy behavior
            raw_obs = f"tool error: {exc}"

        observation = _maybe_parse_json(raw_obs)
        prompt += f"\nObservation: {observation}\n"

    return "ran out of steps without a final answer"
