# OWASP Top 10 for Large Language Model Applications

The OWASP Top 10 for LLM Applications is a community-driven list of the most critical security risks specific to applications built on large language models. It exists because LLM-based systems introduce a threat surface that traditional application security guidance does not fully cover: natural-language instructions, non-deterministic outputs, autonomous tool use, and dependence on large opaque models and their supply chains. This document restates each risk in practical terms with concrete remediation actions for engineers and auditors.

---

<!-- framework: OWASP_LLM | control_id: LLM01 | title: Prompt Injection -->
## LLM01 — Prompt Injection

Prompt injection occurs when an attacker crafts input that manipulates the model into behaving in ways the developer did not intend — ignoring guardrails, revealing hidden instructions, or taking unauthorized actions. Direct prompt injection comes from the user's own input. Indirect prompt injection is more insidious: malicious instructions are hidden inside content the model later ingests, such as a web page, a document, or an email, so the attack executes when the model processes that content. Because LLMs cannot reliably distinguish trusted instructions from untrusted data in the same context window, this is considered the foundational LLM risk.

Remediation guidance:
- Treat all external and user-supplied content as untrusted data, never as instructions.
- Separate system instructions from user data using structural boundaries and enforce least privilege on any tools the model can call.
- Require human confirmation for high-impact actions triggered by model output.
- Red-team continuously for direct and indirect injection, including content retrieved by RAG.

---

<!-- framework: OWASP_LLM | control_id: LLM02 | title: Sensitive Information Disclosure -->
## LLM02 — Sensitive Information Disclosure

This risk covers the exposure of sensitive data through the model — including personal data, credentials, proprietary business information, or details memorized from training data. Disclosure can happen when a model reveals information from its training set, when confidential data placed in the context window leaks into an output, or when one user's data surfaces in another user's session. Applications that pass sensitive records into prompts without controls are especially exposed.

Remediation guidance:
- Minimize sensitive data in prompts and redact or tokenize it where possible.
- Apply output filtering to detect and block leakage of secrets, PII, and internal data.
- Enforce strict data segregation so one user's context cannot bleed into another's.
- Scrub and govern training and fine-tuning data to limit memorization of secrets.

---

<!-- framework: OWASP_LLM | control_id: LLM03 | title: Supply Chain Vulnerabilities -->
## LLM03 — Supply Chain Vulnerabilities

LLM applications depend on a long supply chain: pre-trained base models, third-party fine-tunes, datasets, embeddings, plugins, and libraries. A vulnerability or tampering anywhere in that chain can compromise the whole system. Risks include using a poisoned or backdoored model pulled from a public hub, depending on an outdated library with known flaws, or trusting a dataset of unknown provenance. Because much of the chain is external and opaque, verifying integrity is both harder and more important than in conventional software.

Remediation guidance:
- Maintain a bill of materials for models, datasets, and dependencies with versions and sources.
- Source models and datasets from trusted providers and verify integrity where possible.
- Scan dependencies for known vulnerabilities and patch promptly.
- Vet third-party fine-tunes and plugins before integrating them into production.

---

<!-- framework: OWASP_LLM | control_id: LLM04 | title: Data and Model Poisoning -->
## LLM04 — Data and Model Poisoning

Poisoning is the deliberate manipulation of training, fine-tuning, or embedding data to introduce vulnerabilities, backdoors, or biases that degrade the model or trigger malicious behavior under specific conditions. An attacker who can influence the data a model learns from can implant hidden triggers, skew outputs on chosen topics, or create denial-of-service conditions. Systems that ingest user-generated content or scrape the open web for training data are particularly at risk.

Remediation guidance:
- Verify the provenance and integrity of all training and fine-tuning data.
- Sandbox and vet external data sources before incorporating them into training.
- Test models for backdoors and anomalous behavior on trigger-like inputs.
- Monitor for performance anomalies that could indicate poisoning after updates.

---

<!-- framework: OWASP_LLM | control_id: LLM05 | title: Improper Output Handling -->
## LLM05 — Improper Output Handling

This risk arises when an application accepts model output and passes it to downstream components without sufficient validation or sanitization. Because LLM output is untrusted, treating it as safe can lead to classic injection vulnerabilities: model-generated text used in a database query enables SQL injection, output rendered in a browser enables cross-site scripting, and output passed to a shell enables command injection. The model effectively becomes a conduit for attacks against the systems that consume its output.

