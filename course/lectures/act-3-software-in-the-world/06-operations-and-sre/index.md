---
title: Operations & SRE
readings:
  groups:
  - heading: Defining acceptable operation
    items:
    - cite: beyer2016sre
      locator: chap. 4, "Service Level Objectives"
      annotation: This chapter introduces service level indicators, objectives, and agreements. Pay particular attention
        to the engineering decisions involved in selecting indicators and establishing acceptable service levels.
      target: '[Site Reliability Engineering, Chapter 4: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/)'
  - heading: Designing operational measurement
    items:
    - cite: beyer2016sre
      locator: chap. 6, "Monitoring Distributed Systems"
      annotation: This chapter discusses the selection of operational measurements, the design of monitoring systems,
        and the conditions under which operators should be alerted. Relate these decisions to our discussion of
        observability, diagnostic capabilities, and operational margin.
      target: '[Site Reliability Engineering, Chapter 6: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)'
  - heading: Learning from operational failures
    items:
    - cite: beyer2016sre
      locator: 'chap. 15, "Postmortem Culture: Learning from Failure"'
      annotation: This chapter describes how engineering organizations investigate incidents and undertake corrective
        action. Relate these practices to our discussion of durable controls in the Failure-Aware Engineering unit.
      target: '[Site Reliability Engineering, Chapter 15: Postmortem Culture: Learning from Failure](https://sre.google/sre-book/postmortem-culture/)'
    - cite: grahamcumming2019cloudflare
      locator: the published postmortem
      annotation: Cloudflare's public postmortem explains how a firewall rule caused a global outage and what engineering
        changes followed. Consider both the technical value of this investigation and the business value of publishing
        its findings.
exercises:
  - title: Define health for your own project
    slug: define-health
    about: |
      Three minutes, two on the worksheet and one on report-back from two teams. Define one indicator and one
      objective for your own project, then say what could go wrong while that indicator stays green.
      Write it in three lines — the indicator, named so a user would recognize the behavior; the
      objective, with its target, its interval, and the events that count as eligible; and the blind
      spot, the failure that keeps the indicator green.

      Your project does not owe what the next team's owes. Where personal data is held, integrity and
      confidentiality may outrank availability. Where inference is paid for, cost per request can be
      the indicator that matters. Where the information is public, staleness may be the only failure
      users feel.
  - title: What would expose your project's failure? (optional)
    slug: expose-the-failure
    about: |
      Optional, and not run in the lecture. This one asks for more engineering than a classroom
      discussion holds: you have to identify a hard failure, reason about its candidate causes, find
      the observation that discriminates between them, and then specify instrumentation somebody
      could actually build. Take it as a project exercise in your own time, where it is worth the
      hour it deserves.

      Name the hardest problem to diagnose in your project, then the one observation that would expose
      it. State the failure specifically enough that two teams could disagree about its cause, and the
      observation specifically enough that somebody could instrument it tomorrow. Four starting points
      if your team is stuck — a dependency you do not own gets slower
      and nothing in your code changed; one user's request is slow and the aggregate never moves; the
      cost per request doubles and the latency does not; it happens only under load you have never
      generated.

      Record both. An observation is a mechanism for producing evidence; it becomes a control once
      something reads it and acts, so name the acting half too.
  - title: Your project's critical dependency
    slug: critical-dependency
    about: |
      Which dependency could disable your project, and what behavior would you permit while it is
      unavailable? Write three lines — the dependency whose absence stops a consequential operation,
      which need not be one that stops you serving users at all; the permitted behavior, stated as a
      rule, for what the system may do while it is gone; and the tempting action you are ruling out
      in advance.

      Three minutes, and two teams read all three lines rather than the first. The third line is the
      runbook's permitted-actions row.
  - title: What must change permanently?
    slug: permanent-control
    about: |
      Choose a failure your team has encountered. Propose a control that would prevent, detect, or
      limit similar failures in the future. The distinction is not control-versus-code — a durable
      control is often implemented in code, and a code fix can be part of one. It is between
      repairing the one instance and preventing, detecting or limiting a recurrence. Four lines — the
      failure, one you have actually had rather than one you fear; the control, which may be a lint,
      a gate, a test, an alert, or an architectural limit; the owner, a named accountable person; and
      the closing evidence, what someone could check to call it done.

      The test of reach is four-way: would your control prevent the failure, detect it, limit its
      consequences, or improve recovery from it? One control per team, and this is the artifact the
      unit collects.
