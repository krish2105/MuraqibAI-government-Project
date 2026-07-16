# EU Artificial Intelligence Act

The European Union's Artificial Intelligence Act is a comprehensive, risk-based regulatory framework governing the development, placement on the market, and use of AI systems within the EU. Rather than regulating every AI system identically, the Act sorts systems into risk tiers and applies obligations proportionate to the level of risk each system poses to health, safety, and fundamental rights. This document summarizes the key risk tiers and the core obligations for high-risk systems, general-purpose AI models, and transparency, restated in practical terms for audit and remediation.

The compliance burden falls primarily on providers (those who develop and place systems on the market) but also reaches deployers, importers, and distributors depending on their role.

---

<!-- framework: EU_AI_ACT | control_id: EU-AI-ACT-RISK-TIERS | title: Risk tier classification -->
## Risk Tier Classification

The Act divides AI systems into four broad categories. Prohibited practices are those deemed to pose an unacceptable risk and are banned outright — examples include social scoring by public authorities, manipulative techniques that materially distort behavior to cause harm, and certain forms of untargeted biometric surveillance. High-risk systems are permitted but heavily regulated; they include AI used in areas such as critical infrastructure, education, employment, essential services, law enforcement, and biometric identification. Limited-risk systems, such as chatbots and generative content tools, carry transparency obligations so users know they are interacting with AI. Minimal-risk systems face no additional obligations beyond existing law.

Correctly classifying a system is the first compliance step, because the entire obligation set flows from the tier. Misclassification — especially treating a high-risk system as limited-risk — is a foundational failure that invalidates downstream compliance.

Remediation guidance:
- Classify every AI system against the Act's tier definitions and record the rationale.
- Screen all use cases against the prohibited-practices list before any development begins.
- Re-classify when the purpose, capabilities, or deployment context of a system changes.
- Retain classification evidence for regulators and internal audit.

---

<!-- framework: EU_AI_ACT | control_id: EU-AI-ACT-ART9 | title: Risk management system for high-risk AI -->
## Article 9 — Risk Management System

High-risk AI systems must have a risk management system that operates continuously across the entire lifecycle, not as a one-time exercise. This system must identify and analyze the known and foreseeable risks the system poses to health, safety, and fundamental rights, estimate the risks arising from intended use and reasonably foreseeable misuse, and adopt targeted measures to reduce them. Residual risks must be judged acceptable, and the system must be tested against defined metrics to confirm that mitigations work. The process is iterative: as new risks emerge through testing or post-market monitoring, the risk management system must be updated.

This article is the backbone of high-risk compliance because it links every other obligation — data quality, transparency, oversight, robustness — to a documented risk rationale.

Remediation guidance:
- Establish a lifecycle-long, documented risk management process for each high-risk system.
- Analyze risks from both intended use and foreseeable misuse, including vulnerable groups.
- Define and test mitigation measures, and justify why residual risk is acceptable.
- Update the risk analysis on a recurring basis and after post-market signals.

---

<!-- framework: EU_AI_ACT | control_id: EU-AI-ACT-ART10 | title: Data and data governance -->
## Article 10 — Data and Data Governance

High-risk AI systems that use data to train models must be built on training, validation, and testing datasets that meet quality criteria. The datasets should be relevant, sufficiently representative, and to the best extent possible free of errors and complete for the intended purpose. Data governance practices must address how data is collected, its origin, the assumptions behind it, and examination for possible biases that could lead to discrimination or affect fundamental rights. Where necessary to detect and correct bias, the Act permits processing of special categories of personal data under strict safeguards.

The goal is to ensure that the data underlying a high-risk system does not silently encode the very harms the Act seeks to prevent. Poor data governance is a common root cause of downstream fairness and accuracy failures.

Remediation guidance:
- Document dataset provenance, collection methods, and the assumptions behind each dataset.
- Assess datasets for representativeness relative to the people the system will affect.
- Examine data for biases and apply corrective measures where discrimination risk exists.
- Implement data quality controls and record known gaps and their potential impact.

---

<!-- framework: EU_AI_ACT | control_id: EU-AI-ACT-ART13 | title: Transparency and provision of information to deployers -->
## Article 13 — Transparency and Information Provision

High-risk AI systems must be designed so that their operation is sufficiently transparent to enable deployers to interpret outputs and use the system appropriately. Providers must supply clear, comprehensive instructions for use that cover the system's intended purpose, its level of accuracy and known limitations, the conditions that could lead to risks, the human oversight measures in place, and the expected lifetime and maintenance needs. This transparency is aimed at the deployer — the organization operating the system — so that it can integrate and supervise the system responsibly.

