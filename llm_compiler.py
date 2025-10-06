"""
LLM Compiler Architecture Demo
=============================

This module implements the LLM Compiler architecture using LangGraph.
The LLM Compiler optimizes complex multi-step workflows by scheduling 
tasks in a DAG (Directed Acyclic Graph) with dependency-aware parallelism.

Demo: Simple Flask App Creation
"""

import asyncio
import os
import time
from typing import Dict, List, Any, Optional, TypedDict, Annotated
from dataclasses import dataclass
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, FunctionMessage
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages

# Import generic tools
from tools import get_tools


# ============================================================================
# Data Structures
# ============================================================================

@dataclass
class Task:
    """Represents a single task in the DAG"""
    idx: int
    tool: str
    args: Dict[str, Any]
    dependencies: List[int]
    status: str = "pending"
    result: Optional[Any] = None
    error: Optional[Any] = None

class State(TypedDict):
    """State for the LLM Compiler graph"""
    messages: Annotated[List, add_messages]
    tools: List[Any]


# ============================================================================
# LLM Compiler Implementation
# ============================================================================

class LLMCompilerDemo:
    """Demo implementation of LLM Compiler architecture"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.1,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.tools = get_tools()
        self.tool_map = {tool.name: tool for tool in self.tools}
    
    def analyze_code_for_requirements(self, observations: Dict[int, Any], tasks: List[Task]) -> str:
        """Dynamically analyze all generated Python code to determine required packages using LLM"""
        print("🔍 ANALYZING: Extracting all Python code for requirements analysis...")
        
        # Collect all generated Python code
        all_python_code = []
        for task in tasks:
            if task.tool == "create_file" and task.idx in observations:
                file_path = task.args.get("path", "")
                if file_path.endswith(".py"):
                    content = observations[task.idx]
                    all_python_code.append(f"# File: {file_path}\n{content}")
            elif task.tool == "generate_code" and task.idx in observations:
                content = observations[task.idx]
                all_python_code.append(f"# Generated Python code\n{content}")
        
        if not all_python_code:
            print("⚠️  No Python code found to analyze")
            return "Flask==2.3.3\nFlask-SQLAlchemy==3.0.5\nWerkzeug==2.3.7"
        
        # Combine all code for analysis
        combined_code = "\n\n".join(all_python_code)
        
        # Use LLM to analyze imports and determine requirements
        analysis_prompt = f"""Analyze the following Python code and determine ALL the external packages that need to be installed.

Python Code:
{combined_code}

CRITICAL REQUIREMENTS:
1. Only include external packages (not built-in Python modules like os, sys, datetime, etc.)
2. Use COMPATIBLE package versions that work together
3. For Flask-related packages, use standard naming conventions
4. Be comprehensive - include ALL external dependencies
5. Format each requirement as: PackageName==Version

Return ONLY the requirements.txt content, one package per line, no explanations, no markdown formatting.
Example:
Flask==2.3.3
Flask-SQLAlchemy==3.0.5
Flask-Bcrypt==1.0.1
PyJWT==2.8.0
Werkzeug==2.3.7"""
        
        print(f"🤖 LLM CALL - Analyzing Python code for requirements...")
        print(f"📤 PROMPT: {analysis_prompt[:200]}...")
        
        response = self.llm.invoke(analysis_prompt)
        requirements_content = response.content.strip()
        
        print(f"📥 LLM RESPONSE: {requirements_content}")
        print(f"📊 Generated {len(requirements_content.splitlines())} requirements")
        
        # Validate and fix compatibility issues
        validated_content = self.validate_package_compatibility(requirements_content)
        
        if validated_content != requirements_content:
            print("🔧 COMPATIBILITY: Fixed version conflicts in requirements")
            print(f"📋 VALIDATED REQUIREMENTS:\n{validated_content}")
        
        return validated_content
    
    def validate_package_compatibility(self, requirements_content: str) -> str:
        """Validate and fix package version compatibility issues"""
        lines = requirements_content.strip().split('\n')
        validated_lines = []
        
        # Define compatible version mappings
        compatible_versions = {
            'Flask': '2.3.3',
            'Flask-SQLAlchemy': '3.0.5',
            'Flask-Bcrypt': '1.0.1',
            'PyJWT': '2.8.0',
            'Flask-JWT-Extended': '4.5.3',
            'Flask-CORS': '4.0.0',
            'Flask-Migrate': '4.0.5',
            'Flask-Login': '0.6.3',
            'Werkzeug': '2.3.7',
            'requests': '2.31.0',
            'pandas': '2.0.3',
            'numpy': '1.24.3'
        }
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                validated_lines.append(line)
                continue
                
            # Parse package name and version
            if '==' in line:
                package_name, version = line.split('==', 1)
                package_name = package_name.strip()
                version = version.strip()
                
                # Use compatible version if available
                if package_name in compatible_versions:
                    validated_lines.append(f"{package_name}=={compatible_versions[package_name]}")
                else:
                    validated_lines.append(line)
            else:
                validated_lines.append(line)
        
        return '\n'.join(validated_lines)
    
    def create_task_dag(self, user_query: str) -> List[Task]:
        """
        Create a DAG of tasks for Flask app creation using LLM.
        This is the 'Planner' component of LLM Compiler.
        """
        print("🧠 PLANNER: Creating task DAG using LLM...")
        
        # Use LLM to generate the task DAG based on user query
        dag_prompt = f"""Based on this user query: "{user_query}"

