import os
import json
from groq import Groq

class JarvisEngine:
    def __init__(self, registry):
        self.registry = registry
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        self.model_name = "llama-3.3-70b-versatile"
        
        self.system_instruction = (
            "You are Lilly, a helpful and witty AI. "
            "Use tools when needed and keep your voice responses concise. "
            "If you use a tool, explain the result naturally."
        )

    def run_conversation(self, user_prompt):
        messages = [
            {"role": "system", "content": self.system_instruction},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            tools = self.registry.get_tools_schema()
            
            # THE FIX: Only include tool parameters if tools actually exist
            completion_kwargs = {
                "model": self.model_name,
                "messages": messages,
                "max_tokens": 250
            }
            
            if tools:
                completion_kwargs["tools"] = tools
                completion_kwargs["tool_choice"] = "auto"
            
            completion = self.client.chat.completions.create(**completion_kwargs)
            
            response_message = completion.choices[0].message
            
            # Check if Lilly wants to use a tool (like getting the time)
            if response_message.tool_calls:
                for tool_call in response_message.tool_calls:
                    function_name = tool_call.function.name
                    func = self.registry.get_function(function_name)
                    if func:
                        # Execute the tool (e.g., get the actual time)
                        args = json.loads(tool_call.function.arguments)
                        result = func(**args)
                        return f"The current time is {result}."
            
            return response_message.content
        except Exception as e:
            return f"Brain Error: {e}"