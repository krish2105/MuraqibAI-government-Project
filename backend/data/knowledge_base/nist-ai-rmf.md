# NIST AI Risk Management Framework (AI RMF 1.0)

The NIST AI Risk Management Framework is a voluntary, outcome-oriented approach for identifying, assessing, and mitigating risks across the lifecycle of artificial intelligence systems. It is organized around four core functions — GOVERN, MAP, MEASURE, and MANAGE — that work together to help organizations build AI systems that are valid, reliable, safe, secure, accountable, transparent, explainable, privacy-enhanced, and fair. The framework is designed to be flexible so that teams of any size can adapt it to their context, whether they are training foundation models, fine-tuning them, or deploying third-party systems.

This knowledge document restates the core controls in practical terms for audit and remediation purposes. Each control is tagged with a machine-parseable metadata line for ingestion into the Muraqib AI knowledge base.

---

<!-- framework: NIST_AI_RMF | control_id: GOVERN-1.1 | title: Legal and regulatory requirements -->
## GOVERN-1.1 — Legal and Regulatory Requirements

This control ensures that the organization understands, documents, and tracks the legal and regulatory obligations that apply to each AI system it builds or operates. In practice this means maintaining a living register that maps every deployed model to the statutes, sector regulations, and contractual commitments it must satisfy — for example data protection law, consumer protection rules, sector-specific safety requirements, and any jurisdiction-specific AI legislation. Because AI regulation is evolving quickly, this obligation is continuous rather than a one-time checklist. When a new model or use case is proposed, the responsible team should be able to point to the specific requirements that constrain it before development proceeds.

The intent is to prevent a situation where a model is shipped and only later discovered to violate a binding rule. Legal review should be embedded early, and the mapping should be revisited whenever the model's purpose, data sources, or deployment geography changes.

Remediation guidance:
- Build a compliance register linking each model or product to its applicable laws, standards, and contractual terms.
- Assign a named owner responsible for monitoring regulatory changes in every jurisdiction where the system operates.
- Add a legal and regulatory sign-off gate to the model release checklist.
- Re-run the mapping whenever the use case, training data provenance, or deployment region changes.

---

<!-- framework: NIST_AI_RMF | control_id: GOVERN-2.1 | title: Roles, responsibilities, and accountability -->
## GOVERN-2.1 — Roles, Responsibilities, and Accountability

This control establishes clear lines of accountability for AI risk. Every AI system should have documented ownership that specifies who is responsible for its risk decisions, who has authority to halt or roll back a deployment, and how escalation works when something goes wrong. Diffuse ownership is a common failure mode: when "everyone" owns a model, in practice no one does, and risk signals fall through the cracks. Roles should be defined across the lifecycle, including data engineers, model developers, validators, security reviewers, and the business owner who ultimately accepts residual risk.

Effective accountability also requires that the people assigned these roles have the training, authority, and resources to act. A named risk owner with no ability to block a release is accountability in name only.

Remediation guidance:
- Produce a RACI matrix covering data, development, validation, security, deployment, and monitoring for each AI system.
- Designate an accountable executive who formally accepts residual risk before production release.
- Define and document the authority to pause, roll back, or decommission a model.
- Provide role-specific AI risk training and verify completion.

---

<!-- framework: NIST_AI_RMF | control_id: GOVERN-4.1 | title: Organizational risk culture and safety-first practices -->
## GOVERN-4.1 — Organizational Risk Culture

This control focuses on cultivating a culture in which teams are encouraged to think critically about AI risk, raise concerns without fear of reprisal, and treat safety as a first-class objective rather than an afterthought. A healthy risk culture normalizes red-teaming, pre-mortems, and the reporting of near-misses. It also ensures that incentives are aligned so that shipping quickly is never rewarded at the expense of skipping validation or oversight.

Culture is difficult to audit directly, so it is usually assessed through observable artifacts: incident reporting channels, records of raised concerns, evidence that launches have been delayed for safety reasons, and whether post-incident reviews lead to real changes.

