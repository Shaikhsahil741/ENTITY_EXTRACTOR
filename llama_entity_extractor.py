# -*- coding: utf-8 -*-

"""
llama_entity_extractor.py
Totem Interactive – LLaMA-based entity extraction system
Author: Sahil Shaikh (Bumaye)
Description:
Uses a local LLaMA model (via Ollama) to extract entities from conversation text
and produce structured JSON with 'people', 'topics', 'preferences', and 'facts'.
"""

import json
import subprocess

def llama_extract_entities(conversation_text: str, model: str = "llama3") -> dict:
    """
    Extract entities using LLaMA model (through Ollama).
    Make sure you have Ollama installellama-entity_extractor.pyd and a LLaMA model pulled locally:
        
    """
    # Prepare the prompt
    prompt = f"""
    You are an entity extraction AI.
    From the following conversation, identify:
      - people: names of individuals
      - topics: subjects, tools, or technologies mentioned
      - preferences: any likes, dislikes, or comparisons
      - facts: company, location, or role information

    Return the result strictly in JSON format like:
    {{
        "people": [],
        "topics": [],
        "preferences": [],
        "facts": []
    }}

    Conversation:
    {conversation_text}
    """

    try:
        # Run llama3 via Ollama (requires Ollama installed)
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt,
            text=True,
            capture_output=True,
            timeout=60
        )

        # Try parsing output as JSON
        output = result.stdout.strip()
        try:
            parsed = json.loads(output)
        except json.JSONDecodeError:
            # Handle malformed JSON by cleaning
            start = output.find("{")
            end = output.rfind("}")
            if start != -1 and end != -1:
                parsed = json.loads(output[start:end + 1])
            else:
                parsed = {"error": "Invalid JSON", "raw_output": output}
        return parsed

    except Exception as e:
        return {"error": str(e)}

# Example test run
if __name__ == "__main__":
    sample = "My name is Sahil Shaikh and I study Computer Science at L.R. Tiwari College in Mira Road."
    print(json.dumps(llama_extract_entities(sample), indent=2))
