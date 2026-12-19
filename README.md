\# BuildDoctor AI

\### AI-Powered Embedded C/C++ Build Failure Diagnosis and Remediation



BuildDoctor AI is an AI-powered developer assistance application designed to analyse embedded C/C++ build failures, identify likely root causes, explain diagnostic evidence, and propose alternative remediation strategies.



The project combines Large Language Models (LLMs), structured diagnostic responses, and evidence-oriented evaluation to support software developers working with embedded systems and complex build pipelines.



\## Problem Statement



Embedded software build failures can originate from multiple sources, including:



\- Missing header files

\- Undefined references and linker errors

\- C++ type mismatches

\- Missing libraries

\- CMake configuration failures

\- Embedded memory constraints



Investigating these failures manually can consume significant developer time, particularly in complex projects with large build logs and multiple dependencies.



BuildDoctor AI aims to simplify this investigation process through AI-assisted diagnosis and remediation recommendations.



\## Solution Overview



BuildDoctor AI accepts build failure information and generates structured diagnostic results.



The application supports:



1\. Build failure analysis.

2\. Failure category identification.

3\. Root-cause investigation based on supplied evidence.

4\. Diagnostic explanations.

5\. Three alternative remediation candidates:

&#x20;  - Minimal patch

&#x20;  - Balanced fix

&#x20;  - Deeper refactoring approach



The system is designed to distinguish observed evidence from likely causes and recommendations that still require validation.



\## Architecture



```text

&#x20;             Developer / CI Pipeline

&#x20;                      |

&#x20;                      v

&#x20;               FastAPI Backend

&#x20;                      |

&#x20;                      v

&#x20;            Request Authentication

&#x20;                      |

&#x20;                      v

&#x20;             Diagnostic API

&#x20;                      |

&#x20;                      v

&#x20;            Adaption Inference API

&#x20;                      |

&#x20;                      v

&#x20;               Hosted LLM

&#x20;                      |

&#x20;                      v

&#x20;             Structured Response

&#x20;                      |

&#x20;            +---------+---------+

&#x20;            |                   |

&#x20;            v                   v

&#x20;      Diagnosis Result    Remediation Candidates

&#x20;            |                   |

&#x20;            +---------+---------+

&#x20;                      |

&#x20;                      v

&#x20;              Developer Review

&#x20;                      |

&#x20;                      v

&#x20;            Build and Test Validation

```



\*\*Important model distinction:\*\* The current FastAPI application calls the hosted `qwen3.5-397b` model through Adaption. The separately published Qwen 3.6 27B LoRA adapter is not yet integrated into this application's inference path.



\## Technology Stack



| Component | Technology |

|---|---|

| Backend | Python, FastAPI |

| API interface | REST |

| API documentation | Swagger / OpenAPI |

| LLM inference | Adaption API |

| Current hosted model | qwen3.5-397b |

| Model adaptation | LoRA |

| Fine-tuning platform | Adaption AutoScientist |

| Adapter base-model reference | togethercomputer/Qwen3.6-27B |

| Model distribution | Hugging Face, Kaggle |

| Validation | Python evaluation scripts |



\## API Endpoints



\### 1. Diagnose Build Failure



`POST /diagnose`



Analyses supplied build failure information and returns a structured diagnostic response.



\### 2. Generate Remediation Candidates



`POST /diagnose/candidates`



Generates three distinct diagnostic and remediation candidates:



\- Minimal patch

\- Balanced fix

\- Deeper refactoring



Both endpoints use demo-token authentication.



Interactive API documentation is available at:



`http://127.0.0.1:8000/docs`



\## Installation and Setup



\### Prerequisites



\- Python 3.10 or later

\- pip

\- Adaption API access



\### 1. Clone the repository



```bash

git clone https://github.com/aparajitamoh-svg/BuildDoctor-AI.git

cd BuildDoctor-AI

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



Activate it on Windows:



```cmd

venv\\Scripts\\activate

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure environment variables



Create a `.env` file or configure the variables in your operating-system environment.



```text

ADAPTION\_API\_KEY=your\_adaption\_api\_key

BUILDDOCTOR\_DEMO\_TOKEN=your\_secure\_demo\_token

```



Never commit actual credentials to source control.



\### 5. Start the application



```bash

python -m uvicorn app:app --host 127.0.0.1 --port 8000

```



Open Swagger documentation:



`http://127.0.0.1:8000/docs`



\## Fine-Tuned Model Release



A domain-adapted LoRA adapter was trained using the Adaption AutoScientist workflow.



\### Hugging Face



\[BuildDoctor AI – Qwen 3.6 27B LoRA](https://huggingface.co/Aparajita1122/builddoctor-ai-qwen3.6-27b-lora)



\### Kaggle



\[BuildDoctor AI – Kaggle Model](https://www.kaggle.com/models/aparajitam/builddoctor-ai)



\### Training Configuration



| Parameter | Value |

|---|---|

| Fine-tuning | LoRA |

| Base-model reference | togethercomputer/Qwen3.6-27B |

| LoRA rank | 32 |

| LoRA alpha | 64 |

| LoRA dropout | 0.05 |

| Epochs | 2 |

| Training run | 7ddce960

