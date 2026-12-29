from typing import Any, Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import json
import re
import logging
import time

from app.config import settings
from app.ai.prompts import (
    EXTRACTION_PROMPT,
    CLASSIFICATION_PROMPT,
    PRIORITY_PROMPT,
    SUMMARY_PROMPT,
    ACTION_PROMPT,
)

logger = logging.getLogger(__name__)


def get_llm():
    return ChatOpenAI(
        model=settings.AI_MODEL,
        api_key=settings.AI_API_KEY,
        temperature=0.1,
    )


def _quote(content: str) -> str:
    """A document must not be able to close the tag that marks it as data."""
    return re.sub(r"</?\s*document\s*>", "", content, flags=re.IGNORECASE)


async def extract_node(state: Dict[str, Any]) -> Dict[str, Any]:
    content = state.get("document_content", "")
    if not content:
        return {"extracted_data": {}, "errors": ["No document content provided"]}

    try:
        llm = get_llm()
        prompt = EXTRACTION_PROMPT.format(document_content=_quote(content[:8000]))
        msg = await llm.ainvoke([HumanMessage(content=prompt)])
        data = json.loads(msg.content.strip().removeprefix("```json").removesuffix("```").strip())
        if not isinstance(data, dict):
            raise ValueError("The model did not return a JSON object")
        return {"extracted_data": data}
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return {"extracted_data": {}, "errors": [str(e)]}


async def classify_node(state: Dict[str, Any]) -> Dict[str, Any]:
    content = state.get("document_content", "")
    if not content:
        return {"classification": "other"}

    try:
        llm = get_llm()
        prompt = CLASSIFICATION_PROMPT.format(document_content=_quote(content[:3000]))
        msg = await llm.ainvoke([HumanMessage(content=prompt)])
        classification = msg.content.strip().lower()
        valid = {"invoice", "support_ticket", "complaint", "lead", "other"}
        if classification not in valid:
            classification = "other"
        return {"classification": classification}
    except Exception as e:
        logger.error(f"Classification failed: {e}")
        return {"classification": "other", "errors": [str(e)]}


async def prioritize_node(state: Dict[str, Any]) -> Dict[str, Any]:
    try:
        llm = get_llm()
        prompt = PRIORITY_PROMPT.format(
            document_type=state.get("classification", "other"),
            summary=state.get("summary", ""),
            extracted_data=json.dumps(state.get("extracted_data", {})),
        )
        msg = await llm.ainvoke([HumanMessage(content=prompt)])
        priority = msg.content.strip().lower()
        valid = {"critical", "high", "medium", "low"}
        if priority not in valid:
            priority = "medium"
        return {"priority": priority}
    except Exception as e:
        logger.error(f"Prioritization failed: {e}")
        return {"priority": "medium", "errors": [str(e)]}


async def summarize_node(state: Dict[str, Any]) -> Dict[str, Any]:
    content = state.get("document_content", "")
    if not content:
        return {"summary": "No content to summarize"}

    try:
        llm = get_llm()
        prompt = SUMMARY_PROMPT.format(document_content=_quote(content[:4000]))
        msg = await llm.ainvoke([HumanMessage(content=prompt)])
        return {"summary": msg.content.strip()}
    except Exception as e:
        logger.error(f"Summarization failed: {e}")
        return {"summary": "Summarization unavailable", "errors": [str(e)]}


async def action_node(state: Dict[str, Any]) -> Dict[str, Any]:
    try:
        llm = get_llm()
        prompt = ACTION_PROMPT.format(
            classification=state.get("classification", "unknown"),
            priority=state.get("priority", "medium"),
            summary=state.get("summary", ""),
            extracted_data=json.dumps(state.get("extracted_data", {})),
        )
        msg = await llm.ainvoke([HumanMessage(content=prompt)])
        return {"suggested_action": msg.content.strip()}
    except Exception as e:
        logger.error(f"Action suggestion failed: {e}")
        return {"suggested_action": "Manual review required", "errors": [str(e)]}
