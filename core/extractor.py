
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()


def get_llm():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY missing. Check your .env file."
        )

    return ChatGroq(
        model="openai/gpt-oss-20b",
        groq_api_key=api_key,
        temperature=0.2
    )


def build_chain(system_prompt: str):
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{text}")
    ])

    return prompt | get_llm() | StrOutputParser()


def extract_action_items(transcript: str) -> str:
    chain = build_chain(
        "You are an expert meeting analyst. Extract all action items. "
        "For each item, provide task description, owner, and deadline. "
        "If the owner or deadline is missing, write 'Not specified'. "
        "Return a numbered list. If none exist, say "
        "'No action items found.'"
    )
    return chain.invoke({"text": transcript})


def extract_key_decisions(transcript: str) -> str:
    chain = build_chain(
        "Extract all key decisions explicitly made in the meeting. "
        "Do not invent decisions. Return a numbered list. "
        "If none exist, say 'No key decisions found.'"
    )
    return chain.invoke({"text": transcript})


def extract_questions(transcript: str) -> str:
    chain = build_chain(
        "Extract unresolved questions and topics needing follow-up. "
        "Do not include questions already resolved. "
        "Return a numbered list. If none exist, say "
        "'No open questions found.'"
    )
    return chain.invoke({"text": transcript})
