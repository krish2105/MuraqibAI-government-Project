# Colorado Artificial Intelligence Act (SB 24-205)

The Colorado Artificial Intelligence Act, enacted as Senate Bill 24-205, is the first comprehensive US state law regulating high-risk artificial intelligence systems, with an effective date of 30 June 2026. Its central purpose is to protect consumers from algorithmic discrimination when AI systems are used to make, or substantially assist in making, consequential decisions. The Act allocates duties between two roles: developers, who create or substantially modify high-risk AI systems, and deployers, who put those systems into use in Colorado.

The law defines a high-risk AI system as one that acts as a substantial factor in a consequential decision. Algorithmic discrimination means an unlawful differential impact on individuals based on protected characteristics such as age, race, ethnicity, sex, disability, religion, or similar classes. Both developers and deployers owe a duty of reasonable care to protect consumers from this risk, and compliance with the Act's specific obligations creates a rebuttable presumption that reasonable care was used. The Colorado Attorney General has exclusive enforcement authority; there is no private right of action. For Muraqib AI, the Act's documentation requirements — impact assessments, risk-management programs, and disclosures — are the audit artefacts that demonstrate reasonable care.

<!-- framework: COLORADO_AI_ACT | control_id: CONSEQUENTIAL-DECISION | title: Consequential decisions in scope -->
## Consequential Decisions

The Act only regulates AI when it materially affects a "consequential decision" — one with a legal or similarly significant effect on a consumer's access to, cost of, or terms of things like employment, lending and financial services, housing, insurance, education, healthcare, legal services, and essential government services. Identifying whether a system touches one of these domains is the threshold step, because it determines whether the developer and deployer duties apply at all.

A system is in scope when it is a substantial factor in such a decision, meaning it meaningfully contributes to the outcome rather than serving a purely incidental role. Correctly scoping systems prevents both under-compliance and unnecessary burden on low-risk tools.

**Remediation guidance**
- Inventory AI systems and map each to the consequential-decision domains it touches.
- Document whether the system is a substantial factor in the decision, with rationale.
- Flag borderline systems for legal review rather than assuming they are out of scope.
- Re-assess scope whenever a system's use or decision context changes.

<!-- framework: COLORADO_AI_ACT | control_id: DEVELOPER-DUTY | title: Developer duty of reasonable care -->
## Developer Duty of Reasonable Care

Developers of high-risk AI systems must use reasonable care to protect consumers from any known or reasonably foreseeable risk of algorithmic discrimination arising from the intended uses of the system. Because developers hold the deepest knowledge of how a system was built and trained, the Act requires them to pass that knowledge downstream so deployers can meet their own obligations.

Concretely, developers must provide deployers with documentation describing the system's intended uses, known limitations, the types of data used to train it, evaluations for performance and discrimination mitigation, and guidance on appropriate use and human oversight. Meeting these obligations establishes a rebuttable presumption of reasonable care.

**Remediation guidance**
- Produce a developer disclosure package covering intended uses, limitations, and training-data types.
- Document performance evaluations and steps taken to mitigate algorithmic discrimination.
- Provide deployers with guidance on how the system should and should not be used.
- Keep disclosures versioned and update them after any substantial modification.

<!-- framework: COLORADO_AI_ACT | control_id: DEPLOYER-DUTY | title: Deployer duty of reasonable care -->
## Deployer Duty of Reasonable Care

Deployers that use a high-risk AI system to make consequential decisions must likewise use reasonable care to protect consumers from algorithmic discrimination. The deployer sits closest to the affected consumer and therefore carries obligations around ongoing governance, notice, and the handling of adverse outcomes.

To benefit from the rebuttable presumption of reasonable care, a deployer must implement a risk-management program, complete impact assessments, notify consumers, and honour their rights to explanation and correction. Smaller deployers below defined thresholds receive some narrower exemptions, but the core duty of care remains.

**Remediation guidance**
- Confirm which deployed systems are high-risk and assign an accountable owner for each.
- Stand up the risk-management program and impact-assessment process before deployment.
- Verify whether any small-business exemption applies before relying on it.
- Maintain records demonstrating ongoing reasonable care, not just point-in-time compliance.

<!-- framework: COLORADO_AI_ACT | control_id: RISK-MGMT-PROGRAM | title: Risk management policy and program -->
## Risk Management Program

Deployers must implement and maintain a risk-management policy and program that governs the use of each high-risk AI system. The program must be an iterative process, planned and executed across the system's lifecycle, that identifies, documents, and mitigates the risk of algorithmic discrimination. The Act allows the program to be sized to the deployer's scale, the nature of the system, and the sensitivity of the data involved.

Regulators and auditors expect the program to be aligned with a recognised framework such as the NIST AI Risk Management Framework or an equivalent standard. This control is the umbrella under which impact assessments, monitoring, and consumer processes operate.

