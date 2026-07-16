# UAE AI Ethics Principles and Guidelines

The United Arab Emirates has positioned itself as a global leader in artificial intelligence, and its national approach to AI governance is anchored in a set of ethics principles intended to ensure that AI is developed and deployed in a manner that is fair, accountable, transparent, explainable, robust, human-centric, and respectful of privacy, while delivering broad social and environmental benefit. These principles guide both public-sector and private-sector actors operating in the Emirates and are designed to complement the country's data protection regime. This document restates the principles in practical terms for audit and remediation, and highlights UAE-specific data protection considerations, including the treatment of the Emirates ID as sensitive personal information.

The UAE's federal personal data protection regime introduces concepts familiar from modern privacy law — lawful basis for processing, consent, purpose limitation, data minimization, cross-border transfer controls, and rights for data subjects to access, correct, and object to the processing of their information. Organizations operating in the Emirates must read these AI ethics principles together with those data protection obligations, and, where relevant, with sector-specific rules and the regulations of free zones such as the DIFC and ADGM, which maintain their own data protection frameworks. Government entities, in particular, are expected to model responsible practice, since public confidence in state use of AI underpins broader national adoption.

---

<!-- framework: UAE_AI_ETHICS | control_id: UAE-AI-FAIR | title: Fairness and non-discrimination -->
## UAE-AI-FAIR — Fairness

The fairness principle requires that AI systems treat individuals and groups equitably and do not produce discriminatory or unjust outcomes. In the UAE context, with its highly diverse, multinational population, fairness includes ensuring that systems perform well across nationalities, languages, genders, and other characteristics, and that they do not encode or amplify bias present in historical data. Fairness applies both to the data used to train models and to the decisions those models influence, particularly in sensitive areas such as employment, government services, credit, and healthcare.

Remediation guidance:
- Assess training data for representativeness across the UAE's diverse population.
- Measure and disaggregate model performance and error rates across relevant groups.
- Test for bias in high-impact decisions such as hiring, benefits, and service eligibility.
- Document fairness criteria chosen and remediate disparities before deployment.

---

<!-- framework: UAE_AI_ETHICS | control_id: UAE-AI-ACCOUNT | title: Accountability and responsibility -->
## UAE-AI-ACCOUNT — Accountability

The accountability principle establishes that clear human responsibility must exist for the outcomes of AI systems. Organizations deploying AI cannot displace responsibility onto the system itself; there must be identifiable people and bodies answerable for how a system is designed, operated, and its effects on individuals. This includes maintaining records that allow decisions to be traced and audited, and establishing mechanisms for individuals to seek redress when an AI system causes harm or produces a contested decision.

Remediation guidance:
- Assign named ownership for each AI system's risk, operation, and outcomes.
- Maintain audit trails linking significant automated decisions to their inputs and logic.
- Provide accessible channels for individuals to contest or appeal AI-driven decisions.
- Define escalation and remediation processes for AI-related harms.

---

<!-- framework: UAE_AI_ETHICS | control_id: UAE-AI-TRANSP | title: Transparency -->
## UAE-AI-TRANSP — Transparency

The transparency principle requires that the use of AI be open and disclosed, so that individuals know when AI is being used and understand, at an appropriate level, how it affects them. Transparency includes informing people when they are interacting with an AI system rather than a human, disclosing the general purpose and data practices of a system, and being clear about the role AI plays in decisions that affect individuals. Transparency builds public trust, which is central to the UAE's ambition for widespread and responsible AI adoption.

Remediation guidance:
- Disclose to users when they are interacting with or affected by an AI system.
- Publish clear, accessible descriptions of each system's purpose and data use.
- Communicate the role of AI in decisions that materially affect individuals.
- Keep transparency notices current as systems and data practices change.

---

<!-- framework: UAE_AI_ETHICS | control_id: UAE-AI-EXPLAIN | title: Explainability and interpretability -->
## UAE-AI-EXPLAIN — Explainability

The explainability principle requires that the decisions and behavior of AI systems can be understood and explained to the people they affect and to those responsible for oversight. Explainability is distinct from transparency: a system can be transparent about its existence while still being an opaque black box. This principle asks that, especially for consequential decisions, an organization be able to articulate the main factors behind an output in terms a non-expert can understand. This is essential for meaningful redress and for human overseers to judge when to trust or override the system.

