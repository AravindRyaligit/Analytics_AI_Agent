import json
from services.ollama_service import OllamaService
from core.tools import TOOLS_MAPPING, TOOLS_PROMPT_BLOCK
import re

class AgentOrchestrator:
    @staticmethod
    def extract_json(text: str) -> dict:
        """Attempts to extract a JSON tool call block from the LLM output."""
        # Sometimes the LLM wraps it in markdown blocks or adds trailing text
        try:
            # Find everything between first { and last }
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                json_str = match.group(0)
                return json.loads(json_str)
        except Exception:
            pass
        return None

    @staticmethod
    def run_chat_loop(dataset_id: str, message: str, context_metadata: dict) -> dict:
        """
        Runs the agent loop. 
        If the agent wants to use a tool, it intercepts the call, runs the tool, and feeds the result back.
        Returns a dictionary with the final response and the intermediate thoughts.
        """
        system_prompt = f"""You are a senior AI data analyst assistant.
Your goal is to answer the user's question about their dataset.
Dataset Metadata:\n{json.dumps(context_metadata, indent=2)}\n
{TOOLS_PROMPT_BLOCK}
If you do not need a tool, just answer normally.
"""
        
        # We start with the user message
        conversation_history = f"User: {message}"
        
        max_steps = 3 # prevent infinite loops
        thoughts = []
        
        for step in range(max_steps):
            # Prompt the LLM
            prompt = f"{conversation_history}\nAgent:"
            
            print(f"--- Step {step} ---")
            print("Prompting LLM...")
            
            response = OllamaService.generate_response(prompt, system_prompt)
            print("LLM Response:", response)
            
            # Extract reasoning
            thought_text = ""
            thought_match = re.search(r'Thought:(.*?)(?:\{|$)', response, re.IGNORECASE | re.DOTALL)
            if thought_match:
                thought_text = thought_match.group(1).strip()
            
            # Check if response is a tool call
            tool_call = AgentOrchestrator.extract_json(response)
            
            if tool_call and "tool" in tool_call and tool_call["tool"] in TOOLS_MAPPING:
                tool_name = tool_call["tool"]
                args = tool_call.get("args", {})
                
                # Enforce dataset_id if not present
                args["dataset_id"] = dataset_id
                
                print(f"Executing Tool: {tool_name} with args {args}")
                
                # Execute the tool
                tool_func = TOOLS_MAPPING[tool_name]
                try:
                    tool_result = tool_func(**args)
                except Exception as e:
                    tool_result = f"Error executing tool: {str(e)}"
                
                # Capture the thought
                thought_args = {k: v for k, v in args.items() if k != "dataset_id"}
                result_str = str(tool_result)
                thoughts.append({
                    "step": step + 1,
                    "thought": thought_text,
                    "action": f"Called tool '{tool_name}'",
                    "args": thought_args,
                    "result": result_str[:500] + ("..." if len(result_str) > 500 else "")
                })

                # Check if it's a visualization JSON
                if isinstance(tool_result, str) and '"__is_chart": true' in tool_result:
                    # Return immediately so frontend can render the chart
                    return {"response": tool_result, "thoughts": thoughts}
                
                print(f"Tool Result: {result_str[:200]}...") # truncate for debug log
                
                # Append to history and continue loop
                conversation_history += f"\nAgent: {json.dumps(tool_call)}\nSystem Tool Output: {tool_result}"
                
            else:
                # No valid tool call detected, assume it's a final natural language response
                return {"response": response, "thoughts": thoughts}
                
        # If we exit the loop
        return {"response": "I needed to think for too long. Let's try breaking down the request.", "thoughts": thoughts}