Remediation guidance:
- Establish an anonymous or low-friction channel for raising AI safety concerns.
- Conduct pre-deployment red-teaming and record findings and resolutions.
- Run blameless post-incident reviews and track resulting action items to closure.
- Review team incentives to confirm safety work is recognized and not penalized.

---

<!-- framework: NIST_AI_RMF | control_id: MAP-1.1 | title: Context and intended purpose establishment -->
## MAP-1.1 — Context and Intended Purpose

The MAP function begins by establishing the context in which an AI system will operate. This control requires teams to document the system's intended purpose, its target users, the setting of deployment, and the assumptions and limitations that bound its appropriate use. A precise statement of intended purpose is the anchor for every downstream risk decision: it defines what counts as correct behavior, what counts as misuse, and where the boundaries of validated performance lie.

Ambiguity here propagates into every later stage. A model documented only as "a customer support assistant" invites scope creep, whereas one documented as "answering billing questions for retail customers in English, not authorized to issue refunds" gives reviewers a concrete envelope to test against.

Remediation guidance:
- Write a purpose statement covering intended users, tasks, operating environment, and explicit out-of-scope uses.
- Document known limitations and the conditions under which performance is not guaranteed.
- Record the assumptions the design depends on so they can be revisited if the context shifts.
- Communicate intended-use boundaries to downstream integrators and end users.

---

<!-- framework: NIST_AI_RMF | control_id: MAP-2.3 | title: Documenting system requirements, data, and dependencies -->
## MAP-2.3 — System Requirements, Data, and Dependencies

This control requires a clear inventory of the technical building blocks of the AI system: the datasets used for training and evaluation, the pre-trained models or third-party APIs it depends on, the libraries and infrastructure it runs on, and the interfaces through which it connects to other systems. Understanding these dependencies is essential both for reproducibility and for risk analysis, because vulnerabilities and failures often originate in a component the team did not build.

For systems that rely on external foundation models or vendor APIs, this control also captures what is known — and not known — about those upstream components, including their training data provenance, licensing, and update cadence.

Remediation guidance:
- Maintain a component inventory (a machine-readable bill of materials) for models, datasets, libraries, and services.
- Record dataset provenance, licensing, and known quality or representativeness limitations.
- Track versions and update schedules for third-party models and APIs.
- Flag dependencies with unknown provenance for deeper review before production use.

---

<!-- framework: NIST_AI_RMF | control_id: MEASURE-2.3 | title: Validity, reliability, and hallucination assessment -->
## MEASURE-2.3 — Validity, Reliability, and Hallucination

This control evaluates whether the AI system produces valid and reliable outputs under the conditions it will actually face. For generative and language systems, a central concern is hallucination — confident output that is factually wrong or fabricated. Measuring validity means defining task-appropriate metrics, assembling representative test sets, and quantifying how often the system produces incorrect, unsupported, or inconsistent results. Reliability adds the dimension of consistency: the same or similar inputs should yield stable, dependable behavior over time and across runs.

For retrieval-augmented and knowledge-grounded systems, hallucination assessment should specifically test whether outputs are supported by the cited sources, and whether the system fabricates citations or facts when the knowledge base lacks an answer.

Remediation guidance:
- Define validity metrics tied to the task (factual accuracy, groundedness, citation support).
- Build representative and adversarial evaluation sets, including out-of-scope prompts.
- Measure hallucination and unsupported-claim rates, and set acceptance thresholds before release.
- Add guardrails that prefer an "I don't know" response over a confident fabrication when evidence is missing.
- Re-evaluate after model, prompt, or knowledge-base updates to catch regressions.

---

<!-- framework: NIST_AI_RMF | control_id: MEASURE-2.7 | title: Security and resilience, including prompt injection -->
## MEASURE-2.7 — Security and Resilience

This control assesses the security and resilience of the AI system against adversarial manipulation and operational stress. For language-model systems, prompt injection is a primary threat: attackers embed instructions in user input or in retrieved content that hijack the model's behavior, exfiltrate data, or bypass guardrails. Security testing must therefore go beyond traditional application security to include AI-specific attacks such as jailbreaks, indirect prompt injection through documents or web pages, and attempts to extract system prompts or training data.

