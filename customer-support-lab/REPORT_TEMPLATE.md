# Technical report: multi-agent customer support

> Fill in every [...] with your own results.

## Versions
- Machine: [Codespaces, cores / RAM]
- Python: [...] · Node.js: [...] · n8n: 2.50.18 · Ollama: [`ollama --version`]
- Model IDs (from `ollama list`): qwen3.5:2b = [...], all-minilm = [...]

## Assignment 1
[Paste results_assignment1.md. For each check, add the tool you saw in the n8n execution and anything unexpected.]

## Assignment 2
[Paste one case from `python store.py` with its frustration and summary. Were they correct?]

## Assignment 3
[Paste results_assignment3.md.] Which method kept the facts after the topic change? Which was the fastest? [...]

## Questions from the lab
- "Can I return an unopened item?" vs "Refund my order now.": [...]
- Which facts came from the order lookup and which from policy? [...]
- What happens if Fatima clicks Send again instead of Replay? [...]
- Which two tool calls protected Fatima's information, and why is a prompt alone not enough? [...]

## Observations and limits
- The customer selector simulates identity. It is not authentication.
- [...]
