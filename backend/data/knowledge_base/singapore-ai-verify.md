# Singapore AI Verify Testing Framework and Toolkit

AI Verify is Singapore's voluntary AI governance testing framework and software toolkit, developed by the Infocomm Media Development Authority (IMDA) together with the Personal Data Protection Commission (PDPC). It translates the country's Model AI Governance Framework into a set of testable governance principles, letting organisations run technical tests and process checks against their AI systems and generate standardised testing reports. In 2025 the framework and toolkit were expanded to address generative AI and large language models, drawing on the companion Model AI Governance Framework for Generative AI and the Project Moonshot / Global AI Assurance testing lines.

AI Verify does not certify that a system is "ethical" or define pass/fail thresholds. Instead it produces objective, reproducible evidence about how a system behaves against each principle, which the deploying organisation, its auditors, and its regulators can interpret. For Muraqib AI audits, the AI Verify testing report is treated as primary audit evidence: it demonstrates that the required tests were actually run, records the inputs and configuration used, and captures the measured outcomes for transparency, fairness, robustness and the other principles below.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: TRANSPARENCY | title: Transparency testing -->
## Transparency

Transparency requires that the organisation deploying an AI system is open about the fact that AI is being used, what it is used for, and what its known limitations are. AI Verify checks this largely through process checks: documented disclosures to affected individuals, published information about the system's purpose and data sources, and clarity on where AI-assisted decisions occur. The aim is to ensure stakeholders are never unknowingly subject to an automated system.

Practically, transparency evidence includes user-facing notices, model or system cards, and internal documentation that a reviewer can trace from claim to artefact. A gap here usually means the system works but its existence or scope has not been communicated to the people it affects.

**Remediation guidance**
- Publish a plain-language notice stating that AI is used, its purpose, and its limitations.
- Maintain a model or system card describing intended use, data sources, and known constraints.
- Add UI indicators wherever a decision or output is AI-generated or AI-assisted.
- Keep a versioned register mapping each transparency claim to its supporting document.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: EXPLAINABILITY | title: Explainability of model outputs -->
## Explainability

Explainability tests whether the reasons behind a model's output can be understood by relevant stakeholders. AI Verify's technical tests apply established interpretability methods such as SHAP-style feature attribution to reveal which input features most influenced a prediction, and can compare global feature importance against individual-case explanations.

The goal is not a single "correct" explanation but evidence that the organisation can articulate, at an appropriate level of detail, why the system produced a given result. This supports contestability, debugging, and downstream human review.

**Remediation guidance**
- Integrate a feature-attribution method (for example SHAP or LIME) into the inference pipeline.
- Produce both global feature-importance summaries and per-decision local explanations.
- Store explanation artefacts alongside decisions so they can be retrieved on request.
- Validate that explanations are intelligible to the intended audience, not only to data scientists.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: REPEATABILITY | title: Repeatability and reproducibility -->
## Repeatability and Reproducibility

Repeatability asks whether the same system, given the same inputs and configuration, produces consistent results; reproducibility extends this to independent teams or environments recreating those results. AI Verify tests this by re-running the model across identical and controlled inputs and measuring the consistency of outputs, which is a precondition for trusting any other test result.

Weak repeatability often points to uncontrolled randomness, unpinned dependencies, or hidden state. For generative models a degree of variability is expected, so testing focuses on controlling sampling parameters and documenting the sources of non-determinism.

**Remediation guidance**
- Pin model versions, random seeds, and dependency versions for every test run.
- Record full configuration (temperature, top-k/top-p, hardware) with each result.
- Automate a reproducibility check that re-runs a fixed input set and flags drift.
- Document expected variance ranges for non-deterministic generative components.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: SAFETY | title: Safety and harm prevention -->
## Safety

Safety concerns whether the system is designed and monitored so that potential harms are identified, minimised, and kept within acceptable bounds throughout its lifecycle. AI Verify uses process checks to confirm that a risk assessment was performed, that harmful failure modes were catalogued, and that monitoring and incident-response procedures exist in production.

Safety is treated as continuous rather than a one-time gate: the organisation should be able to show that it detects degradation and can intervene before harm materialises.

**Remediation guidance**
- Conduct and document a lifecycle risk assessment covering foreseeable harms.
- Define acceptable-risk thresholds and the monitoring metrics that track them.
- Establish an incident-response runbook with clear escalation and rollback steps.
- Log production anomalies and review them against the catalogued failure modes.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: SECURITY | title: Security of the AI system -->
## Security

Security testing verifies that the AI system and its data are protected against unauthorised access, tampering, and adversarial manipulation. This spans conventional information-security controls (access management, encryption, secure deployment) as well as AI-specific threats such as model theft, data poisoning, and evasion attacks.

AI Verify treats security largely through process checks aligned with recognised security standards, ensuring the AI system inherits the organisation's broader security posture rather than sitting outside it.

**Remediation guidance**
- Apply access controls, encryption in transit and at rest, and secrets management to models and data.
- Test resistance to data poisoning and adversarial evasion inputs.
- Protect model artefacts and endpoints against extraction and unauthorised copying.
- Include AI assets in vulnerability management and penetration-testing scope.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: ROBUSTNESS | title: Robustness under stress -->
## Robustness

Robustness tests whether the system continues to perform reliably when inputs deviate from the training distribution, including noisy, corrupted, or deliberately perturbed data. AI Verify applies technical tests that introduce controlled perturbations and measure how much performance degrades, giving a quantitative view of the system's resilience.