**Remediation guidance**
- Adopt a written risk-management policy mapped to NIST AI RMF or an equivalent standard.
- Define recurring review cycles so the program is iterative, not one-time.
- Scale program depth to system risk, deployer size, and data sensitivity.
- Assign ownership and retain records showing the program is actively maintained.

<!-- framework: COLORADO_AI_ACT | control_id: IMPACT-ASSESSMENT | title: Impact assessment obligations -->
## Impact Assessment

Deployers must complete an impact assessment for each high-risk AI system, both before deployment and at least annually thereafter, and again within a defined window after any intentional and substantial modification. The assessment documents the system's purpose and intended use, an analysis of algorithmic-discrimination risks and the mitigation steps taken, the categories of data processed, performance metrics, and the transparency measures provided to consumers.

These assessments must be retained for at least three years and made available to the Attorney General on request. They are the single most important evidentiary artefact demonstrating that a deployer exercised reasonable care.

**Remediation guidance**
- Complete an impact assessment before go-live and refresh it at least annually.
- Trigger a new assessment within the required window after substantial modifications.
- Cover purpose, discrimination-risk analysis, data categories, metrics, and consumer safeguards.
- Retain assessments for at least three years and store them for rapid AG disclosure.

<!-- framework: COLORADO_AI_ACT | control_id: CONSUMER-NOTICE | title: Notice to consumers -->
## Consumer Notice

When a high-risk AI system is used to make, or is a substantial factor in, a consequential decision about a consumer, the deployer must notify that consumer. The notice must inform the consumer that an AI system is involved, describe the system and the nature of the decision, and provide information about how to exercise their rights under the Act.

The purpose is to remove the opacity that lets automated decisions go unnoticed and unchallenged. Notice must be delivered in plain language and, where required, in accessible and translated formats.

**Remediation guidance**
- Send a pre-decision or contemporaneous notice whenever a high-risk system is used.
- State clearly that AI is involved and describe the decision being made.
- Include instructions for exercising correction, appeal, and explanation rights.
- Provide notices in plain language and accessible, translated formats where needed.

<!-- framework: COLORADO_AI_ACT | control_id: CONSUMER-RIGHT-CORRECT | title: Right to correct and appeal -->
## Consumer Right to Correct and Appeal

Where a high-risk AI system produces a consequential decision that is adverse to the consumer, the Act grants the consumer meaningful rights: to be told the principal reasons for the decision, to correct inaccurate personal data that fed into it, and to appeal for human review where technically feasible. These rights turn the notice obligation into an actionable remedy.

Deployers must build operational processes to receive these requests, surface the relevant explanations, and route appeals to a human reviewer with authority to change the outcome. The right to human review is a core check against unaccountable automation.

**Remediation guidance**
- Provide a statement of the principal reasons behind any adverse decision.
- Offer a channel for consumers to correct inaccurate input data and re-run the decision.
- Enable human review of appeals where technically feasible, with authority to overturn.
- Track request volumes and resolution times as evidence the process functions.

<!-- framework: COLORADO_AI_ACT | control_id: TRANSPARENCY-STATEMENT | title: Public transparency statement -->
## Public Transparency Statement

Both developers and deployers must publish a public statement summarising the high-risk AI systems they have developed or deployed and how they manage the reasonably foreseeable risks of algorithmic discrimination. For deployers this is a website disclosure describing the types of high-risk systems currently in use and the nature of the information collected and used.

The statement must be kept current as the organisation's AI footprint changes. It provides the public and regulators with a baseline view of the organisation's AI use without requiring an individual request.

**Remediation guidance**
- Publish and maintain a website statement listing high-risk AI systems in use.
- Describe how foreseeable algorithmic-discrimination risks are managed.
- Update the statement whenever systems are added, retired, or substantially modified.
- Ensure developer and deployer statements remain consistent with internal documentation.

<!-- framework: COLORADO_AI_ACT | control_id: DISCLOSURE-AG | title: Disclosure of discrimination to the Attorney General -->
## Disclosure to the Attorney General

If a deployer discovers, through monitoring or otherwise, that a high-risk AI system has caused algorithmic discrimination against a consumer, it must disclose this to the Colorado Attorney General without unreasonable delay and no later than the statutory deadline after discovery. This affirmative reporting duty means organisations cannot quietly absorb discriminatory outcomes.

The Attorney General has exclusive enforcement authority and may issue rules on the form and timing of disclosures. Prompt, documented disclosure is itself evidence of good-faith reasonable care, whereas concealment undermines the rebuttable presumption entirely.

**Remediation guidance**
- Implement monitoring capable of detecting algorithmic discrimination in production.
- Define an internal escalation path that triggers AG disclosure on discovery.
- Disclose to the Attorney General within the statutory deadline after discovery.
- Retain records of the discovery, disclosure, and remediation for each incident.
