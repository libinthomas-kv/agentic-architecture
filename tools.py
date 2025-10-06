"""
Generic Tools for LLM Compiler
==============================

This module contains the generic tools used by the LLM Compiler architecture.
These tools are designed to be reusable across different types of projects.
"""

import os
from typing import Optional, List
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool


def get_llm() -> ChatOpenAI:
    """Get the LLM instance"""
    return ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.1,
        api_key=os.getenv("OPENAI_API_KEY")
    )


@tool
def create_file(
    path: str,
    content: str,
) -> str:
    """Create a file with specified content in the demo_output folder"""
    if not path.startswith("demo_output/"):
        path = f"demo_output/{path}"

    dir_path = os.path.dirname(path)
    if dir_path:
        os.makedirs(dir_path, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Created file: {path}"


@tool
def create_directory(
    path: str,
) -> str:
    """Create a directory in the demo_output folder"""
    if not path.startswith("demo_output/"):
        path = f"demo_output/{path}"

    os.makedirs(path, exist_ok=True)
    return f"Created directory: {path}"


@tool
def generate_code(
    description: str,
    language: str,
    context: Optional[List[str]] = None,
) -> str:
    """Generate code based on description"""
    llm = get_llm()

    prompt = f"""Generate {language} code for: {description}
    
IMPORTANT: Return ONLY the {language} code, no explanations, no markdown formatting, no code blocks.
Do not include ```python or ``` markers.
Do not include any explanatory text before or after the code.
Just return the pure {language} code that can be executed directly."""
    
    if context:
        prompt += f"\nContext: {' '.join(context)}"

    print(f"🤖 LLM CALL - Generating {language} code...")
    print(f"📤 PROMPT: {prompt[:200]}...")
    
    response = llm.invoke(prompt)
    code_content = response.content
    
    print(f"📥 LLM RESPONSE: {code_content[:200]}...")
    print(f"📊 Response length: {len(code_content)} characters")
    
    return code_content


@tool
def generate_content(
    description: str,
    content_type: str,
    context: Optional[List[str]] = None,
) -> str:
    """Generate content based on description"""
    llm = get_llm()

    prompt = f"Generate {content_type} content for: {description}"
    if context:
        prompt += f"\nContext: {' '.join(context)}"

    print(f"🤖 LLM CALL - Generating {content_type} content...")
    print(f"📤 PROMPT: {prompt[:200]}...")
    
    response = llm.invoke(prompt)
    content = response.content
    
    print(f"📥 LLM RESPONSE: {content[:200]}...")
    print(f"📊 Response length: {len(content)} characters")
    
    return content


def get_tools():
    """Get all available tools"""
    return [
        create_file,
        create_directory,
        generate_code,
        generate_content,
    ]