Remediation guidance:
- Prefer interpretable approaches for high-stakes decisions, or add explanation tooling.
- Generate plain-language explanations of the main factors behind consequential outputs.
- Ensure human reviewers can access the rationale needed to validate or override decisions.
- Test explanations with representative users to confirm they are understandable.

---

<!-- framework: UAE_AI_ETHICS | control_id: UAE-AI-ROBUST | title: Robustness, reliability, and safety -->
## UAE-AI-ROBUST — Robustness and Safety

The robustness and safety principle requires that AI systems perform reliably, behave safely under a range of conditions, and are secure against manipulation and misuse. Systems should be tested against foreseeable failure modes, degrade gracefully rather than fail catastrophically, and be protected against adversarial attacks such as prompt injection, data poisoning, and input manipulation. Safety also encompasses ensuring that a system does not cause physical, financial, or psychological harm when operating as intended or when misused.

Remediation guidance:
- Test systems against edge cases, stress conditions, and foreseeable misuse.
- Harden against adversarial attacks including prompt injection and data poisoning.
- Design for graceful degradation and safe fallback modes on failure.
- Monitor production behavior and patch safety and security issues promptly.

---

<!-- framework: UAE_AI_ETHICS | control_id: UAE-AI-HUMAN | title: Human oversight and control -->
## UAE-AI-HUMAN — Human Oversight

The human oversight principle affirms that AI should augment human decision-making rather than replace human judgment in consequential matters, and that humans must retain meaningful control over AI systems. For decisions that significantly affect people's rights, livelihoods, or access to services, a human should be able to review, intervene in, and override the system's output. Oversight must be genuine and actionable: overseers need the information, authority, and tools to exercise real control, and should be aware of the risk of over-relying on automated outputs.

Remediation guidance:
- Keep a human in the loop for decisions that significantly affect individuals.
- Provide overseers with reliable mechanisms to intervene, override, or halt the system.
- Train operators on system limitations and the risk of automation bias.
- Log oversight actions and review whether human control is being exercised effectively.

---

<!-- framework: UAE_AI_ETHICS | control_id: UAE-AI-PRIVACY | title: Privacy and data protection -->
## UAE-AI-PRIVACY — Privacy and Data Protection

The privacy principle requires that AI systems respect individuals' privacy and handle personal data in accordance with the UAE's data protection framework. This includes lawful and fair processing, purpose limitation, data minimization, and appropriate security safeguards. Special care must be taken with sensitive personal information. The Emirates ID number, which uniquely identifies residents and links to a wide range of government and financial services, should be treated as highly sensitive PII: it must be collected only when necessary, protected with strong access controls and encryption, never exposed in logs, prompts, or model outputs, and never used as an input in ways that could enable profiling or unauthorized linkage. Systems processing personal data should support individuals' rights over their data and apply privacy-by-design from the outset.

Remediation guidance:
- Apply data minimization: collect and retain only the personal data the system needs.
- Classify the Emirates ID and similar identifiers as sensitive PII and encrypt them at rest and in transit.
- Redact or tokenize identifiers such as the Emirates ID before they reach prompts, logs, or model outputs.
- Establish a lawful basis, purpose limitation, and retention limits for all personal data processing.
- Support data subject rights and conduct privacy impact assessments for high-risk uses.

---

<!-- framework: UAE_AI_ETHICS | control_id: UAE-AI-BENEFIT | title: Social and environmental benefit -->
## UAE-AI-BENEFIT — Social and Environmental Benefit

The social and environmental benefit principle reflects the UAE's aspiration that AI serve the public good and contribute to sustainable development. AI systems should be designed and deployed with consideration for their broader impact on society, the economy, and the environment, aiming to create positive value while avoiding harm. This includes weighing the environmental cost of training and running large models, considering effects on employment and communities, and prioritizing applications that advance national goals such as improved public services, healthcare, education, and sustainability.

Remediation guidance:
- Assess the intended social benefit and potential negative externalities of each system.
- Consider and, where possible, reduce the environmental cost of training and inference.
- Evaluate impacts on affected communities and workers and mitigate foreseeable harms.
- Prioritize and document alignment with public-interest and national sustainability goals.
