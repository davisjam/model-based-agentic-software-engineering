---
title: Operations & SRE
readings:
  groups:
    - heading: Deciding what counts as healthy
      items:
        - cite: beyer2016sre
          locator: 'chapter 4, Service Level Objectives'
          annotation: 'Beyer, Jones, Petoff and Murphy (eds.), *Site Reliability Engineering: How Google Runs Production Systems* (O''Reilly, 2016), [chapter 4, "Service Level Objectives"](https://sre.google/sre-book/service-level-objectives/); the publisher keeps the book free at [sre.google/books](https://sre.google/books/). The chapter separates the indicator from the objective and treats choosing an indicator as an engineering decision rather than a reporting convenience. An objective is stated over an interval and against a defined set of eligible events, which is what makes an error budget a quantity you can spend. Notice also that an aggregate measure can look healthy while a subset of users is served badly, the argument for reporting distributions rather than means.'
    - heading: Turning an incident into organizational learning
      items:
        - cite: beyer2016sre
          locator: 'chapter 15, Postmortem Culture: Learning from Failure'
          annotation: 'Beyer, Jones, Petoff and Murphy (eds.), *Site Reliability Engineering* (O''Reilly, 2016), [chapter 15, "Postmortem Culture: Learning from Failure"](https://sre.google/sre-book/postmortem-culture/). The chapter explains how an incident becomes organizational learning instead of an occasion to identify whoever made a mistake, and it ties each corrective action to an owner and to the evidence that closes it. Set it against the Failure-Aware Engineering unit, where the same argument appears as converting an observed failure into a durable control. The templates and tooling matter less than the insistence that the record exists to be acted on.'
        - cite: grahamcumming2019cloudflare
          locator: 'the published postmortem'
          annotation: 'John Graham-Cumming, ["Details of the Cloudflare Outage on July 2, 2019"](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/) (Cloudflare, 2019). A postmortem of the kind this unit opens by describing, published in public detail by a company whose customers mostly could not have compelled it. It sets out a managed firewall rule whose regular expression backtracked catastrophically, the global configuration push that put it everywhere within seconds, and the release and kill-switch controls the company changed afterwards. Notice how much of the account concerns why the organization could not see the failure coming.'
      note: 'The chapter bears most directly on this unit; the postmortem shows the practice it describes carried out on a real incident.'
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

- **Part I, Engineering for operation.** Service objectives, observability, operational capabilities, and decision models.
- **Part II, Operate your own system.** Establish operational objectives, inventory the capabilities your implementation actually provides, and construct an initial runbook. Respond to three successive developments in an operational incident, revising the runbook as necessary.
- **Part III, Engineering from operational experience.** Evaluate the deficiencies the exercise exposed and prioritize corrective engineering.
- **Part IV, Operations in context.** Consider how operational practices vary with deployment environment, organizational maturity, and the consequences of failure.

The sections below develop the engineering concepts the lecture introduces, in more detail than the lecture itself can reach.

Operational engineering closes a control loop over a running system. The evidence it produces feeds two loops of different periods, and the figure separates them: an immediate loop that reaches for an existing control, and a longer engineering loop that changes the system, its models, and its requirements.

![Engineering as feedback control: operational evidence drives a decision that either applies an existing control or changes the system and its models.](figures/operational-engineering.svg)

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

Not every obligation is usefully expressed as a target. The university may tolerate occasional unsuccessful reservation attempts while prohibiting conflicting confirmed reservations altogether. Preserving an obligation of that kind can justify reducing availability on purpose, and engineers must account for such obligations alongside the service objectives.

## Observability

With indicators defined, we can measure selected properties of a running system and evaluate them against their objectives. The next question is how much of the observed behavior we can explain.

Observability concerns the extent to which relevant aspects of a system's internal state and behavior can be inferred from available evidence about its execution. Three forms of telemetry support that inference.

| Representation | Information retained | Example |
|---|---|---|
| Metrics | Quantitative observations and aggregates | Request latency, connection-pool utilization |
| Logs | Individual events and their context | A transaction exceeded its timeout |
| Traces | Related operations within one execution | The sequence and duration of operations servicing a request |

Recall the performance model of the reservation service as a network of queues and service stations. An end-to-end measurement establishes that a request took two seconds. Instrumenting the constituent operations can establish that 1.8 seconds of that time were spent waiting for a database connection.