Insufficient documentation leaves deployers unable to judge when to trust an output or when human intervention is required, which undermines every downstream safeguard.

Remediation guidance:
- Produce instructions for use covering purpose, accuracy, limitations, and risk conditions.
- Document required human oversight measures and how to act on system outputs.
- State performance metrics and the conditions under which they hold or degrade.
- Keep the documentation versioned and updated as the system evolves.

---

<!-- framework: EU_AI_ACT | control_id: EU-AI-ACT-ART14 | title: Human oversight of high-risk AI -->
## Article 14 — Human Oversight

High-risk AI systems must be designed to allow effective oversight by natural persons during their period of use. The oversight measures must enable humans to understand the system's capabilities and limitations, remain aware of the tendency to over-rely on automated output (automation bias), correctly interpret the system's output, decide not to use it or to override it, and intervene or stop the system through a defined mechanism. For certain biometric systems, the Act requires that no action be taken on the basis of the system's identification unless separately verified by at least two competent persons.

Human oversight is not a checkbox; it must be genuinely actionable. An operator who cannot understand or override the system does not provide meaningful oversight.

Remediation guidance:
- Build interfaces that surface confidence, limitations, and the basis for each output.
- Provide a reliable mechanism to override, halt, or ignore the system's output.
- Train overseers on the system's limits and on the risk of automation bias.
- For high-stakes identifications, require independent human verification before action.

---

<!-- framework: EU_AI_ACT | control_id: EU-AI-ACT-ART15 | title: Accuracy, robustness, and cybersecurity -->
## Article 15 — Accuracy, Robustness, and Cybersecurity

High-risk AI systems must achieve an appropriate level of accuracy, robustness, and cybersecurity, and perform consistently in those respects throughout their lifecycle. Accuracy levels and the relevant metrics must be declared in the accompanying documentation. Robustness requires resilience against errors, faults, and inconsistencies, including those arising from interactions with people or other systems, with technical redundancy where appropriate. Cybersecurity requires protection against attempts to exploit vulnerabilities specific to AI, such as data poisoning, model poisoning, adversarial examples, and attacks that manipulate inputs to cause the model to make mistakes.

This article recognizes that AI systems face a threat surface that traditional software does not, and it obliges providers to defend against those AI-specific attacks explicitly.

Remediation guidance:
- Declare accuracy metrics and validate them against representative and edge-case data.
- Harden the system against data poisoning, model poisoning, and adversarial inputs.
- Build in redundancy and graceful degradation for fault and inconsistency handling.
- Test resilience continuously and patch AI-specific vulnerabilities as they emerge.

---

<!-- framework: EU_AI_ACT | control_id: EU-AI-ACT-ART50 | title: Transparency obligations for certain AI systems -->
## Article 50 — Transparency Obligations to Users

Article 50 imposes transparency duties on certain AI systems regardless of risk tier, focused on ensuring people know when they are interacting with or exposed to AI. Systems that interact directly with people, such as chatbots, must inform users that they are dealing with an AI unless it is obvious. Providers of generative AI must ensure that synthetic audio, image, video, or text content is marked in a machine-readable way as artificially generated or manipulated. Deployers who use AI to generate deepfakes or AI-produced text on matters of public interest must disclose that the content is artificial. These duties are aimed at preventing deception and enabling informed engagement.

Remediation guidance:
- Disclose AI interaction to users in chatbots and conversational interfaces.
- Mark AI-generated media with machine-readable provenance signals (for example, watermarking or content credentials).
- Label deepfakes and AI-generated public-interest text as artificial.
- Verify disclosures survive downstream processing and remain visible to end users.

---

<!-- framework: EU_AI_ACT | control_id: EU-AI-ACT-GPAI | title: General-purpose AI model obligations -->
## General-Purpose AI (GPAI) Model Obligations

The Act imposes a distinct set of obligations on providers of general-purpose AI models — foundation models that can be adapted to many tasks. All GPAI providers must maintain up-to-date technical documentation, provide information to downstream developers who build on the model, put in place a policy to respect EU copyright law, and publish a sufficiently detailed summary of the content used for training. Models judged to pose systemic risk, typically the most capable ones, face heightened duties including model evaluation and adversarial testing, systemic-risk assessment and mitigation, incident tracking and reporting, and adequate cybersecurity protection.

These obligations recognize that risk in the AI supply chain often originates upstream, in the base model, and that downstream deployers depend on the model provider for critical safety information.

Remediation guidance:
- Maintain technical documentation and downstream integration information for the model.
- Publish a summary of training data content and implement an EU copyright compliance policy.
- For systemic-risk models, run model evaluations and adversarial testing before release.
- Track, document, and report serious incidents, and maintain strong cybersecurity controls.
