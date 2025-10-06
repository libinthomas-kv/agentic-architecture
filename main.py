#!/usr/bin/env python3
"""
LLM Compiler Demo
=================

This demo showcases the LLM Compiler architecture using LangGraph.
The LLM Compiler optimizes complex multi-step workflows by scheduling 
tasks in a DAG (Directed Acyclic Graph) with dependency-aware parallelism.

Demo: Simple Flask App Creation
"""

import os
import sys
import asyncio

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_banner():
    """Print a nice banner for the demo"""
    print("=" * 60)
    print("⚡ LLM COMPILER ARCHITECTURE DEMO")
    print("=" * 60)
    print("Creating a simple Flask app using DAG-based task scheduling")
    print()

async def run_llm_compiler_demo():
    """Run the LLM Compiler demo"""
    print("\n⚡ Running LLM Compiler Demo...")
    print("=" * 40)
    
    try:
        from llm_compiler import LLMCompilerDemo
        demo = LLMCompilerDemo()
        await demo.run_demo()
    except ImportError as e:
        print(f"❌ Error importing LLM Compiler demo: {e}")
        print("Make sure llm_compiler.py exists and has proper dependencies")
    except Exception as e:
        print(f"❌ Error running LLM Compiler demo: {e}")

async def main():
    """Main demo function"""
    print_banner()
    
    print("🚀 Starting LLM Compiler Demo...")
    print("This demo will create a simple Flask app using DAG-based execution")
    print()
    
    await run_llm_compiler_demo()
    
    print("\n" + "=" * 60)
    print("🎓 KEY LEARNINGS")
    print("=" * 60)
    print("1. LLM Compiler uses DAG-based task scheduling")
    print("2. Tasks run in parallel when dependencies are satisfied")
    print("3. This enables efficient execution of complex workflows")
    print("4. Perfect for multi-step software development tasks")
    print("=" * 60)

if __name__ == "__main__":
    # Check if required packages are installed
    required_packages = ['langchain', 'langgraph', 'openai']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n📦 Install them with:")
        print(f"   pip install {' '.join(missing_packages)}")
        sys.exit(1)
    
    # Run the demo
    asyncio.run(main())
