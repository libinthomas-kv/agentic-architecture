What happens in a ReAct style agent
    In the ReAct pattern, the agent alternates between
        > thinking (what should I do next?)
        > taking an action (calling a tool)
        > reasoning again (what happens? what next?)

    eg: If the task is "Summarize a document and send an email"
        > LLM call: decide to read the document
        > LLM call: Summarize
        > LLM call: decide to send email
        > LLM call: compose email
        
        4 calls to the large model, even if the steps are simple or repetitive

What happens in a Plan
-and-Execute agent
    In plan-and-execute, the llm is used mainly for planning - it creates a structured plan of sub tasks up front.

    Then, a smaller "executor"(which can be rule-based, or a smaller LLM) carries out each sub-task autonomously, without having to check back with the main model after every step

    So: 
        1. LLM call: plan full workflow
            -> Read doc -> summarize -> send email
        2. Executor handles:
            -> Reads doc
            -> Summarizes
            -> Sends email
                all done without calling the planner again
        
        Thats just one main LLM call, instead of one per sub step

Why this is faster and cheaper
    > You're not waiting for LLM reasoning at every step
    > You're not paying for multiple large model calls
    > Sub tasks may use lighter weight, domain specific models

In a ReAct agent, every time it needs to decide the next step, it calls the same big LLM again
In a Plan and Execute agent, the plan is already known, so the executor just follows it, possibly using code or lightweight models

advantages:
    They can execure multi step workflow faster
    Cost savier
    Perform bettergithub 



