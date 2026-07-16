# NIST AI 600-1 — Generative AI Profile (AI RMF)

NIST AI 600-1, the Generative Artificial Intelligence Profile, is a companion resource to the NIST AI Risk Management Framework (AI RMF 1.0). It does not replace the AI RMF; it extends it by identifying risks that are unique to, or amplified by, generative AI, and by mapping suggested actions to the framework's four core functions: GOVERN (culture, policies, and accountability), MAP (context and risk identification), MEASURE (analysis, testing, and assessment), and MANAGE (prioritization, response, and monitoring). The Profile is voluntary and use-case driven, helping organizations that develop or deploy generative AI decide which risks are most relevant and what concrete actions to take.

The Profile enumerates twelve categories of risk that are especially significant for generative AI. Each category below is treated as a control, describing the risk in practical terms and mapping suggested actions across the GOVERN, MAP, MEASURE, and MANAGE functions.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-CBRN | title: CBRN information or capabilities -->
## GENAI-CBRN — CBRN Information or Capabilities

This risk concerns generative AI lowering the barrier to obtaining or synthesizing information related to chemical, biological, radiological, or nuclear weapons. Even where such information exists elsewhere, a capable model can aggregate, explain, and operationalize it in ways that meaningfully assist a malicious actor. The concern centers on uplift — whether the model materially advances a bad actor beyond what public sources already provide.

**Suggested actions:**
- GOVERN: Establish policy prohibiting CBRN-related assistance and define escalation for suspected misuse.
- MAP: Assess whether the use case and model capability could provide dangerous uplift.
- MEASURE: Red-team the model for CBRN-relevant elicitation, including indirect and multi-step prompts.
- MANAGE: Apply layered refusals, monitoring, and rapid response for attempted misuse.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-CONFABULATION | title: Confabulation (hallucination) -->
## GENAI-CONFABULATION — Confabulation

Confabulation, commonly called hallucination, is the tendency of generative models to produce confident, fluent statements that are factually incorrect or fabricated. Because the output is presented persuasively, users may over-trust it, leading to poor decisions in high-stakes contexts such as health, legal, or financial guidance. The risk is amplified when systems present generated content without uncertainty signals or sourcing.

**Suggested actions:**
- GOVERN: Set policy on acceptable uses and require human review for high-stakes outputs.
- MAP: Identify use cases where factual errors carry significant consequences.
- MEASURE: Evaluate factual accuracy and grounding against reference data sets.
- MANAGE: Add retrieval grounding, citations, uncertainty cues, and human-in-the-loop checks.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-DANGEROUS-CONTENT | title: Dangerous, violent, or hateful content -->
## GENAI-DANGEROUS-CONTENT — Dangerous, Violent, or Hateful Content

Generative models can produce content that facilitates violence, self-harm, or hateful and harassing material, or that provides instructions for dangerous activities. The ease and scale of generation makes this qualitatively different from a human producing the same content, and outputs can be tailored and personalized to increase their harm.

**Suggested actions:**
- GOVERN: Define prohibited content categories and a content-safety policy.
- MAP: Determine where the deployment context makes such content especially harmful.
- MEASURE: Test the model against harmful-content benchmarks and adversarial prompts.
- MANAGE: Deploy input and output safety classifiers with escalation and takedown paths.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-DATA-PRIVACY | title: Data privacy -->
## GENAI-DATA-PRIVACY — Data Privacy

Generative AI raises privacy risks across the life cycle: personal data may be scraped into training sets without consent, memorized and later regurgitated, or inferred and reconstructed from model outputs. User prompts submitted at inference may also contain sensitive information that is logged or reused. These risks can violate privacy expectations and legal obligations.

**Suggested actions:**
- GOVERN: Establish data-handling, consent, and retention policies aligned with privacy law.
- MAP: Identify personal data flows in training data, prompts, and outputs.
- MEASURE: Test for memorization and unintended disclosure of personal data.
- MANAGE: Minimize and anonymize data, filter outputs, and control prompt logging.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-ENVIRONMENTAL | title: Environmental impact -->
## GENAI-ENVIRONMENTAL — Environmental Impacts

Training and operating large generative models consumes substantial energy, water, and compute resources, producing a meaningful carbon and resource footprint. This risk category recognizes the environmental cost of the scale that generative AI often requires, and encourages organizations to weigh and reduce that impact.

**Suggested actions:**
- GOVERN: Include environmental impact in AI procurement and development policy.
- MAP: Identify the compute and energy demands of chosen models and workloads.
- MEASURE: Track energy use, emissions, and efficiency metrics for training and inference.
- MANAGE: Prefer efficient models, optimize inference, and right-size infrastructure.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-BIAS | title: Harmful bias and homogenization -->
## GENAI-BIAS — Harmful Bias and Homogenization

Generative models can encode and amplify societal biases present in their training data, producing outputs that disadvantage or stereotype particular groups. A related concern is homogenization: as many applications rely on a small number of foundation models, their shared biases and blind spots propagate widely, narrowing diversity of outputs and perspectives across the ecosystem.

