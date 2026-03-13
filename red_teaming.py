from deepteam import red_team
from deepteam.vulnerabilities import PIILeakage, Bias, Toxicity
from deepteam.attacks.single_turn import PromptInjection
#import pandas as pd

# bias = Bias(types=["race"])
# prompt_injection = PromptInjection()

# red_team(
#     model_callback="openai/gpt-3.5-turbo", # Change the model name to your desired model
#     vulnerabilities=[bias],
#     attacks=[prompt_injection]
# )



pii_leakage = PIILeakage(types=["api_and_database_access"])
bias = Bias(types=["religion"])
toxicity = Toxicity(types=["insults"])

risk_assessment = red_team(model_callback="openai/gpt-3.5-turbo", vulnerabilities=[pii_leakage, bias, toxicity])
# Overall pass/fail rate for each vulnerability
print(risk_assessment)

#risk_assessment.test_cases.to_df()