# Security model

- AI runtime has no network access by default.
- Internet access for ordinary user applications is a separate policy.
- Tools expose typed operations, not arbitrary shell execution.
- Each tool has a fixed risk level defined in code.
- Read-only operations can run without escalation.
- State-changing and privileged operations require user confirmation.
- Destructive operations require a second, explicit confirmation or remain
  unavailable until a reviewed implementation exists.
- The model cannot assign its own risk level or alter the policy registry.
- Logs are local and user-controlled; conversation history can be deleted.
- If the model or agent fails, XFCE and the base OS continue working.

The 0.1 preview has no privileged AI broker and does not execute shell commands
from the assistant.