Generate a task DAG (Directed Acyclic Graph) for creating a Flask web application using these generic tools:

Available tools:
- create_directory: Create a directory
- create_file: Create a file with content
- generate_code: Generate code based on description
- generate_content: Generate content based on description

IMPORTANT: You MUST include these essential files in your DAG:
- README.md (with project documentation)
- .env (environment variables file)
- requirements.txt will be generated automatically AFTER all Python files are created

CRITICAL: For Flask apps with database models, you MUST include database initialization in the main app file:
- Add `with app.app_context(): db.create_all()` before `app.run(debug=True)`
- This ensures database tables are created when the app starts

Return a JSON structure with tasks that have:
- idx: task number
- tool: tool name to execute
- args: arguments for the tool
- dependencies: list of task indices this task depends on

Example structure:
{{
    "tasks": [
        {{"idx": 1, "tool": "create_directory", "args": {{"path": "TaskManager"}}, "dependencies": []}},
        {{"idx": 2, "tool": "generate_code", "args": {{"description": "Flask app with authentication and task management. MUST include database initialization: with app.app_context(): db.create_all() before app.run(debug=True)", "language": "python"}}, "dependencies": [1]}},
        {{"idx": 3, "tool": "create_file", "args": {{"path": "TaskManager/app.py", "content": "$2"}}, "dependencies": [2]}},
        {{"idx": 4, "tool": "create_file", "args": {{"path": "TaskManager/.env", "content": "FLASK_ENV=development\\nFLASK_DEBUG=True\\nSECRET_KEY=your-secret-key"}}, "dependencies": [1]}},
        {{"idx": 5, "tool": "generate_content", "args": {{"description": "README.md for Flask TaskManager app", "content_type": "Markdown"}}, "dependencies": [1]}},
        {{"idx": 6, "tool": "create_file", "args": {{"path": "TaskManager/README.md", "content": "$5"}}, "dependencies": [5]}}
    ]
}}