Remediation guidance:
- Treat all model output as untrusted input to downstream systems.
- Encode, escape, or parameterize output before it reaches SQL, shells, or HTML contexts.
- Validate output against expected schemas and formats before acting on it.
- Apply least privilege to any component that consumes model output.

---

<!-- framework: OWASP_LLM | control_id: LLM06 | title: Excessive Agency -->
## LLM06 — Excessive Agency

Excessive agency is the risk that arises when an LLM is granted too much functionality, too many permissions, or too much autonomy. When a model can call tools, access APIs, or take actions, an error or a successful prompt injection can cause real-world damage — deleting records, sending messages, or moving funds — proportional to the authority it holds. The root causes are excessive functionality (tools the system does not need), excessive permissions (broad access rights), and excessive autonomy (acting without human confirmation on high-impact steps).

Remediation guidance:
- Grant the model only the minimal set of tools and functions required for its task.
- Scope each tool's permissions tightly and avoid broad or standing credentials.
- Require human approval for irreversible or high-impact actions.
- Log all tool invocations and enforce rate and scope limits on agent actions.

---

<!-- framework: OWASP_LLM | control_id: LLM07 | title: System Prompt Leakage -->
## LLM07 — System Prompt Leakage

System prompt leakage is the risk that the instructions, configuration, or context provided to the model — intended to remain hidden — are exposed to users. The deeper problem is not merely the disclosure itself but the practice of placing sensitive information or security logic in the system prompt in the first place. If a system prompt contains credentials, connection strings, or the sole enforcement of access rules, leaking it hands an attacker both the secrets and a map of the guardrails to bypass.

Remediation guidance:
- Never place secrets, credentials, or connection details in system prompts.
- Do not rely on the system prompt as the only enforcement of security or access control.
- Enforce authorization and sensitive logic outside the model, in trusted code.
- Assume the system prompt may leak and design so that leakage causes no security failure.

---

<!-- framework: OWASP_LLM | control_id: LLM08 | title: Vector and Embedding Weaknesses -->
## LLM08 — Vector and Embedding Weaknesses

Retrieval-augmented generation and other embedding-based systems introduce risks in how vectors are generated, stored, and retrieved. Weaknesses include embedding inversion attacks that reconstruct sensitive source text from vectors, data leakage across tenants sharing a vector store, and injection of malicious content into the knowledge base that is later retrieved and acted upon. Access control failures in the vector database can allow a user to retrieve documents they are not authorized to see.

Remediation guidance:
- Enforce access controls and tenant isolation on the vector store.
- Validate and sanitize content before it is embedded and indexed.
- Protect embeddings as sensitive data, since source text can sometimes be reconstructed.
- Monitor the knowledge base for poisoned or unauthorized content injected into retrieval.

---

<!-- framework: OWASP_LLM | control_id: LLM09 | title: Misinformation and Hallucination -->
## LLM09 — Misinformation

Misinformation is the risk that a model produces false, misleading, or fabricated information that users trust and act upon. Hallucination — confidently stated content with no factual basis — is the most familiar form, but the risk also includes subtle factual errors and overreliance, where users defer to the model without verification. In high-stakes domains such as health, law, or finance, acting on hallucinated output can cause direct harm.

Remediation guidance:
- Ground responses in verified sources using retrieval and require citation of evidence.
- Prefer explicit uncertainty or refusal over confident answers when evidence is missing.
- Communicate model limitations to users and discourage unverified reliance.
- Add human review for outputs in high-stakes or regulated decision paths.

---

<!-- framework: OWASP_LLM | control_id: LLM10 | title: Unbounded Consumption -->
## LLM10 — Unbounded Consumption

Unbounded consumption covers risks where a model's usage is not adequately constrained, leading to denial of service, runaway costs, or model theft. An attacker can flood the system with expensive requests to exhaust resources or inflate bills (sometimes called a denial-of-wallet attack), craft inputs that trigger disproportionately large computation, or systematically query the model to extract its behavior and replicate it. Applications exposed to the public without limits are especially vulnerable.

Remediation guidance:
- Enforce rate limiting, quotas, and per-user consumption caps.
- Set input and output size limits and timeouts on model calls.
- Monitor spend and usage for anomalies and set automated budget alerts.
- Detect and throttle systematic querying patterns indicative of model extraction.