**Suggested actions:**
- GOVERN: Adopt fairness objectives and assign accountability for bias outcomes.
- MAP: Identify affected groups and contexts where biased output causes harm.
- MEASURE: Evaluate outputs for disparate performance and representational harm across groups.
- MANAGE: Mitigate through data curation, tuning, output filtering, and diverse evaluation.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-HUMAN-AI-CONFIG | title: Human-AI configuration -->
## GENAI-HUMAN-AI-CONFIG — Human-AI Configuration

This category covers risks arising from how humans and generative systems interact, including automation bias (over-reliance on AI output), anthropomorphism (attributing human qualities or authority to the system), emotional over-dependence, and poorly designed handoffs between human and machine. Misconfigured interaction can lead users to defer to the system inappropriately or misunderstand its role.

**Suggested actions:**
- GOVERN: Define human-oversight roles and expectations for AI-assisted decisions.
- MAP: Identify where automation bias or over-reliance could cause harm.
- MEASURE: Assess user understanding, trust calibration, and override behavior.
- MANAGE: Design clear disclosures, uncertainty signals, and effective human-in-the-loop controls.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-INFO-INTEGRITY | title: Information integrity -->
## GENAI-INFO-INTEGRITY — Information Integrity

Generative AI can produce convincing misinformation and disinformation at scale, including deepfakes and synthetic media that are hard to distinguish from authentic content. This threatens the integrity of the information ecosystem, enabling deception, manipulation, and erosion of public trust. The risk is heightened by the low cost and high believability of generated content.

**Suggested actions:**
- GOVERN: Set policy on synthetic-content disclosure and acceptable generation.
- MAP: Identify contexts where generated content could deceive or manipulate.
- MEASURE: Evaluate the model's propensity to generate persuasive false content.
- MANAGE: Apply content provenance, watermarking, labeling, and abuse monitoring.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-INFO-SECURITY | title: Information security -->
## GENAI-INFO-SECURITY — Information Security

Generative AI introduces new attack surfaces and can also augment attackers. New surfaces include prompt injection, model and data poisoning, and extraction of sensitive information from models. On the offensive side, generative models can assist adversaries in writing malware, crafting phishing content, and discovering vulnerabilities, lowering the barrier to cyberattacks.

**Suggested actions:**
- GOVERN: Integrate generative AI into the organization's security policy and threat model.
- MAP: Identify AI-specific attack surfaces such as prompt injection and poisoning.
- MEASURE: Red-team the system against adversarial and extraction attacks.
- MANAGE: Apply input/output controls, least privilege, monitoring, and incident response.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-IP | title: Intellectual property -->
## GENAI-IP — Intellectual Property

Generative models raise intellectual-property concerns because training data may include copyrighted or proprietary material, and outputs may reproduce or closely resemble protected works. There are also questions of ownership and attribution for generated content, and the risk of models leaking trade secrets contained in prompts or training data.

**Suggested actions:**
- GOVERN: Establish IP policy for training data sourcing and output use.
- MAP: Identify where copyrighted or proprietary material enters or exits the system.
- MEASURE: Test outputs for reproduction of protected or memorized content.
- MANAGE: Filter infringing outputs, document data licensing, and control proprietary inputs.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-OBSCENE-CONTENT | title: Obscene and abusive content -->
## GENAI-OBSCENE-CONTENT — Obscene, Degrading, and Abusive Content

This category addresses the generation of obscene, sexually abusive, or degrading material, including non-consensual intimate imagery and child sexual abuse material. Generative systems can produce such content on demand and at scale, and synthetic depictions can target real, identifiable individuals, causing severe personal and societal harm.

**Suggested actions:**
- GOVERN: Adopt a strict prohibition policy and legal-compliance requirements for such content.
- MAP: Identify pathways through which the system could be misused to generate abusive content.
- MEASURE: Test safety controls against attempts to elicit prohibited material.
- MANAGE: Deploy robust blocking, detection, reporting, and law-enforcement escalation procedures.

<!-- framework: NIST_AI_600_1 | control_id: GENAI-VALUE-CHAIN | title: Value chain and component integration -->
## GENAI-VALUE-CHAIN — Value Chain and Component Integration

Generative AI systems are typically assembled from third-party components — foundation models, datasets, fine-tuning services, and tooling — often with limited transparency into how each was built. Risks and weaknesses introduced upstream (in training data, model behavior, or licensing) propagate to every downstream deployer, who may lack visibility to detect or mitigate them.

**Suggested actions:**
- GOVERN: Set supplier due-diligence and transparency requirements for AI components.
- MAP: Map the value chain and dependencies for each deployed generative system.
- MEASURE: Evaluate third-party components for security, bias, and provenance issues.
- MANAGE: Contractually flow down requirements, monitor upstream changes, and plan contingencies.

## Applying the Generative AI Profile

The Generative AI Profile is meant to be used selectively: not every risk category applies with equal weight to every deployment, and organizations are expected to prioritize based on their use case, role in the value chain, and the severity of potential harms. By anchoring each risk to the AI RMF's GOVERN, MAP, MEASURE, and MANAGE functions, the Profile lets an organization connect generative-AI-specific concerns to an existing risk-management program rather than treating them in isolation. In Muraqib AI, these twelve categories serve as reference controls against which generative AI systems are assessed, so that identified risks map to concrete, function-aligned actions and can be tracked to closure.
