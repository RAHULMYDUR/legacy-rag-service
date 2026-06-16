"""Answer generation across several legacy chat/completion backends.

All OpenAI calls use the **0.28-style** module-level API
(``openai.ChatCompletion.create`` / ``openai.Completion.create``), NOT the 1.x
client. Anthropic uses the old ``anthropic.Client().completion`` API. Cohere and
AI21 paths are also wired up with their old SDKs.

# last updated 2023-03, do not touch
"""

import os

import openai  # 0.28.0

from .. import config

openai.api_key = os.environ.get("OPENAI_API_KEY", "")


SYSTEM_PROMPT = (
    "You are an internal documentation assistant. Answer using only the "
    "provided context. If the answer is not in the context, say you don't know."
)


def _build_messages(question, context_chunks):
    context = "\n\n---\n\n".join(c["text"] for c in context_chunks)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]


def generate_openai_chat(question, context_chunks, model=config.DEFAULT_CHAT_MODEL):
    """Default path: gpt-3.5-turbo-0301 via legacy ChatCompletion API."""
    resp = openai.ChatCompletion.create(
        model=model,
        messages=_build_messages(question, context_chunks),
        temperature=0.0,
        max_tokens=512,
    )
    return resp["choices"][0]["message"]["content"]


def generate_openai_hq(question, context_chunks):
    """High-quality path: gpt-4-0314."""
    return generate_openai_chat(
        question, context_chunks, model=config.HIGH_QUALITY_CHAT_MODEL
    )


def generate_openai_completion(question, context_chunks):
    """Legacy completion path: text-davinci-003 via openai.Completion."""
    context = "\n\n".join(c["text"] for c in context_chunks)
    prompt = f"{SYSTEM_PROMPT}\n\nContext:\n{context}\n\nQuestion: {question}\nAnswer:"
    resp = openai.Completion.create(
        model=config.LEGACY_COMPLETION_MODEL,  # text-davinci-003
        prompt=prompt,
        temperature=0.0,
        max_tokens=512,
    )
    return resp["choices"][0]["text"].strip()


def generate_anthropic(question, context_chunks, fast=False):
    """Anthropic fallback using the old completion API (anthropic 0.2.10)."""
    import anthropic  # 0.2.10

    context = "\n\n".join(c["text"] for c in context_chunks)
    model = config.ANTHROPIC_FAST_MODEL if fast else config.ANTHROPIC_MODEL  # claude-1
    prompt = (
        f"{anthropic.HUMAN_PROMPT} {SYSTEM_PROMPT}\n\nContext:\n{context}\n\n"
        f"Question: {question}{anthropic.AI_PROMPT}"
    )
    client = anthropic.Client(os.environ.get("ANTHROPIC_API_KEY", ""))
    resp = client.completion(
        prompt=prompt,
        model=model,                       # claude-1 / claude-instant-1
        max_tokens_to_sample=512,
        stop_sequences=[anthropic.HUMAN_PROMPT],
    )
    return resp["completion"]


def generate_cohere(question, context_chunks):
    """Cohere 'command' generation via cohere 2.9.0."""
    import cohere  # 2.9.0

    context = "\n\n".join(c["text"] for c in context_chunks)
    client = cohere.Client(os.environ.get("COHERE_API_KEY", ""))
    resp = client.generate(
        model=config.COHERE_CHAT_MODEL,    # command
        prompt=f"Context:\n{context}\n\nQuestion: {question}\nAnswer:",
        max_tokens=512,
        temperature=0.0,
    )
    return resp.generations[0].text


def generate_ai21(question, context_chunks):
    """AI21 Jurassic-2 jumbo-instruct via ai21 1.0.0."""
    import ai21  # 1.0.0

    ai21.api_key = os.environ.get("AI21_API_KEY", "")
    context = "\n\n".join(c["text"] for c in context_chunks)
    resp = ai21.Completion.execute(
        model=config.AI21_MODEL,           # j2-jumbo-instruct
        prompt=f"Context:\n{context}\n\nQuestion: {question}\nAnswer:",
        maxTokens=512,
        temperature=0.0,
    )
    return resp["completions"][0]["data"]["text"]


def generate(question, context_chunks, backend="openai_chat"):
    """Dispatch across the legacy backends. Default gpt-3.5-turbo-0301."""
    if backend == "openai_chat":
        return generate_openai_chat(question, context_chunks)
    if backend == "openai_chat_hq":
        return generate_openai_hq(question, context_chunks)
    if backend == "openai_completion":
        return generate_openai_completion(question, context_chunks)
    if backend == "anthropic":
        return generate_anthropic(question, context_chunks)
    if backend == "anthropic_fast":
        return generate_anthropic(question, context_chunks, fast=True)
    if backend == "cohere":
        return generate_cohere(question, context_chunks)
    if backend == "ai21":
        return generate_ai21(question, context_chunks)
    raise ValueError(f"unknown backend: {backend}")