![Measurement attributes 1.8 of a request's two seconds to connection wait; three candidate explanations of that wait still require evidence.](figures/measuring-and-explaining.svg)

The constituent measurements explain where the time was spent. They do not establish why connections were unavailable. Long transactions, lock contention, and connections retained longer than necessary all remain plausible, and each motivates different measurements and different interventions.

An observability gap arises when the available evidence cannot answer a consequential engineering question. Observability is therefore a design concern: the engineer decides which questions the system should allow us to answer, and provides the instrumentation that answers them.

Instrumentation is an investment in future problem-solving. Its value depends on the frequency and consequences of the failures it helps engineers diagnose, and on how much it reduces the time and effort required to investigate them. Engineers must weigh this value against the costs of collecting, transmitting, storing, and analyzing operational evidence.

An engineer can model the observability of a system by enumerating its consequential runtime properties, the internal properties that help explain them, and the instrumentation through which each can be measured. For the reservation service, request latency may depend on connection acquisition time, query execution time, and transaction duration. Such a model supports identifying gaps in instrumentation, establishing corresponding validation requirements, and determining which measurements should be examined after a change to the system.

### Monitoring and alerting

Monitoring is the systematic collection and evaluation of operational measurements. Google's site reliability practice identifies four broadly useful classes of measurement, the four golden signals.

| Signal | What it measures |
|---|---|
| Latency | Duration of operations |
| Traffic | Demand placed on the system |
| Errors | Unsuccessful operations |
| Saturation | Proximity to resource limits |

These measurements reuse concepts from performance and reliability engineering, and they do not establish every consequential property. A reservation service can show ordinary latency and ordinary resource utilization while returning incorrect room availability. Application-specific measurements remain necessary.

An alert communicates an observed condition that may warrant intervention. An alerting policy establishes the conditions, the urgency, and the intended recipients. Alerts may concern violations of a service objective, rapid error-budget consumption, or an internal condition that predicts impending failure.

Instrumentation, telemetry retention, and alerting all consume resources, engineering attention among them. The appropriate measurements and alerts depend on the decisions they support.

## Operational control

Observability supports understanding of a running system. Exercising control additionally requires mechanisms through which engineers direct its behavior.

The deployment and reliability units introduced many such mechanisms: rollback, configuration change, traffic routing, resource allocation, feature flags, isolation, and recovery. Which ones exist, and which ones apply, follows from architectural and design decisions made earlier.

### Engineering operational capabilities

The interventions available to an operator depend on the capabilities engineered into the system. A deployment mechanism may support restoring an earlier software version, but the earlier version must remain compatible with persistent data and external dependencies. Feature flags may permit selected functionality to be disabled without redeployment, provided that the architecture supports independent control of that functionality. Switching to a different provider of a component requires not only a stable interface but compatible semantics and operational arrangements with the alternative.

| Desired operational capability | Representative mechanisms |
|---|---|
| Restore an earlier version | Versioned artifacts, rollback mechanisms |
| Disable selected functionality | Feature flags, configuration controls |
| Preserve essential service | Functional isolation, degraded modes |
| Replace an unavailable dependency | Stable interfaces, alternative providers, failover |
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

Where the decision model is sufficiently precise, parts of the procedure may be automated or delegated to an agent. An autoscaler allocates resources according to a policy; a deployment controller suspends a rollout when observed behavior violates an established condition. The engineer must establish the conditions under which an intervention is authorized and the evidence required to determine whether it succeeded.

Significant incidents require organizational coordination. An incident commander establishes priorities and coordinates the response, technical responders investigate and intervene, and other participants communicate with affected parties. A record of observations, decisions, and interventions supports both the coordination and the analysis that follows.

### Error budgets and burn rates

Site reliability engineering provides several techniques for incorporating operational evidence into engineering decisions. An error budget, developed in Google's site reliability practice, expresses the margin available under a service level objective. Recall the distinction between tolerance and margin from the Modeling unit: an objective establishes a tolerance for service behavior, and measurement establishes how much of that tolerance remains.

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

As noted under acceptable operation, not every obligation is usefully expressed as a target; such obligations are not represented by an error budget either, and engineers must weigh them alongside the budget when deciding whether to deploy a change or permit degraded operation.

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

## Engineering judgment

Operations provides a continuing basis for evaluating the decisions made throughout software engineering. Requirements determine what constitutes acceptable service, models support understanding, instrumentation supplies evidence, and operational mechanisms allow engineers to intervene.

The deployment environment and the organizational context determine which forms of observation and control are feasible and appropriate. Engineers must account for those limitations during design.

The responsibility established at the beginning of this course remains: exercise informed control over the software system, and accept responsibility for its outcomes.