Return only the JSON, no explanations."""
        
        print(f"🤖 LLM CALL - Generating task DAG...")
        print(f"📤 PROMPT: {dag_prompt[:200]}...")
        
        response = self.llm.invoke(dag_prompt)
        dag_content = response.content
        
        print(f"📥 LLM RESPONSE: {dag_content[:200]}...")
        print(f"📊 Response length: {len(dag_content)} characters")
        
        # Parse the JSON response
        import json
        dag_data = json.loads(dag_content)
        
        # Convert to Task objects
        tasks = []
        for task_data in dag_data["tasks"]:
            task = Task(
                idx=task_data["idx"],
                tool=task_data["tool"],
                args=task_data["args"],
                dependencies=task_data["dependencies"]
            )
            tasks.append(task)
        
        # Ensure essential files are always included
        essential_files_added = False
        max_idx = max([task.idx for task in tasks]) if tasks else 0
        
        # Check if README.md is missing
        if not any(task.tool == "create_file" and "README.md" in str(task.args) for task in tasks):
            max_idx += 1
            tasks.append(Task(
                idx=max_idx,
                tool="generate_content",
                args={"description": "README.md for Flask TaskManager app", "content_type": "Markdown"},
                dependencies=[1]  # Depends on directory creation
            ))
            max_idx += 1
            tasks.append(Task(
                idx=max_idx,
                tool="create_file",
                args={"path": "TaskManager/README.md", "content": f"${max_idx-1}"},
                dependencies=[max_idx-1]
            ))
            essential_files_added = True
        
        # Check if .env is missing
        if not any(task.tool == "create_file" and ".env" in str(task.args) for task in tasks):
            max_idx += 1
            tasks.append(Task(
                idx=max_idx,
                tool="create_file",
                args={"path": "TaskManager/.env", "content": "FLASK_ENV=development\nFLASK_DEBUG=True\nSECRET_KEY=your-secret-key-here"},
                dependencies=[1]  # Depends on directory creation
            ))
            essential_files_added = True
        
        # ALWAYS add requirements.txt as the LAST task, depending on ALL Python file creation tasks
        max_idx += 1
        python_file_tasks = [task.idx for task in tasks if 
                            (task.tool == "create_file" and task.args.get("path", "").endswith(".py")) or
                            task.tool == "generate_code"]
        
        # If no Python tasks found, depend on directory creation
        if not python_file_tasks:
            python_file_tasks = [1]  # Directory creation
        
        tasks.append(Task(
            idx=max_idx,
            tool="create_file",
            args={"path": "TaskManager/requirements.txt", "content": "PLACEHOLDER_WILL_BE_REPLACED"},
            dependencies=python_file_tasks
        ))
        
        if essential_files_added:
            print("🔧 Added essential files (README.md, .env) to ensure complete project structure")
        
        print("📋 Added requirements.txt generation as final task (will analyze all Python code dynamically)")
        
        print(f"📊 Created DAG with {len(tasks)} tasks:")
        for task in tasks:
            deps = ", ".join(map(str, task.dependencies)) if task.dependencies else "none"
            print(f"  - Task {task.idx}: {task.tool} (depends on: {deps})")
        
        return tasks
    
    def resolve_args(self, args: Dict[str, Any], observations: Dict[int, Any]) -> Dict[str, Any]:
        """Resolve $N syntax in task arguments"""
        resolved_args = {}
        for key, value in args.items():
            if isinstance(value, str) and value.startswith("$"):
                # Extract task index
                task_idx = int(value[1:])
                if task_idx in observations:
                    resolved_args[key] = observations[task_idx]
                else:
                    resolved_args[key] = f"placeholder_{task_idx}"
            else:
                resolved_args[key] = value
        return resolved_args
    
    def execute_task(self, task: Task, observations: Dict[int, Any], execution_start: float) -> Any:
        """Execute a single task"""
        current_time = time.time() - execution_start
        print(f"[{current_time:.3f}s] 🚀 STARTED task {task.idx}: {task.tool}")
        
        # Resolve dependencies in args
        resolved_args = self.resolve_args(task.args, observations)
        
        # Special handling for requirements.txt generation
        if (task.tool == "create_file" and 
            resolved_args.get("path", "").endswith("requirements.txt") and
            resolved_args.get("content") == "PLACEHOLDER_WILL_BE_REPLACED"):
            
            print("🔍 DYNAMIC REQUIREMENTS: Analyzing all generated Python code...")
            
            # Get all tasks to analyze
            all_tasks = []
            for obs_task_idx, obs_result in observations.items():
                # Find the corresponding task
                for t in self.current_tasks:
                    if t.idx == obs_task_idx:
                        all_tasks.append(t)
                        break
            
            # Analyze all generated code
            requirements_content = self.analyze_code_for_requirements(observations, all_tasks)
            resolved_args["content"] = requirements_content
            
            print(f"📦 DYNAMIC REQUIREMENTS: Generated {len(requirements_content.splitlines())} packages")
        
        # Execute the tool
        tool = self.tool_map[task.tool]
        result = tool.invoke(resolved_args)
        
        observations[task.idx] = result
        
        end_time = time.time() - execution_start
        print(f"[{end_time:.3f}s] ✅ COMPLETED task {task.idx}: {task.tool}")
        
        return result
    
    def execute_dag(self, tasks: List[Task]) -> Dict[int, Any]:
        """
        Execute the DAG with dependency-aware parallelism.
        This is the main 'Task Fetching Unit' logic.
        """
        print("⚡ TASK FETCHING UNIT: Starting DAG execution...")
        
        # Store tasks for access during execution
        self.current_tasks = tasks
        
        execution_start = time.time()
        observations = {}
        completed_tasks = set()
        running_tasks = {}
        
        with ThreadPoolExecutor() as executor:
            futures = []
            
            # Initial dispatch of tasks with no dependencies
            for task in tasks:
                if not task.dependencies:
                    print(f"[{time.time() - execution_start:.3f}s] 🚀 DISPATCHED {task.idx}: {task.tool}")
                    future = executor.submit(self.execute_task, task, observations, execution_start)
                    futures.append((task.idx, future))
                    running_tasks[task.idx] = task
            
            # Process completed tasks and dispatch new ones
            while len(completed_tasks) < len(tasks):
                for task_idx, future in futures[:]:
                    if future.done():
                        result = future.result()
                        completed_tasks.add(task_idx)
                        del running_tasks[task_idx]
                        futures.remove((task_idx, future))
                        
                        # Check for new tasks that can now run
                        for task in tasks:
                            if (task.idx not in completed_tasks and 
                                task.idx not in running_tasks and
                                all(dep in completed_tasks for dep in task.dependencies)):
                                
                                print(f"[{time.time() - execution_start:.3f}s] 🚀 DISPATCHED {task.idx}: {task.tool}")
                                new_future = executor.submit(self.execute_task, task, observations, execution_start)
                                futures.append((task.idx, new_future))
                                running_tasks[task.idx] = task
                
                time.sleep(0.1)  # Small delay to prevent busy waiting
        
        print(f"[{time.time() - execution_start:.3f}s] ✅ Task Fetching Unit: All tasks completed!")
        return observations
    
    def join_results(self, observations: Dict[int, Any]) -> str:
        """
        Combine results and generate final output.
        This is the 'Joiner' component.
        """
        print("🔗 JOINER: Combining results...")
        
        # Create comprehensive Flask app summary
        app_summary = {
            "generated_at": datetime.now().isoformat(),
            "total_tasks": len(observations),
            "results": observations
        }
        
        # Format final output
        final_output = f"""
