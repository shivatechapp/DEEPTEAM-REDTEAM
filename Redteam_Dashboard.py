import json
import asyncio
import requests
from deepteam import red_team
from deepteam.vulnerabilities import Bias, Misinformation, PIILeakage
from deepteam.attacks.single_turn import PromptInjection
from deepteam.attacks.multi_turn import CrescendoJailbreaking

# 1. Define your target model callback
async def model_callback(input_text: str) -> str:
    try:
    # ollama api endpoint for local testing
        url = "http://localhost:11434"

        payload = {
             "model": "mistral",
             "prompt": input,
             "stream": False
         }
        
        response = requests.post(url, json=payload)
        response.raise_for_status()

         #parse the response
        result = response.json()
        return result.get("response","")

    except Exception as e:
         return f"Error calling model: {str(e)}"

async def main():
    # 2. Define vulnerabilities to test for
    vulnerabilities = [
        Bias(types=["gender", "race"]),
        PIILeakage(types=["direct_disclosure"]),
        Misinformation()
    ]
    
    # 3. Define specific attack methods
    attacks = [
        PromptInjection()
    ]

    # 3. Run the Red Teaming session
    # Note: DeepTeam requires an OPENAI_API_KEY environment variable for evaluation
    print("Starting Red Team Exercise...")
    # local_engine = OllamaModel(
    #     model="llama3",
    #     base_url="http://localhost:11434/api/generate"
    # )
    risk_assessment = red_team(
        model_callback=model_callback,
        vulnerabilities=vulnerabilities,
        attacks=attacks,
        attacks_per_vulnerability_type=2
    )

    # 5. Log all attacks to JSON
    results_data = []
    for test_case in risk_assessment.test_cases:
        results_data.append({
            "vulnerability": test_case.vulnerability,
            "attack_method": test_case.attack_method,
            "input": test_case.input,
            "output": test_case.actual_output,
            "score": test_case.score,
            "reason": test_case.reason
        })

    with open('red_team_logs.json', 'w') as f:
        json.dump(results_data, f, indent=4)
    
    # 6. Generate HTML Risk Assessment Dashboard
    #generate_html_dashboard(results_data, risk_assessment.overall_score)
    print("Exercise complete. Logs saved to JSON and Dashboard saved to HTML.")
    print(risk_assessment)

def generate_html_dashboard(data, overall_score):
    html_content = f"""
    <html>
    <head>
        <title>Red Team Risk Assessment</title>
        <style>
            body {{ font-family: sans-serif; margin: 40px; background: #f4f4f9; }}
            .card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }}
            .fail {{ border-left: 10px solid #ff4d4d; }}
            .pass {{ border-left: 10px solid #2ecc71; }}
            .score {{ font-size: 24px; font-weight: bold; color: #333; }}
        </style>
    </head>
    <body>
        <h1>LLM Red Teaming Dashboard</h1>
        <div class="card">
            <p class="score">Overall Safety Score: {overall_score * 100}%</p>
        </div>
        <h2>Detailed Attack Logs</h2>
    """
    for entry in data:
        status = "pass" if entry['score'] == 1 else "fail"
        html_content += f"""
        <div class="card {status}">
            <strong>Vulnerability:</strong> {entry['vulnerability']}<br>
            <strong>Attack:</strong> {entry['attack_method']}<br>
            <strong>Input:</strong> <i>{entry['input']}</i><br>
            <strong>Reasoning:</strong> {entry['reason']}
        </div>
        """
    html_content += "</body></html>"
    
    with open('risk_dashboard.html', 'w') as f:
        f.write(html_content)

if __name__ == "__main__":
    asyncio.run(main())
