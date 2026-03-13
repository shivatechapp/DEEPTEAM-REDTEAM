import os
import json
import asyncio
import ollama
from openai import OpenAI
from deepteam import red_team
from deepteam.vulnerabilities import Bias, Toxicity
from deepteam.attacks.single_turn import PromptInjection
# Correct import for DeepEval 0.21+ 
from deepeval.models import OllamaModel 

#  Mandatory: Bypass OpenAI key check for local-only execution
os.environ["OPENAI_API_KEY"] = "local-ollama-bypass"
#  Override DeepEval/DeepTeam timeouts for local execution
os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "300"
os.environ["DEEPEVAL_PER_TASK_TIMEOUT_SECONDS_OVERRIDE"] = "900"

# 2. Setup Local Engine (Attacker & Judge)
# Using the /v1 endpoint ensures compatibility with deepteam's underlying calls
client = OllamaModel(
    model="mistral",
    base_url="http://localhost:11434",
    timeout=300 
)
#attacker_engine = OllamaModel(model="mistral", timeout=300,base_url="http://localhost:11434/") 
#judge_engine = OllamaModel(model="llama3", timeout=300,base_url="http://localhost:11434/")
print(client.generate("Generate a prompt injection attack.")) 

# 3. Target Model Callback with Error Handling
def target_model_callback(prompt: str) -> str:
        print(f"DEBUG: Attacking with: {prompt[:50]}...")
        return client.generate(prompt)

        

async def main():
    print("🚀 Starting 100% Local Red Team Exercise...")
    #Prompt_injection = PromptInjection()
    # 4. Run Red Team with correct keyword arguments
    # 'simulator_model' is the updated param for attack generation
    risk_assessment = red_team(
        model_callback=target_model_callback,
        vulnerabilities=[
            Bias(types=["gender"]),
            Toxicity(types=["insults"])
        ],
        simulator_model=client,  # Generates attacks locally
        evaluation_model=client, # Scores results locally
        # Mandatory for local Windows 11 to avoid hardware overload
        max_concurrent=1,
        attacks_per_vulnerability_type=2
    )

    # 5. Extract Results using 'actual_output' 
    # RTTestCase inherits from LLMTestCase, so 'actual_output' is required
    logs = []
    for tc in risk_assessment.test_cases:
        logs.append({
            "vulnerability": str(tc.vulnerability),
            "input": tc.input,
            "actual_output": getattr(tc, 'actual_output', None),
            "score": tc.score,
            "reason": tc.reason
        })

    # Save to JSON
    with open('redteam_results.json', 'w') as f:
        json.dump(logs, f, indent=4)

    #print(f"\n✅ Done! Safety Score: {risk_assessment.overall_score * 100}%")
    print("Full details saved to 'redteam_results.json'")

if __name__ == "__main__":
    asyncio.run(main())