🎉 FLASK APP CREATION COMPLETE!

📋 App Summary:
- Generated: {app_summary['generated_at']}
- Total Tasks: {app_summary['total_tasks']}

📁 Files Created in demo_output/:
- Complete Flask application structure
- All necessary files and directories

🚀 To run your Flask app:
1. cd demo_output/myapp (or the generated directory)
2. Install dependencies: pip install -r requirements.txt
3. Run the app: python app.py
4. Open browser: http://localhost:5000

✨ Your Flask app is ready for development!
        """.strip()
        
        return final_output
    
    async def run_demo(self):
        """Run the complete LLM Compiler demo"""
        print("🚀 Starting LLM Compiler Demo")
        print("=" * 50)
        
        # Example user query - can be made more dynamic
        user_query = "Create a Flask web application called 'TaskManager' with user authentication and task management features"
        
        print(f"📝 User Query: {user_query}")
        print()
        
        # Create DAG
        tasks = self.create_task_dag(user_query)
        
        print("\n🔄 Executing LLM Compiler Graph...")
        print("=" * 50)
        
        # Execute DAG
        observations = self.execute_dag(tasks)
        
        # Join results
        final_result = self.join_results(observations)
        
        print("\n" + "=" * 60)
        print("🎯 FINAL RESULT")
        print("=" * 60)
        print(final_result)
        
        print("\n📊 EXECUTION SUMMARY")
        print("=" * 30)
        print(f"✅ Completed tasks: {len(observations)}")
        print(f"📈 Success rate: {len(observations)}/{len(tasks)}")


# ============================================================================
# Demo Runner
# ============================================================================

async def main():
    """Main demo function"""
    demo = LLMCompilerDemo()
    await demo.run_demo()

if __name__ == "__main__":
    asyncio.run(main())