A robust system fails gracefully and predictably rather than collapsing or behaving erratically under stress. Poor robustness scores signal that the model is over-fitted to clean conditions unlikely to hold in deployment.

**Remediation guidance**
- Run perturbation and stress tests spanning noise, distribution shift, and edge cases.
- Track performance degradation curves and set minimum acceptable thresholds.
- Add input validation and out-of-distribution detection at inference time.
- Retrain or augment data where robustness gaps concentrate in specific input regions.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: FAIRNESS | title: Fairness and non-discrimination -->
## Fairness

Fairness testing examines whether the system produces systematically different outcomes across groups defined by sensitive attributes such as age, gender, or ethnicity. AI Verify computes group fairness metrics (for example differences in selection rate, true-positive rate, or false-positive rate) so the organisation can decide whether observed disparities are justified and acceptable.

The framework does not impose one universal fairness definition; it requires the organisation to select relevant sensitive attributes and fairness metrics, justify that choice, and measure against it transparently.

**Remediation guidance**
- Identify sensitive attributes relevant to the use case and document the rationale.
- Compute multiple group-fairness metrics rather than relying on a single measure.
- Investigate and record the cause of any material disparity before deploying.
- Apply mitigation (reweighting, threshold adjustment, or data correction) and re-test.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: DATA-GOVERNANCE | title: Data governance and quality -->
## Data Governance

Data governance covers how training and operational data is sourced, labelled, secured, and managed for quality and lawful use. AI Verify's process checks confirm that data lineage is documented, that consent and privacy obligations under the PDPA are respected, and that data quality issues which could bias or degrade the model are controlled.

Because model behaviour is downstream of data, this control underpins fairness, robustness, and safety alike. Auditors look for a traceable path from raw source to training set.

**Remediation guidance**
- Maintain a data inventory recording source, licence, consent basis, and lineage.
- Document labelling procedures and measure inter-annotator quality where relevant.
- Screen datasets for quality defects, duplication, and representational gaps.
- Enforce retention, minimisation, and access policies consistent with the PDPA.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: ACCOUNTABILITY | title: Accountability and internal governance -->
## Accountability

Accountability requires clear internal ownership for the AI system across its lifecycle, so that responsibility for decisions, monitoring, and remediation is never ambiguous. AI Verify verifies through process checks that governance roles are assigned, that oversight bodies exist, and that decisions are documented and auditable.

This control is what makes the other principles enforceable: without named owners and records, tests and policies cannot be sustained. Evidence typically includes a governance charter, a RACI matrix, and decision logs.

**Remediation guidance**
- Assign named owners for the model, its data, and its production monitoring.
- Establish an oversight or review body with a defined mandate and cadence.
- Keep auditable records of key decisions, approvals, and exceptions.
- Define escalation paths for issues raised by monitoring or affected individuals.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: HUMAN-AGENCY | title: Human agency and oversight -->
## Human Agency and Oversight

This principle ensures that humans retain meaningful control over AI systems and can intervene, override, or disengage them where appropriate. AI Verify's process checks confirm that the degree of human involvement matches the risk of the decision, ranging from human-in-the-loop review for high-stakes cases to human-on-the-loop monitoring for lower-risk automation.

The intent is to prevent unchecked automation of consequential decisions and to preserve human responsibility. Evidence includes documented oversight designs and records showing that override mechanisms are usable in practice.

**Remediation guidance**
- Map each use case to an appropriate oversight model (in-the-loop, on-the-loop, or out-of-the-loop).
- Provide reviewers with the context and explanations needed to override outputs meaningfully.
- Implement and test a reliable mechanism to pause or disable the system.
- Log human interventions and review whether oversight is exercised in practice.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: INCLUSIVE-GROWTH | title: Inclusive growth and societal benefit -->
## Inclusive Growth and Societal Benefit

Inclusive growth asks whether the AI system is directed toward broadly beneficial outcomes and avoids concentrating harm on vulnerable or under-represented groups. AI Verify addresses this through process checks that prompt the organisation to consider societal and environmental impact, accessibility, and the distribution of benefits and burdens.

While less quantitative than the technical tests, this control keeps the deployment aligned with Singapore's policy goal that AI serve people and the economy inclusively rather than narrowly.

**Remediation guidance**
- Document the intended societal benefit and the groups the system is meant to serve.
- Assess accessibility so the system does not exclude users with disabilities or low digital literacy.
- Consider environmental cost (for example compute footprint) in deployment decisions.
- Review whether benefits and burdens fall disproportionately on any group.

<!-- framework: SINGAPORE_AI_VERIFY | control_id: ROBUSTNESS-GENAI | title: Generative AI specific testing -->
## Generative AI Specific Testing

The 2025 update adds testing tailored to generative AI and large language models, reflecting risks that classical metrics do not capture: hallucination, toxic or unsafe content, prompt injection, data leakage, and inconsistent behaviour under adversarial prompting. AI Verify's generative-AI line, supported by red-teaming and benchmarking work under Project Moonshot, evaluates models against curated prompt sets and safety benchmarks and records the results as evidence.

Because generative outputs are open-ended, this control emphasises adversarial testing and content-safety evaluation rather than fixed accuracy scores, and pairs automated benchmarks with structured human red-teaming.

**Remediation guidance**
- Run red-team prompt suites covering jailbreaks, prompt injection, and unsafe content generation.
- Measure hallucination and factuality against reference benchmarks for the domain.
- Test for training-data leakage and sensitive-information disclosure in outputs.
- Add content filters and guardrails, then re-test to confirm they are not trivially bypassed.