instructor_materials: []
student_materials: []
assignments: []
instructor_notes: ""
status: draft
materials:
  - title: "Lecture slides — Operations and SRE"
    src: 3-6-Operations-and-SRE.pptx
---

**Premise.** *Software engineering is the discipline of exercising informed control over software systems and accepting responsibility for their outcomes. That responsibility extends throughout the operational life of a system.*

During development, engineers reason about how a system will behave under anticipated operating conditions. During operation, they obtain evidence about its actual behavior under real workloads, environments, and failures. Engineers evaluate that evidence against the system's obligations, explain departures from expected behavior, and intervene when necessary.

Operations encompasses the technical and organizational activities required to maintain acceptable service. Site reliability engineering, an approach developed at Google, applies software engineering methods to operational problems, emphasizing quantitative service objectives, systematic measurement, and automation.

Operations draws on every activity developed in this course. Requirements establish what the system owes its users. Architectural and behavioral models support explanations of observed behavior. Instrumentation supplies evidence. Deployment and control mechanisms allow engineers to intervene. Operational experience then informs the engineering that follows.

We examine operations first in a mature organization responsible for centrally operated software, such as a web application and its supporting infrastructure. We close by considering how the practices vary across deployment environments, organizations, and systems whose failures carry different consequences.

## Problem-solving as a business strategy

An engineer may resolve a problem without understanding its cause. However, without such an understanding, the engineer has limited grounds for confidence that the problem will not recur or that the intervention has not introduced other problems. Understanding a failure can also reduce the cost of resolving it and inform subsequent preventive engineering.

This distinction matters to customers as well as to engineers. Customers prefer reliable products, but they also have reason to prefer vendors that demonstrate competence in investigating and resolving failures. A customer purchases not only software but also, implicitly, the engineering organization's ability to maintain it. An engineering organization that experiences an outage, explains its causes, and describes the measures it has taken to prevent recurrence may retain customer confidence despite the outage.

The publication of detailed incident postmortems is therefore not merely an engineering practice. It can also be a business strategy. Such reports demonstrate the organization's capacity to understand its systems, learn from failures, and improve its engineering practices. Operational engineering contributes to both the reliability of a product and customers' confidence in its producer.

## Structure of this unit

One lecture, beginning with an introduction to operational engineering and followed by a tabletop exercise using your semester project. The campus reservation service remains the running example for the introduction, and the architecture, workload, and failure modes established in the performance and reliability unit carry over.

- **Part I, Understanding a running system.** What do we need to know about its behavior? Service objectives, the levels at which a system can be measured, operational margin, and the diagnostic capabilities that make an unanticipated failure investigable.
- **Part II, Exercising operational control.** What can we do, and what should we do? The two feedback loops of operational engineering, the capabilities an implementation must provide for each of them, degraded modes, and decision models.
- **Part III, Operate your own system.** What capabilities did your team actually engineer? Establish operational objectives, inventory the capabilities your implementation actually provides, construct an initial runbook, and then evaluate it against an operational situation it did not anticipate.

The sections below develop the engineering concepts the lecture introduces, in more detail than the lecture itself can reach.

## Acceptable operation

The performance and reliability unit asked whether the system could satisfy its requirements under specified workloads and failures. Operations evaluates those properties continuously, while users are being served.

Three terms describe service behavior.

- **Service level indicator.** A quantitative measure of one aspect of service behavior.
- **Service level objective.** A target for an indicator over a stated measurement window.
- **Service level agreement.** An agreement concerning service levels, generally specifying consequences if the agreed levels are not achieved.

Consider possible objectives for the reservation service.

