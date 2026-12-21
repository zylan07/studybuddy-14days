# Day 1: What Is an AI Agent? AI vs ML vs DL vs GenAI

## AI Agent vs. Chatbot
A chatbot only responds to user messages with generated text. An AI agent uses an LLM as its reasoning engine alongside tools and memory so it can make decisions and take multi-step actions to complete a task.

## The Four Nested Circles
- **Artificial Intelligence (AI):** The broadest category covering any system built to mimic human decision-making, including explicit rule-based logic. Examples: rule-based chess engines, smart thermostats.
- **Machine Learning (ML):** A subset of AI where systems learn patterns from historical data rather than relying on manually coded rules. Examples: email spam filters, movie recommendation engines.
- **Deep Learning (DL):** A subset of ML using multi-layered neural networks to learn complex patterns from raw data such as images, audio, and text. Examples: Face ID unlock, speech recognition.
- **Generative AI (GenAI):** A subset of Deep Learning that generates new content (text, code, images) by predicting patterns rather than just classifying inputs. Examples: ChatGPT, Gemini.

An **AI Agent** sits on top of Generative AI by connecting an LLM to external tools and memory.

## Non-Determinism Test (Same Prompt Twice)
- **Prompt:** "Explain why the so called AI is said to be occupying most jobs in the world in 3 crisp bullet points"
- **Result:** Both runs opened with automation of repetitive tasks, but diverged in framing and structure. Run 1 focused on cost/efficiency and job replacement, while Run 2 focused on productivity, changing skill requirements, and added an unprompted "In short" summary line. Because LLMs sample tokens probabilistically, identical prompts produce slightly different outputs.

## Grounding & Hallucination Test
- **Test 1 (Default mode with web search):** Asked *"tell me who has been the documentation head at ignitrron at kpriet"*. Instead of guessing from memory, the model used web search (SignalHire and KPRIET listings) and correctly identified Sathya.
- **Test 2 (Memory-only, no web search):** Asked *"Answer strictly from memory without searching the web: What are the exact lab names and room numbers in the CSE department building at KPRIET?"* The model recognized KPRIET but explicitly refused to invent room numbers, asking for a timetable or layout document instead.
- **Takeaway:** Without external tools or uploaded documents, an LLM hits its training knowledge boundary. Modern RLHF-aligned models often abstain rather than hallucinate obvious local details, which highlights why RAG and tool-calling agents are necessary for answering from specific notes.