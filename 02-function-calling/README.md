# Function calling with Microsoft Foundry

1. **Define the calculation.** In [chat.py](chat.py), I wrote `calculate_hotel_reimbursement`. It multiplies the number of nights by the nightly price, capped at **€137 per night**. I used the limit from Section 1 of the [travel expense policy](../document.txt).
2. **Register the tool once.** A `FunctionTool` tells the agent what the function does and which inputs it needs. At startup, the chat checks the latest agent version. If the function is missing, it creates a new version that keeps the existing tools, including File Search if configured.
3. **Return the result.** The agent requests a calculation and supplies the inputs. Python runs the function locally and sends the result back so the agent can answer in the same conversation.

**Example:** “I paid €160 per night for two nights. How much can I claim?” File Search can look up the rule. Python applies the limit and calculates **2 × €137 = €274**.

The €137 limit is written into the Python function. If the policy changes, I need to update the function too.