| Property | Indicator | Objective |
|---|---|---|
| Availability | Fraction of eligible requests completed successfully | At least 99.9% over 30 days |
| Responsiveness | Fraction of searches completed within one second | At least 95% over seven days |
| Freshness | Fraction of availability observations no more than 30 seconds out of date | At least 99% over 24 hours |

Defining an indicator takes the same care as defining any other engineering metric. What counts as success? Which requests are eligible? Where is the measurement taken? An HTTP 200 response does not establish that a student obtained a reservation, and requests that never reach the application server may be absent from its measurements altogether.

The measurement window matters as well. A service can satisfy a monthly availability objective while failing disproportionately during a critical registration period.

Some operational objectives permit a bounded number of violations; others permit none. The university may tolerate occasional unsuccessful reservation attempts while prohibiting conflicting confirmed reservations altogether. Preserving the latter obligation can justify reducing availability on purpose. Engineers must account for both kinds of objectives when evaluating operational behavior and deciding whether to intervene.

## Observability

With indicators defined, we can measure selected properties of a running system and evaluate them against their objectives. The next question is how much of the observed behavior we can explain.

Observability concerns the extent to which relevant aspects of a system's internal state and behavior can be inferred from available evidence about its execution. Three forms of telemetry support that inference.

| Representation | Information retained | Example |
|---|---|---|
| Metrics | Quantitative observations and aggregates | Request latency, connection-pool utilization |
| Logs | Individual events and their context | A transaction exceeded its timeout |
| Traces | Related operations within one execution | The sequence and duration of operations servicing a request |

These representations are complementary. Engineers may use metrics to identify unusual behavior, traces to identify the operations contributing to it, and logs to examine the circumstances under which those operations occurred.

### Levels of operational measurement

Engineers can measure a software system at several levels of abstraction.

At the infrastructure level, operating systems and execution environments provide measurements of resource utilization, including processor activity, memory consumption, persistent storage, and network traffic. These measurements are broadly applicable across software systems, and standard instrumentation is available for collecting them.

At the application level, engineers measure properties of the service provided to users, such as the fraction of reservation requests that succeed and the time required to complete them. Many of these measurements are also relatively straightforward to obtain once the corresponding indicators have been defined.

Between these levels lie measurements particular to the internal organization and behavior of the system. The reservation service might measure the time spent acquiring database connections, the number of requests awaiting laboratory approval, or the age of undelivered notifications. Identifying these properties requires knowledge of the system's architecture and design.

![Three levels of operational measurement: application measurements establish whether objectives are met, infrastructure measurements establish what resources are used, and the intermediate system-specific measurements are what relate the two.](figures/operational-measurement-levels.svg)

The intermediate measurements help engineers relate application behavior to the mechanisms responsible for it. An increase in end-to-end latency establishes that users are experiencing slower service. An increase in processor utilization establishes that more computational resources are being consumed. Neither measurement alone establishes which operation is responsible for the change or what intervention would improve the situation.

Recall the performance model of the reservation service as a network of queues and service stations. An end-to-end measurement establishes that a request took two seconds. Instrumenting the constituent operations can establish that 1.8 seconds of that time were spent waiting for a database connection.

