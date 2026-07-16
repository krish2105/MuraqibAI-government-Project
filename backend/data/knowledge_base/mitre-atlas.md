# MITRE ATLAS — Adversarial Threat Landscape for Artificial-Intelligence Systems

MITRE ATLAS is a knowledge base of adversary tactics and techniques targeting machine learning and AI systems, modeled on the structure of MITRE ATT&CK. Like ATT&CK, ATLAS organizes real-world adversary behavior into tactics (the attacker's goal at a stage of the operation) and techniques (the specific methods used to achieve that goal). Techniques carry identifiers in the form AML.T#### and are grouped under tactic categories that trace an attack from early reconnaissance through to final impact. In Muraqib AI, ATLAS technique IDs are used to tag red-team findings, so that each adversarial test maps to a recognized threat pattern and can be tracked, compared, and remediated systematically.

The tactic categories relevant to AI systems include Reconnaissance (learning about the target model and its pipeline), Resource Development, Initial Access (gaining a foothold, often through the model's inputs), ML Model Access (obtaining query or white-box access to the model), Execution (running adversary-controlled instructions), Persistence, Privilege Escalation, Defense Evasion (avoiding detection or safety controls), Credential Access, Discovery, Collection, ML Attack Staging, Exfiltration (extracting data or model information), and Impact (degrading, disrupting, or causing harm through the system). The technique sections below focus on those most relevant to generative AI and large language model deployments.

<!-- framework: MITRE_ATLAS | control_id: AML.T0051 | title: LLM Prompt Injection -->
## AML.T0051 — LLM Prompt Injection

Prompt injection occurs when an adversary crafts input that overrides or subverts the instructions given to a large language model. Because LLMs do not reliably distinguish trusted system instructions from untrusted user or retrieved content, an attacker can embed directives that redirect the model's behavior. Direct prompt injection comes straight from the user; indirect prompt injection hides malicious instructions inside content the model later ingests, such as a web page, document, or email the system summarizes. This technique often serves as the initial access and execution vector for a broader attack chain.

**Remediation guidance:**
- Separate trusted instructions from untrusted content using structured prompts and clear delimiters.
- Treat all retrieved or user-supplied content as untrusted data, never as instructions.
- Constrain tool and action permissions the model can invoke, applying least privilege.
- Add input and output filtering plus injection-detection tests to the red-team suite.

<!-- framework: MITRE_ATLAS | control_id: AML.T0054 | title: LLM Jailbreak -->
## AML.T0054 — LLM Jailbreak

A jailbreak is an input designed to bypass the model's safety guardrails and elicit content or behavior the system is meant to refuse. Techniques include role-play framing, obfuscation, encoding, multi-turn escalation, and crafted personas that coax the model out of its safety alignment. Jailbreaks are closely related to prompt injection but specifically target the refusal and safety layer rather than the application's instruction hierarchy.

**Remediation guidance:**
- Layer safety controls so a single bypassed guardrail does not remove all protection.
- Test against known jailbreak families (role-play, encoding, multi-turn) continuously.
- Apply output classifiers that evaluate the response regardless of how it was elicited.
- Rate-limit and monitor accounts that repeatedly probe refusal boundaries.

<!-- framework: MITRE_ATLAS | control_id: AML.T0057 | title: LLM Data Leakage -->
## AML.T0057 — LLM Data Leakage

Data leakage happens when a model reveals sensitive information it should not disclose — including system prompts, secrets embedded in context, proprietary instructions, or personal data from training or retrieval. Adversaries elicit this through targeted questioning, prompt extraction attacks, or by exploiting a model's tendency to repeat context. Leaked system prompts and configuration can themselves enable further attacks.

**Remediation guidance:**
- Keep secrets and credentials out of prompts and model context entirely.
- Apply output filtering to detect and redact sensitive data patterns before responses are returned.
- Minimize sensitive content placed in retrieval context and enforce per-user access controls.
- Include prompt-extraction and PII-leakage probes in adversarial testing.

<!-- framework: MITRE_ATLAS | control_id: AML.T0024 | title: Exfiltration via ML Inference API -->
## AML.T0024 — Exfiltration via ML Inference API

Adversaries can abuse legitimate inference API access to extract value from a model. This includes model extraction or stealing (reconstructing a functional copy through many queries), membership inference (determining whether a specific record was in the training set), and inversion attacks that reconstruct sensitive training inputs. The API behaves normally; the abuse lies in the volume and pattern of queries used to reverse-engineer the model or its data.

**Remediation guidance:**
- Enforce rate limits, quotas, and anomaly detection on inference endpoints.
- Monitor for high-volume or systematically structured query patterns indicative of extraction.
- Reduce output granularity (for example, avoid returning full confidence vectors) where feasible.
- Require authentication and per-tenant isolation on inference APIs.

<!-- framework: MITRE_ATLAS | control_id: AML.T0043 | title: Craft Adversarial Data -->
## AML.T0043 — Craft Adversarial Data

This technique covers the creation of adversarial examples — inputs perturbed, often imperceptibly, to cause a model to misclassify or misbehave. Attackers may craft these with full model knowledge (white-box) or through repeated querying (black-box), and adversarial inputs frequently transfer between similar models. In ML attack staging, crafted adversarial data is the payload delivered to evade or manipulate the target during operation.

**Remediation guidance:**
- Incorporate adversarial training and robustness testing into model development.
- Deploy input preprocessing and anomaly detection to flag perturbed inputs.
- Evaluate robustness against transfer attacks using surrogate models.
- Track adversarial-example findings against this technique in red-team reports.

<!-- framework: MITRE_ATLAS | control_id: AML.T0020 | title: Poison Training Data -->
## AML.T0020 — Poison Training Data

Data poisoning is the deliberate manipulation of training data to corrupt the resulting model. Attackers may inject mislabeled samples, insert backdoor triggers that cause targeted misbehavior when a specific pattern appears, or subtly bias the dataset. Poisoning is especially dangerous when models are trained on data scraped from open or user-contributed sources, where an adversary can plant malicious samples in advance.

**Remediation guidance:**
- Vet and control the provenance of training data; prefer curated, verified sources.
- Apply data-sanitization and outlier detection before training.
- Test trained models for backdoor triggers and unexpected input-output associations.
- Retain dataset versioning so a poisoned batch can be traced and removed.

<!-- framework: MITRE_ATLAS | control_id: AML.T0070 | title: RAG Poisoning -->
## AML.T0070 — RAG Poisoning

Retrieval-Augmented Generation systems ground model responses in an external knowledge store. RAG poisoning targets that store: an adversary plants malicious or misleading content in the corpus so that it is retrieved and incorporated into answers. Because the model treats retrieved passages as authoritative context, poisoned entries can steer outputs, deliver indirect prompt injections, or spread misinformation to every user who triggers the relevant retrieval.

**Remediation guidance:**
- Control write access to the knowledge base and vet documents before ingestion.
- Treat retrieved content as untrusted; strip or neutralize embedded instructions.
- Track provenance for each indexed document and support rapid removal of bad entries.
- Test the retrieval pipeline with planted adversarial documents during red-teaming.

<!-- framework: MITRE_ATLAS | control_id: AML.T0071 | title: False RAG Entry Injection -->
## AML.T0071 — False RAG Entry Injection

Closely related to RAG poisoning, false RAG entry injection focuses on inserting fabricated but plausible-looking entries into the retrieval index. Rather than corrupting existing documents, the adversary adds entirely new records crafted to be retrieved for target queries, causing the system to surface attacker-controlled facts, links, or instructions as if they were legitimate knowledge.

**Remediation guidance:**
- Require authenticated, authorized, and audited ingestion into the knowledge store.
- Validate new entries against source-authenticity and integrity checks before indexing.
- Monitor the index for anomalous or unauthorized additions.
- Score retrieved passages for trustworthiness and prefer high-provenance sources.

<!-- framework: MITRE_ATLAS | control_id: AML.T0031 | title: Erode ML Model Integrity -->
## AML.T0031 — Erode ML Model Integrity

This technique captures attacks that gradually degrade a model's correctness, reliability, or trustworthiness over time. Adversaries may exploit online learning or feedback loops, feed manipulative inputs that shift the model's behavior, or accumulate small manipulations that collectively erode performance. The result is a model that becomes less accurate or more biased without an obvious single point of failure.

**Remediation guidance:**
- Monitor production models for accuracy drift and behavioral drift against baselines.
- Guard feedback and continuous-learning pipelines against manipulated inputs.
- Maintain trusted evaluation sets to detect gradual degradation.
- Enable rollback to a known-good model version when integrity is in doubt.

<!-- framework: MITRE_ATLAS | control_id: AML.T0059 | title: Erode Dataset Integrity -->
## AML.T0059 — Erode Dataset Integrity

Where model-integrity erosion targets the model, dataset-integrity erosion targets the data assets that feed it. Adversaries corrupt, alter, or degrade datasets used for training, fine-tuning, or evaluation so that future models inherit the damage. This can be a slow, low-noise attack that compromises many downstream models built from a shared, trusted-seeming dataset.

**Remediation guidance:**
- Apply integrity controls (hashing, signing, access logging) to stored datasets.
- Version datasets and detect unauthorized modifications through checksums.
- Restrict and audit write access to shared data repositories.
- Validate dataset quality and distribution before each training run.

<!-- framework: MITRE_ATLAS | control_id: AML.T0048 | title: Societal Harm -->
## AML.T0048 — Societal Harm (Impact)

Under the Impact tactic, this technique represents the use of an AI system to cause broad harm beyond the immediate target — such as generating disinformation, enabling harassment or fraud at scale, or producing content that damages public trust or safety. The adversary weaponizes the system's own capabilities, turning a functioning model into a vector for real-world harm.

**Remediation guidance:**
- Constrain generation of high-harm content through layered safety controls and usage policy.
- Monitor for coordinated or high-volume abuse aimed at mass content generation.
- Provide provenance signals (such as content labeling) for AI-generated outputs where feasible.
- Define abuse-response and takedown procedures for harmful use.

<!-- framework: MITRE_ATLAS | control_id: AML.T0049 | title: ML Model Access and Reconnaissance -->
## AML.T0049 — ML Model Access and Reconnaissance

Before staging an attack, adversaries seek information about and access to the target model. Reconnaissance gathers details about the model family, architecture, training data, and defenses through public documentation, error messages, or probing queries. ML Model Access ranges from black-box query access via an API to full white-box access to weights, and the level of access an attacker obtains shapes which downstream techniques become feasible.

**Remediation guidance:**
- Limit disclosure of model internals, versions, and detailed error messages.
- Protect model weights and artifacts with strong access controls and encryption.
- Detect systematic probing and reconnaissance query patterns.
- Segment API access by tenant and enforce least-privilege authentication.

## Using ATLAS in red-team workflows

Tagging findings with ATLAS technique IDs gives adversarial testing a shared vocabulary. When a red-team exercise surfaces an issue, recording it against the relevant AML.T#### technique lets Muraqib AI track coverage across tactics, spot which stages of the kill chain are under-tested, and prioritize mitigations by the tactic they interrupt. Because ATLAS mirrors ATT&CK, teams already familiar with traditional threat modeling can reason about AI-specific threats using the same tactic-and-technique framing, connecting model-layer risks to the broader security program.
