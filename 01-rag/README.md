# My first Microsoft Foundry agent

1. **Set up the agent.** I deployed a model in Microsoft Foundry and created an agent that uses it.
2. **Build a chat.** I connected [chat.py](chat.py) to the agent using the project endpoint and agent name from `.env`. A loop reuses the same conversation so the agent can follow up on earlier messages until I type `exit`.
3. **Add RAG.** I uploaded the [travel expense policy](../document.txt) to a vector store in Foundry, connected File Search and instructed the agent to look up and cite the relevant section.

**RAG (Retrieval-Augmented Generation)** means the agent looks up relevant information before writing its answer. Foundry splits the policy into passages and stores their *embeddings* in a vector store. These vectors are lists of numbers that represent meaning, so a question about an “overnight stay” can match “hotel costs.”

Foundry handles the search and gives the model the matching passage. For example, Section 1 says the company reimburses **up to €137 per night**. My Python chat code stayed the same.

**Without Foundry**, I'd build this RAG workflow myself: generate and store embeddings, find matching passages and include them in the model's prompt.