![Measurement attributes 1.8 of a request's two seconds to connection wait; three candidate explanations of that wait still require evidence.](figures/measuring-and-explaining.svg)

The constituent measurements explain where the time was spent. They do not establish why connections were unavailable. Long transactions, lock contention, and connections retained longer than necessary all remain plausible, and each motivates different measurements and different interventions.

An engineer can model the observability of a system by enumerating its consequential runtime properties, the internal properties that help explain them, and the instrumentation through which each can be measured. Architectural and behavioral models provide a starting point for identifying these relationships. Such an observability model supports identifying gaps in instrumentation, establishing corresponding validation requirements, and determining which measurements should be examined after a change to the system.

### Monitoring and dashboards

Monitoring is the systematic collection and evaluation of operational measurements. Engineers commonly monitor the following properties of running software systems.

| Property | Representative measurements |
|---|---|
| Latency | Duration of operations |
| Traffic | Requests per unit time |
| Errors | Frequency and distribution of unsuccessful operations |
| Saturation | Utilization of resources relative to their capacity |

These measurements are broadly applicable but do not establish every consequential property of a system. A reservation service can exhibit normal latency and resource utilization while returning incorrect room availability. Application-specific measurements are also necessary.

A dashboard presents selected operational measurements to support decisions about a system. Consider the dashboard of an automobile. It typically presents speed, fuel level or battery charge, and warnings about selected operating conditions. It may provide little information about tire wear, the condition of the brake pads, or the condition of the vehicle's body.

These omissions reflect engineering decisions. Some properties are expensive to instrument. Others can be established through inspection. Still others change sufficiently slowly that periodic examination is adequate. The dashboard presents the information its designers consider most useful to the driver during operation.

Software engineers face similar decisions, although the economics of instrumentation differ. Software can often be instrumented extensively without introducing additional physical sensors. It is therefore feasible to collect evidence about many more aspects of a system's behavior than an operator can usefully examine at once.

Engineers must distinguish the evidence that should be collected from the evidence that should be presented prominently during routine operation. A dashboard for the reservation service might prominently display request success, response time, and the number of pending reservations. Measurements of individual database operations may be available for investigating unusual behavior without appearing on the principal dashboard.

Recall the discussion of representations in the Modeling unit. A dashboard is a selective representation of a running system, and its adequacy depends on the decisions it is intended to support. Different operators may need different representations of the same system.

An alert communicates an observed condition that may warrant intervention. An alerting policy establishes the conditions, the urgency, and the intended recipients. Alerts may concern violations of a service objective, rapid error-budget consumption, or an internal condition that predicts impending failure.

Instrumentation, monitoring, and the presentation of operational evidence are distinct engineering decisions. A property may be instrumented without being routinely monitored, and a monitored property need not appear on a dashboard.

### Measuring margin

Operational measurements can support intervention before a system violates its objectives. Recall the distinction between tolerance and margin from the Modeling unit. An objective establishes the limits of acceptable behavior, and measurements can establish how closely the system is approaching those limits.

Consider a service whose execution environment imposes a memory limit of two gigabytes. An indicator that records whether the service has exceeded its memory limit establishes when a failure has occurred. An indicator that records memory consumption establishes how much capacity remains and how that quantity is changing.

![A binary indicator and a quantitative one over the same memory behavior: the binary indicator changes only once the limit is crossed, while the quantitative one shows the margin shrinking and opens an interval in which engineers can still intervene.](figures/operational-margin.svg)

The quantitative measurement can support a preventive intervention. Engineers might investigate the increase in memory consumption, allocate additional memory, or restrict incoming work before the limit is reached. A measurement that distinguishes only acceptable from unacceptable behavior does not provide the same opportunity.

The distinction is not that every operational property should be represented by a continuous quantity. Some properties are naturally discrete, and some failures occur without observable precursors. Rather, where deterioration can be measured, engineers should consider whether measuring it would support earlier or more economical intervention.

The choice of operational indicator therefore affects not only what engineers know about a system, but also when they can exercise control over it.

### Engineering diagnostic capabilities

An observability gap arises when the available evidence cannot answer a consequential engineering question. Observability is therefore a design concern: the engineer decides which questions the system should allow us to answer, and provides the instrumentation that answers them.

Some gaps arise because engineers anticipated a failure but did not provide adequate instrumentation. Others arise because engineers did not anticipate the failure at all. The latter are particularly challenging. Engineers may have to acquire additional evidence before they can establish an explanation, while the system continues to operate incorrectly or remains unavailable.

Engineers can prepare for such circumstances by providing mechanisms through which the instrumentation itself can be reconfigured or extended during operation.

For example, a logging mechanism may associate each event with a component and a severity level in addition to its message. If the mechanism supports runtime configuration, an operator can increase the verbosity of logging for a particular component without rebuilding and redeploying the application. This allows the operator to obtain additional evidence about a suspected problem while limiting the volume of unrelated diagnostic information.

Such a mechanism can expose observations that were already instrumented but were not ordinarily recorded. Obtaining observations that the existing instrumentation cannot produce may require additional mechanisms, such as dynamically enabled probes, or a change to the implementation.

Instrumentation is an investment in future problem-solving. Its value depends on the frequency and consequences of the failures it helps engineers diagnose, and on how much it reduces the time and effort required to investigate them. Engineers must weigh this value against the costs of collecting, transmitting, storing, and analyzing operational evidence.

These costs interact. Increasing the verbosity of logging increases the volume of information available about recent activity. Under a fixed storage or retention budget, it may also reduce the amount of historical activity for which evidence remains available. More detailed instrumentation can therefore make some investigations easier while making others more difficult.

For a system whose failures have modest consequences, engineers may reasonably collect detailed diagnostic information only when a problem is suspected. Where a single failure could cause substantial or irreversible harm, waiting for the failure to recur may be unacceptable. Engineers may instead invest in collecting and retaining the evidence needed to investigate the first occurrence.

The appropriate diagnostic capabilities depend both on what engineers currently understand about their system and on how rapidly they may need to extend that understanding during operation.

## Operational control

Observability supports understanding of a running system. Exercising control additionally requires mechanisms through which engineers direct its behavior.

Operational engineering involves two related feedback loops. In the first, engineers evaluate operational evidence against their objectives and intervene using the controls already available to them. In the second, engineers use operational experience to reconsider the design, implementation, models, and controls of the system itself.

![Engineering as feedback control: operational evidence drives a decision that either applies an existing control or changes the system and its models.](figures/operational-engineering.svg)

Consider the service whose memory consumption is approaching its allocated limit. An operator may increase the memory allocation to preserve acceptable service. This intervention exercises an existing control and may be performed without changing the implementation.

The additional memory, however, comes at a cost. Engineers may subsequently investigate the application's memory consumption and identify opportunities to reduce it. A change to the implementation may allow the service to operate within its original allocation, eliminating the additional operating cost.

The two interventions serve different purposes and typically occur on different timescales. The first maintains acceptable operation under the circumstances at hand. The second changes the system to improve its subsequent behavior or to expand the interventions available to its operators.

The deployment and reliability units introduced many mechanisms for operational intervention: rollback, configuration change, traffic routing, resource allocation, feature flags, isolation, and recovery. Which ones exist, and which ones apply, follows from architectural and design decisions made earlier.

### Engineering operational capabilities

The interventions available to an operator depend on the capabilities engineered into the system. A deployment mechanism may support restoring an earlier software version, but the earlier version must remain compatible with persistent data and external dependencies, and retaining deployable artifacts for that purpose incurs storage and management costs of its own. Feature flags may permit selected functionality to be disabled without redeployment, provided that the architecture supports independent control of that functionality. Switching to a different provider of a component requires not only a stable interface but compatible semantics and operational arrangements with the alternative.

| Desired operational capability | Representative mechanisms |
|---|---|
| Restore an earlier version | Versioned artifacts, rollback mechanisms |
| Disable selected functionality | Feature flags, configuration controls |
| Preserve essential service | Functional isolation, degraded modes |
| Replace an unavailable dependency | Stable interfaces, alternative providers, failover |
| Adjust available resources | Configurable resource allocations, scaling policies |
| Limit demand | Rate limiting, admission control |
| Recover persistent state | Backups, restoration, reconciliation |

Designing for degraded operation requires distinguishing essential functionality from functionality that may be suspended or deferred. If the reservation service's notification provider becomes unavailable, engineers might continue accepting reservations and queue notifications for later delivery. This requires both a specification that permits delayed notification and an architecture that separates notification from reservation confirmation. If the university authentication service becomes unavailable, the system might continue displaying public room information while suspending operations that require authentication. A degraded mode has requirements of its own, and resuming normal operation requires evidence that it is safe to do so.

Operational flexibility therefore has architectural, behavioral, and validation requirements. Engineers must establish which interventions are appropriate, provide the mechanisms through which they can be performed, and obtain evidence that those mechanisms work under the conditions in which they will be needed.

### Incident response

An incident is an operational event that disrupts or threatens acceptable service and warrants a coordinated response. Incident response encompasses detection, assessment of impact, mitigation, diagnosis, remediation, and recovery.

Suppose reservation failures increase shortly after a deployment that introduced laboratory reservations. Engineers could investigate further, roll back the deployment, disable the new functionality, or restrict incoming requests.

These alternatives carry different risks. Rollback may be unsafe after an incompatible database migration. Additional application capacity may aggravate contention for a shared database. Disabling laboratory reservations may preserve ordinary reservation functionality.

Mitigation reduces ongoing harm; remediation addresses the conditions that produced the failure. Mitigation need not await a complete diagnosis. An engineer may reasonably disable a failing feature while still investigating its behavior.

### Runbooks, automation, and authority

A runbook represents operational knowledge about investigating or responding to a class of situations. It may specify diagnostic procedures, permitted interventions, escalation conditions, and the evidence required to establish recovery.

A runbook is a decision model. It externalizes engineering judgment about the relationship between observations, explanations, and interventions. Engineers can review those decisions before an incident occurs, establish whether the necessary instrumentation and controls exist, and rehearse the procedure.

![A runbook as a decision model: observations, decisions, and interventions are drawn distinctly, and each branch ends by re-evaluating operation.](figures/operational-runbook.svg)

Runbooks are particularly valuable during incidents, when engineers may have limited time, incomplete evidence, and substantial pressure to intervene. Establishing a procedure in advance allows engineers to consider alternatives and their consequences under more favorable conditions.

As with other engineering models, a runbook represents selected aspects of its subject. Engineers must decide which operational situations to address and how precisely to prescribe the responses to them.

Consider a runbook for responding to reports of incorrect reservation results. It might direct engineers to investigate the reports. During an actual incident, however, the responding engineer must decide how to begin that investigation. Should the engineer reproduce an individual failure, establish how many users are affected, or examine recent changes to the system? Each investigation can produce useful evidence, but the available engineering time may not permit all three to be undertaken immediately.

A runbook may therefore recognize a situation without providing sufficient guidance for the decisions that arise within it. Engineers can improve the model by extending the situations it addresses or by developing more precise decision criteria for situations it already addresses.

There are limits to the extent to which operational decisions can usefully be externalized. The possible circumstances of an incident are numerous, and appropriate responses depend on the system, its operating environment, and the consequences of failure. These change over time. Engineers must determine which decisions warrant explicit representation and which should remain within the discretion of qualified responders.

Where the decision model is sufficiently precise, parts of the procedure may be automated or delegated to an agent. An autoscaler allocates resources according to a policy; a deployment controller suspends a rollout when observed behavior violates an established condition. The engineer must establish the conditions under which an intervention is authorized and the evidence required to determine whether it succeeded.

Delegating operational decisions does not eliminate the need for engineering expertise. The operator, whether human or automated, may encounter circumstances outside those anticipated by the runbook. Engineers must establish how such circumstances are recognized, which decisions the operator remains authorized to take, and when additional expertise or authority is required.

Significant incidents require organizational coordination. An incident commander establishes priorities and coordinates the response, technical responders investigate and intervene, and other participants communicate with affected parties. A record of observations, decisions, and interventions supports both the coordination and the analysis that follows.

### Error budgets and burn rates

Site reliability engineering provides several techniques for incorporating operational evidence into engineering decisions. An error budget, developed in Google's site reliability practice, expresses the margin available under a service level objective that permits a bounded quantity of unsuccessful operation. It is a particular application of the relationship between tolerance and margin discussed earlier in this unit.

For an objective requiring a fraction `s` of `N` eligible requests to succeed, the error budget is `B = (1 - s)N`. When the total request volume is not yet known, the corresponding count of unsuccessful requests is an estimate based on anticipated demand.

Suppose the reservation service receives one million requests over 30 days under a 99.9% availability objective. Its error budget is 1,000 unsuccessful requests. If 750 requests have failed, 250 remain permissible at the stated request volume.

A time-based availability objective of 99.9% yields a different quantity: 43.2 minutes of unavailability over 30 days. The two measures are not interchangeable. Ten minutes of unavailability during registration affects far more users than ten minutes overnight.

The burn rate describes how fast the budget is being consumed relative to the rate the objective permits. For an observed failure fraction `e`, the burn rate is `r = e / (1 - s)`.

| Observed failure rate | Burn rate |
|---|---|
| 0.01% | 0.1 |
| 0.1% | 1 |
| 1% | 10 |

Against the 99.9% objective, a failure rate of 1% produces a burn rate of 10. Sustained at a constant request rate, that behavior consumes an entire 30-day budget in three days.

![Observed error-budget consumption against the sustainable rate: 250 of 1,000 permitted failures remain, and the current segment burns budget ten times as fast.](figures/error-budget.svg)

Remaining budget and burn rate support different decisions. A service may hold substantial margin and be consuming it rapidly, which warrants immediate investigation. It may instead hold little margin after an earlier incident, which warrants caution about the next deployment.

An organization might defer discretionary releases while its service is failing to meet its objectives, or prioritize reliability improvements while the budget is being consumed rapidly. Such policies are engineering decisions rather than consequences of the error-budget calculation itself, and they can guide engineers or be built into a deployment control.

An error budget represents the margin available under a particular objective. It does not establish that other obligations have been satisfied. In particular, an obligation that permits no violations provides no error budget to spend. Engineers must account for such obligations alongside error budgets when deciding whether to deploy a change or permit degraded operation.

## Engineering from operational experience

A postmortem is a structured analysis of an incident, undertaken to understand its causes and consequences and to identify appropriate corrective action.

Suppose investigation establishes that laboratory approval operations fail to release database connections under certain error conditions. Correcting the leak addresses the immediate defect. The incident also presents several opportunities for engineering improvement.

| Finding | Possible corrective action |
|---|---|
| Connection ownership was inadequately specified | Establish and enforce an ownership model |
| Validation omitted the relevant error condition | Extend failure testing |
| Laboratory failures affected ordinary reservations | Strengthen resource isolation |
| Resource exhaustion was detected too late | Improve instrumentation and alerting |

A blameless postmortem examines the technical and organizational conditions that contributed to an incident rather than terminating once it has identified the person who made a mistake. This does not remove responsibility for evaluating decisions or for undertaking the corrective work. Each corrective action should have an accountable owner and criteria for establishing its completion.

A postmortem also provides a basis for communicating with customers. As discussed at the beginning of this unit, a credible account of an incident can help preserve confidence in the engineering organization. The account should distinguish established causes from remaining uncertainties, describe the measures taken to restore service, and identify the engineering work that remains. The Cloudflare postmortem in the readings illustrates this practice.

Operational experience also provides evidence about the adequacy of operational decision models. An incident may reveal a situation the runbook did not anticipate, a decision for which it provided insufficient guidance, or an assumption about the available evidence or controls that proved incorrect. Corrective engineering may therefore involve revising the runbook, improving the instrumentation or controls on which it depends, or developing the expertise of the personnel responsible for applying it.

Recall **active** and **passive alignment** from the Alignment unit. Operational evidence may reveal a violation of an existing model, or a consequential property that was never modeled. Engineers can establish or revise the model, bring the implementation into alignment, and introduce mechanisms that preserve the property during subsequent changes.

Corrective engineering can therefore produce engineering capital: models, validation methods, and controls whose benefit outlasts the incident that motivated them. The engineer must determine which of those investments the reduction in operational risk justifies.

## Operations in context

The discussion so far has assumed a mature organization operating its own infrastructure. The appropriate operational practices depend on the deployment environment and on the circumstances of the organization.

### Centrally operated services and distributed fleets

For a centrally operated web service, engineers can generally instrument server-side execution, change configurations, and replace deployed instances. Desktop, mobile, and embedded software may execute in environments controlled by customers or by other organizations.

A fleet is a population of deployed installations or devices whose operational behavior, versions, and configurations an organization seeks to understand or manage.

| Environment | Example indicators | Operational mechanisms |
|---|---|---|
| Web service | Request success, response time | Deployment, routing, scaling |
| Desktop application | Successful operations, crashes | Updates, local diagnostics |
| Mobile application | Crash-free sessions, startup latency | Application-store releases, remote configuration |
| Device fleet | Successful device operations, sensor freshness | Remote management, firmware updates |

![Operational authority differs by environment: an operator controls its own service, while a producer's authority stops at its own infrastructure.](figures/operational-environments.svg)

Fleet measurements require particular care. Suppose 4,000 of 10,000 active desktop installations report telemetry, and 99.9% of their recorded operations succeed. That rate describes the recorded operations, not necessarily the fleet. A device that fails completely may also lose its ability to report the failure. Measurement coverage, freshness, and population differences must be considered alongside the indicators themselves.

Operational control also differs. Publishing an update does not establish that customers have installed it. Multiple versions may remain in operation for years, each requiring compatibility with shared services and data representations. Progressive rollouts, version inventories, and recoverable update mechanisms help manage these obligations.

### Telemetry and privacy

Distributed software may transmit operational information to its producer, a practice sometimes described as calling home. Crash reports, version information, and performance measurements provide valuable engineering evidence, and collecting them crosses a trust boundary.

A crash dump may contain confidential document contents or credentials. A device heartbeat may reveal patterns of household occupancy. Even a dependency introduced for crash reporting or analytics may initiate communication that the application engineer never implemented, and such a dependency must satisfy the telemetry policy like any other sender.

Telemetry therefore requires its own specification: permitted information, collection purpose, authorization, transmission conditions, access, and retention. Local aggregation, structured diagnostic events, and user-initiated reports offer alternatives to transmitting complete execution records. Some environments prohibit remote telemetry altogether, leaving local diagnostics, authorized reports, or stronger predeployment assurance. Privacy requirements constrain the evidence available for operational engineering.

### Maturity and consequentiality

The practices introduced in this unit represent a repertoire, not a universal prescription. A small startup, an established commercial service, and a provider of critical infrastructure may make substantially different investments in operations.

| Context | Representative operational arrangements |
|---|---|
| Early-stage product | Basic service measurements, crash reporting, manual investigation and recovery |
| Established commercial service | Explicit objectives, on-call responsibilities, runbooks, controlled rollouts, postmortems |
| Critical infrastructure | Extensive instrumentation, tested recovery procedures, redundancy, formal escalation and change controls |

Organizational maturity and consequentiality are distinct. A mature organization may operate a low-consequence internal tool with modest controls. A startup developing medical software may require substantial operational assurance before its first deployment.

The appropriate investment depends on the consequences of failure, the frequency and cost of intervention, the available engineering resources, and the organization's obligations. Operational practices should evolve as these conditions change.

The consequences of failure also affect how extensively organizations validate their operational capabilities. A recovery procedure can be evaluated before an actual incident occurs by deliberately introducing a failure into a suitable environment and asking operators to diagnose and recover from it.

Such an exercise evaluates more than the software. It evaluates the evidence available to the operators, the controls they can exercise, the procedures that guide their decisions, and their ability to respond to circumstances those procedures did not anticipate. Where the consequences of failure justify the investment, organizations may rehearse such procedures regularly and revise them in response to the deficiencies those exercises reveal.

## Engineering judgment

Operations provides a continuing basis for evaluating the decisions made throughout software engineering. Requirements determine what constitutes acceptable service, models support understanding, instrumentation supplies evidence, and operational mechanisms allow engineers to intervene.

During operation, deficiencies in these earlier engineering activities become consequential. Engineers may discover that they cannot determine whether their system is behaving acceptably, explain a departure from expected behavior, or perform an intervention they consider necessary. Each discovery identifies a limitation on the control they can exercise over the system.

The deployment environment and the organizational context determine which forms of observation and control are feasible and appropriate. Engineers must account for those limitations during design, and reconsider their decisions as they acquire operational experience.

The responsibility established at the beginning of this course remains: exercise informed control over the software system, and accept responsibility for its outcomes.