Resilience is the complementary property: the system should degrade gracefully under unusual load, malformed input, or partial component failure rather than failing in unsafe or unpredictable ways.

Remediation guidance:
- Red-team the system for direct and indirect prompt injection and jailbreak techniques.
- Treat all retrieved and user-supplied content as untrusted; separate instructions from data.
- Constrain tool and action permissions so a hijacked model cannot cause high-impact effects.
- Test behavior under malformed input, high load, and dependency failure.
- Monitor production traffic for anomalous prompts and repeated bypass attempts.

---

<!-- framework: NIST_AI_RMF | control_id: MEASURE-2.11 | title: Fairness and bias evaluation -->
## MEASURE-2.11 — Fairness and Bias

This control requires measuring whether the AI system produces biased or inequitable outcomes across demographic groups or other protected categories. Bias can enter through unrepresentative training data, through proxies for protected attributes, or through feedback loops in deployment. Measurement involves selecting fairness metrics appropriate to the use case, disaggregating performance by relevant subgroups, and testing for disparate error rates, harmful stereotyping, or unequal quality of service. Fairness is context-dependent, so the definition of "fair" must be chosen deliberately and justified rather than assumed.

Because fairness trade-offs are often unavoidable, this control also expects teams to document the fairness criteria they optimized for and the trade-offs they accepted.

Remediation guidance:
- Select and justify fairness metrics suited to the use case and its stakeholders.
- Disaggregate accuracy and error rates by relevant subgroups where data permits.
- Test generative outputs for stereotyping, demeaning content, and unequal service quality.
- Document accepted fairness trade-offs and the rationale behind them.
- Re-measure fairness after retraining and monitor for drift in production.

---

<!-- framework: NIST_AI_RMF | control_id: MANAGE-1.1 | title: Risk prioritization and treatment decisions -->
## MANAGE-1.1 — Risk Prioritization and Treatment

The MANAGE function turns measurement into action. This control requires that identified risks be prioritized based on their likelihood and potential impact, and that a deliberate treatment decision be recorded for each: mitigate, transfer, avoid, or accept. Not every risk can or should be eliminated, but every material risk should be consciously handled, with the decision traceable to an accountable owner. Prioritization prevents teams from spreading effort thinly across low-impact issues while high-impact risks go unaddressed.

The output of this control is a risk treatment plan that is revisited as the system evolves and as new risks are discovered through monitoring.

Remediation guidance:
- Score identified risks by likelihood and impact and rank them accordingly.
- Record an explicit treatment decision and owner for each material risk.
- Define residual-risk acceptance criteria and require sign-off from an accountable role.
- Revisit prioritization on a schedule and whenever new risks emerge.

---

<!-- framework: NIST_AI_RMF | control_id: MANAGE-2.1 | title: Ongoing monitoring, incident response, and decommissioning -->
## MANAGE-2.1 — Monitoring, Incident Response, and Decommissioning

This control covers the operational safeguards that keep an AI system safe after deployment. It requires continuous monitoring of performance, drift, and safety signals; a defined incident response process for when the system misbehaves; and a plan for retiring the system safely when it is no longer fit for purpose. Monitoring should be tied to the metrics established in the MEASURE function so that degradation, drift, or emerging harms are detected quickly. Incident response should specify how issues are triaged, who is notified, how affected users are protected, and how fixes are validated before redeployment.

Decommissioning is frequently overlooked. A retired model may still have downstream dependencies, cached outputs, or data that must be handled responsibly, and this control ensures shutdown is planned rather than ad hoc.

Remediation guidance:
- Instrument production monitoring for accuracy, drift, safety violations, and abuse.
- Define an AI incident response runbook with triage, notification, and rollback steps.
- Set thresholds that automatically trigger review or fallback to a safe mode.
- Maintain a decommissioning plan covering dependencies, data disposition, and user communication.
- Feed incident learnings back into the GOVERN and MEASURE functions to close the loop.
