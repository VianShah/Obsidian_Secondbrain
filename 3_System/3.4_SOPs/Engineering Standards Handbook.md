---
type: sop
owner: "Anjani Kumar Singh"
date-created: "2026-07-18"
last-reviewed: "2026-07-18"
status: Active
product-focus: "General"
sources: ["Inbox/Predixion-AI-Engineering-Standards-Handbook-v1.0.0.pdf"]
---

> **For future AI:** This document is the Predixion AI Engineering Standards & Production GitHub Repository Handbook. It outlines our engineering principles, repository structures, branching, commits, CI/CD, testing, security, Docker standards, observability, deployments, compliance, and governance.

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 1 of 52 Predixion AI  
Engineering Standards & Production GitHub Repository Handbook  
Company  Predixion AI  
Legal Entity  Digital Outcomes Private Limited  
Document Title  Predixion AI Engineering Standards & Production GitHub Repository Handbook  
Version  1.0.0  
Classification  Internal Confidential  
Prepared By  Anjani Kumar Singh  
Intended Audience  Engineering, DevOps, Security, QA, Product, and Leadership Teams  
Effective Date  13-07-2026  
Last Updated  13-07-2026  
Approved By  Vaibhav Goyal, CEO, Predixion AI  
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
This document is the official Engineering Standard of Predixion AI. All engineering teams are required 
to comply with the standards defined herein. Deviations require a documented exception approved 
through the process defined in Section 18 (Repository Governance).  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 2 of 52 Document Control  
Document Control Table  
Field  Value  
Document ID  PDX-ENG -STD-001 
Owner  Anjani Kumar Singh (Engineering)  
Custodian  Engineering Leadership, Predixion AI  
Review Cycle  Every 6 months, or after any major incident / audit finding  
Storage Location  GitHub repository predixion -ai/engineering -handbook  (source of truth)  
Distribution  Internal only. Sharing outside Digital Outcomes Private Limited requires MD approval  
Supersedes  None (initial release)  
Revision History  
Version  Date  Author  Description of Change  Approved By  
0.1.0  12-07-2026  Anjani Kumar Singh  Initial draft  — 
1.0.0  13-07-2026  Anjani Kumar Singh  First approved release  Vaibhav Goyal  
Definitions & Acronyms  
Term  Definition  
ADR  Architecture Decision Record — a short document capturing a significant technical decision, its 
context, and consequences  
AKS Azure Kubernetes Service  
BFSI  Banking, Financial Services and Insurance — Predixion AI’s primary client vertical  
CI/CD  Continuous Integration / Continuous Delivery (or Deployment)  
CODEOWNERS  GitHub file mapping paths to mandatory reviewers  
DPDP  Digital Personal Data Protection Act, 2023 (India)  
DR Disaster Recovery  
GitOps  Operating model where Git is the single source of truth for both application and infrastructure 
state  
IaC Infrastructure as Code  
OIDC  OpenID Connect — used for keyless federation between GitHub Actions and Azure  
PII Personally Identifiable Information  
PR Pull Request  
RBAC  Role -Based Access Control  
RCA Root Cause Analysis  
RPO / RTO  Recovery Point Objective / Recovery Time Objective  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 3 of 52 Term  Definition  
SAST / DAST  Static / Dynamic Application Security Testing  
SBOM  Software Bill of Materials  
SLA / SLO / SLI  Service Level Agreement / Objective / Indicator  
SLSA  Supply -chain Levels for Software Artifacts  
SemVer  Semantic Versioning (MAJOR.MINOR.PATCH)  
SOW  Statement of Work  
TBD Trunk -Based Development  
UAT User Acceptance Testing environment  
VAPT  Vulnerability Assessment and Penetration Testing  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 4 of 52 Table of Contents  
1. Engineering Principles  
2. GitHub Organization Structure  
3. Repository Structure  
4. Branching Strategy  
5. Commit Standards  
6. Pull Request Standards  
7. Versioning & Releases  
8. CI/CD  
9. Testing Strategy  
10. Code Quality  
11. Security (DevSecOps)  
12. Infrastructure (Terraform)  
13. Docker Standards  
14. Documentation Standards  
15. Observability  
16. Deployment Strategy  
17. Compliance  
18. Repository Governance  
19. Developer Experience  
20. Checklists  
21. Reference GitHub Files  
22. Best Practices Rationale  
23. Migration Roadmap: Startup to Enterprise  
Appendices: Glossary  · References  · Appendix A: Sample Artifacts  · Index  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 5 of 52 Section 1: Engineering Principles  
These principles are the constitution of Predixion AI engineering. Every standard in this handbook derives from 
one or more of them. When a situation is not covered by an explicit rule, engineers must reason from these 
principles.  
1.1 Scalability  
Principle.  Systems, repositories, and processes must work equally well with 5 engineers and 500, with 1 tenant 
and 1,000 tenants.  
Why it exists.  Predixion AI operates multi -tenant SaaS (VOIZ, KOLLECT, LEADX, AGENTX) for BFSI clients whose call 
volumes are bursty and seasonal (collections cycles, campaign pulses). Architectural and organizational decisions 
that assume “small” become the most expensive rework later. Repository layout, CI design, and access models 
must be chosen so that adding a team, a tenant, or a service is an O(1) operation, not a reorganization.  
1.2 Maintainability  
Principle.  Code is read 10× more often than it is written. Optimize for the next engineer, not the current one.  
Why it exists.  Team composition changes; client escalations demand that any senior engineer can open any 
repository and become productive within hours. Maintainability is enforced through consistent structure (Section 
3), style automation (Section 10), and mandatory documentation (Section 14) — not through goodwill.  
1.3 Reliability  
Principle.  Production behavior must be predictable, measurable, and recoverable. Every service defines SLOs and 
every deployment defines a rollback.  
Why it exists.  Our platforms sit in the revenue path of clients (collections, lead conversion, outbound voice). An 
outage is not an inconvenience — it is a contractual and reputational event, often with penalty clauses. Reliability 
is engineered (health checks, canaries, error budgets), never assumed.  
1.4 Security by Design  
Principle.  Security controls are designed into systems from the first commit, not audited in afterwards.  
Why it exists.  BFSI clients subject Predixion AI to vendor security audits (SBOM requests, DR evidence, privileged -
access reviews, VAPT). Retrofitting security is 10 –100× more expensive than building it in, and a single incident 
involving borrower PII would be existential. Every repository ships with threat -model notes, scanning pipelines, 
and least -privilege access from day one.  
1.5 Shift -Left Testing  
Principle.  Defects must be caught as early — as far “left” in the lifecycle — as possible: in the IDE, in pre -commit, 
in PR CI, before they ever reach UAT or production.  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 6 of 52 Why it exists.  The cost of a defect grows exponentially with the stage at which it is found. A lint error costs 
seconds; a production defect in a live collections campaign costs client trust, emergency hotfixes, and RCA reports. 
Pre-commit hooks, PR gates, and contract tests are cheaper than incident bridges.  
1.6 Infrastructure as Code (IaC)  
Principle.  All infrastructure — Azure resources, DNS, Key Vault policies, AKS clusters, networking — is declared in 
Terraform and changed only via reviewed pull requests.  
Why it exists.  Manually clicked (“ClickOps”) infrastructure is unreproducible, unauditable, and drifts. IaC gives us: 
reproducible environments (Dev/UAT/Prod parity), disaster recovery by re -apply, audit trails for compliance (ISO 
27001 change management), and reviewable blast -radius before changes execute.  
1.7 GitOps  
Principle.  Git is the single source of truth for the desired state of both applications and infrastructure. 
Deployments are triggered by Git events (merges, tags), never by ad -hoc commands.  
Why it exists.  If production state can diverge from Git, then Git history stops being an audit log and rollback stops 
being trustworthy. GitOps makes “what is running in production?” answerable by reading a tag, and makes every 
production change attributable to a reviewed commit — a direct requirement of SOC 2 change -management 
controls.  
1.8 Immutable Deployments  
Principle.  Artifacts (container images) are built once, signed, and promoted unchanged through Dev → UAT → 
Prod. Servers and containers are replaced, never patched in place.  
Why it exists.  “It worked in UAT” is only meaningful if production runs the identical bytes  tested in UAT. 
Rebuilding per environment reintroduces variability (dependency drift, build -time differences). Immutability also 
makes rollback trivial: redeploy the previous image digest.  
1.9 Least Privilege  
Principle.  Every human, service, token, and pipeline receives the minimum access required, for the minimum time 
required.  
Why it exists.  Most breaches escalate through over -privileged credentials. Least privilege bounds blast radius: a 
compromised CI token that can only push to one ACR repository cannot exfiltrate Key Vault secrets. It is also an 
explicit control in ISO 27001 (A.8.2/A.8.3) and every BFSI vendor questionnaire we answer.  
1.10 Zero Trust  
Principle.  No implicit trust based on network location, prior authentication, or organizational membership. Every 
request is authenticated, authorized, and encrypted; every identity is verified continuously.  
Why it exists.  Our workloads span GitHub cloud, Azure, SIP/telephony infrastructure, and client integrations. A 
perimeter model fails the moment any one component is compromised. Zero Trust (OIDC federation instead of 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 7 of 52 long -lived secrets, per -environment identities, mTLS between services) means compromise of one layer does not 
cascade.  
1.11 Observability  
Principle.  Every service must answer three questions in production without code changes: What is happening 
(metrics)? Why (traces)? What exactly occurred (logs)?  
Why it exists.  Voice and agentic AI pipelines fail in ways unit tests cannot predict (ASR degradation, telephony 
jitter, LLM latency spikes, prompt regressions). Debugging without telemetry means reproducing in production — 
unacceptable. Observability converts incidents from archaeology into queries, and SLO dashboards convert 
reliability from a feeling into a number.  
1.12 Automation First  
Principle.  Any task performed more than twice must be automated. Humans make decisions; machines execute 
procedures.  
Why it exists.  Manual procedures are unrepeatable, undocumented, and error -prone precisely when stakes are 
highest (3 a.m. hotfixes). Automation (CI/CD, release scripts, bootstrap scripts) encodes institutional knowledge 
into executable form that survives personnel changes and scales headcount -free.  
1.13 Documentation First  
Principle.  A feature, service, or decision does not exist until it is documented. Significant designs begin as written 
ADRs, not verbal agreements.  
Why it exists.  Undocumented systems concentrate knowledge in individuals, creating bus -factor risk and 
onboarding cost. Written decisions (ADRs) prevent re -litigating the same debates and give auditors and new 
engineers the “why,” not just the “what.”  
1.14 Everything Version Controlled  
Principle.  Code, infrastructure, pipelines, prompts, agent configurations, dashboards, runbooks, and this 
handbook itself live in Git. If it affects production behavior, it is version controlled.  
Why it exists.  Version control provides the four properties every regulated engineering organization needs: 
history (who/what/when/why), reviewability (change control), reversibility (rollback), and reproducibility (rebuild 
any state). For an agentic AI company, this explicitly includes prompt versioning  — a prompt change can alter 
production behavior as much as a code change and is governed identically.  
Anti -patterns (Section 1)  
• “We’ll add tests/security/docs later” — later never arrives; the standard is at inception.  
• Snowflake environments configured by hand.  
• Tribal knowledge as the deployment manual.  
• Prompts edited directly in production dashboards without Git history.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 8 of 52 Section 2: GitHub Organization Structure  
2.1 Organization Hierarchy  
Predixion AI operates a single GitHub Enterprise organization : predixion -ai. A single organization (rather than 
one per product) maximizes code discovery, enables org -wide security policies, and simplifies SSO/SCIM 
administration. Product separation is achieved with teams, topics, and naming conventions , not separate orgs.  
predixion -ai (GitHub Enterprise Organization)  
├── Teams  
│   ├── engineering            (parent team — all engineers)  
│   │   ├── team -voiz          (voice agent platform)  
│   │   ├── team -kollect       (collections automation)  
│   │   ├── team -leadx         (lead qualification)  
│   │   └── team-agentx        (agent orchestration platform)  
│   │    
│   ├── devops                 (CI/CD, Terraform, Azure)  
│   ├── security               (security reviews, incident response)  
│   ├── qa                     (test engineering)  
│   └── leadership             (MD, co -founder, engineering lead)  
└── Repositories (see naming below)  
Team rules:  
• Teams are the only  unit of repository access. Individual collaborator grants are prohibited (exception: 
short -lived external auditor access, time -boxed and logged).  
• Nested teams inherit membership upward: team-voiz  ⊂ engineering . 
• Team maintainers are the respective engineering leads; org owners are limited to 2–3 people  (MD + 
engineering lead + break -glass account).  
2.2 Repository Naming Conventions  
Format: <product|domain> -<component> -<type>  — lowercase, hyphen -separated, no underscores, no camelCase.  
Pattern  Example  Used for  
<product> -api kollect-api Backend service  
<product> -web kollect-web Frontend application  
<product> -worker-<name>  voiz-worker-dialer  Async workers / consumers  
lib-<lang>-<name>  lib-py-telephony  Shared internal libraries  
sdk-<lang>-<product>  sdk-node-voiz  Client -facing SDKs  
infra-<scope>  infra-azure-core , infra-aks Terraform / infrastructure  
template -<type>  template -python-service  Template repositories  
docs-<scope>  docs-engineering -handbook  Documentation repos  
ops-<scope>  ops-runbooks  Operational tooling  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 9 of 52 Rules:  names must be self -descriptive without opening the repo; never encode environment in the name 
(kollect-api-prod  is prohibited — environments are branches/tags/deploy targets, not repos); renames require 
Engineering Lead approval and a redirect notice in the old README.  
2.3 Repository Description, Topics, and Pinned Repositories  
• Description (mandatory):  one sentence, format: “[What it is] for [which product], [key tech]” . Example: 
“Outbound dialer worker for VOIZ; FreeSWITCH + LiveKit, Python 3.12.”  
• Topics (mandatory, minimum 3):  product ( voiz , kollect , leadx , agentx , platform ), type (service , 
library , frontend , infrastructure , worker , sdk), primary language ( python , typescript , go, java , 
dotnet ), plus status topics production , experimental , or deprecated . 
• Pinned repositories (org profile):  the 6 pins are the entry points for any new engineer: engineering -
handbook , template -python-service , infra-azure-core , and the three flagship product APIs. Reviewed 
quarterly.  
2.4 Repository Visibility  
Visibility  Policy  
Private  Default for all repositories.  
Internal  Preferred for shared libraries/templates visible across the enterprise.  
Public  Requires MD + Security approval. Only for OSS SDKs / marketing samples. Must pass secret -scan history 
audit before flip.  
Visibility changes from private → public are treated as a security event : full git -history secret scan (gitleaks over all 
refs) and license review are mandatory first.  
2.5 Permissions Model  
Role  Granted to  Rights  
Read  All of engineering  (default, internal 
transparency)  Clone, open issues  
Triage  QA on product repos  Manage issues/PR labels  
Write  Owning team  Push branches, open PRs (cannot push to protected 
branches)  
Maintain  Team lead of owning team  Manage settings except security/deletion  
Admin  devops  team + org owners only  Branch protection, secrets, webhooks  
Admin rules:  no individual engineer holds Admin on any production repository. Admin actions are audited 
quarterly (Section 18.6). The org -owner “break -glass” account has hardware -key 2FA, is stored in the leadership 
password vault, and every use requires a post -hoc incident note.  
2.6 Branch Protection (Org Standard)  
Applied via organization rulesets to main  (and release/* ) on all production repositories:  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 10 of 52 • Require pull request before merging; 1 approval minimum  (2 for infra-* and anything touching 
auth/payment/PII paths — enforced via CODEOWNERS).  
• Require review from Code Owners.  
• Dismiss stale approvals on new commits.  
• Require status checks: ci / lint , ci / test , ci / build , security / codeql , security / secrets . 
• Require branches up to date before merge.  
• Require signed commits.  
• Require linear history (squash merges only on main ). 
• Block force pushes and deletions; restrict who can push (nobody directly — PRs only, including admins: 
“Do not allow bypassing” enabled).  
• Require conversation resolution before merge.  
2.7 CODEOWNERS  
Every repository must contain .github/CODEOWNERS . Ownership must resolve to teams , never individuals 
(individuals go on leave; teams do not). Critical paths get stricter owners:  
# Default owners  
*                       @predixion -ai/team-kollect  
 
# Infrastructure & pipelines require DevOps review  
/terraform/             @predixion -ai/devops  
/.github/workflows/     @predixion -ai/devops  
 
# Security -sensitive paths require Security review  
/src/auth/              @predixion -ai/security @predixion -ai/team-kollect  
/src/payments/          @predixion -ai/security @predixion -ai/team-kollect  
/prompts/               @predixion -ai/team-agentx @predixion -ai/security  
SECURITY.md             @predixion -ai/security  
2.8 Labels, Milestones, and Projects  
Org-standard label taxonomy  (synchronized to every repo via automation):  
Category  Labels  
Type  type: bug , type: feature , type: refactor , type: security , type: docs , type: tech -debt  
Priority  priority: P0 -critical , priority: P1 -high , priority: P2 -medium , priority: P3 -low 
Status  status: triage , status: blocked , status: in -progress , status: needs -review  
Area  area: api , area: telephony , area: llm , area: infra , area: billing , area: frontend  
Client  client: <codename>  (never real client names in public metadata)  
Milestones  map to releases ( v2.4.0 ) or client commitments ( sprint-2026-Q3-2). GitHub Projects  are org -level, 
one board per product plus one cross -cutting platform -roadmap ; issues live in repos and are attached to projects 
(never project -only drafts for engineering work).  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 11 of 52 2.9 Issue, PR, and Security Templates  
Every repository (inherited from the org .github  repo unless overridden) must ship:  
• ISSUE_TEMPLATE/bug_report.yml , feature_request.yml , security_report.yml  (the latter redirects to 
private vulnerability reporting), plus config.yml  disabling blank issues.  
• PULL_REQUEST_TEMPLATE.md  (Section 21.3).  
• SECURITY.md  with disclosure policy, supported versions, and the security team contact.  
The org -level .github  repository  hosts default community -health files, reusable workflows, and the label -sync 
configuration — one place to update, everywhere inherited.  
2.10 Secrets Hierarchy and Azure Key Vault Integration  
Secret precedence and placement (most -shared to most -specific):  
Level  Use for  Examples  
Organization 
secrets  Values common to many repos, low 
sensitivity  ACR_REGISTRY_NAME , Slack webhook for CI 
notifications  
Repository secrets  Repo -specific, non -production  Sonar token, test -account IDs  
Environment 
secrets  Anything production/UAT -scoped  AZURE_CLIENT_ID  per environment, deploy 
credentials  
Cardinal rules:  
1. Application runtime secrets never live in GitHub.  They live in Azure Key Vault  (one vault per 
environment: kv-pdx-dev, kv-pdx-uat, kv-pdx-prod ) and are consumed at runtime via Managed Identity 
+ CSI Secret Store (AKS) or App Service Key Vault references.  
2. CI authenticates to Azure via OIDC federation  (azure/login  with federated credentials) — no long -lived 
Azure service -principal secrets in GitHub . The only GitHub secrets are the three non -secret identifiers 
(AZURE_CLIENT_ID , AZURE_TENANT_ID , AZURE_SUBSCRIPTION_ID ) plus third -party tokens with no Azure 
equivalent.  
3. Environment secrets for production  are gated by environment protection rules : required reviewers 
(Engineering Lead + DevOps), deployment branch policy (tags matching v* only), and optional wait timers.  
4. Rotation: 90 days for third -party tokens; Key Vault secrets rotated per Section 11.12; every rotation 
logged.  
2.11 Repository Lifecycle  
proposed → active → maintenance → deprecated → archived  
Stage  Criteria  Required actions  
Proposed  New repo request approved 
(Section 20.1 checklist)  Created from template repo only; ownership assigned  
Active  Under development / in 
production  Full CI, branch protection, on -call ownership  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 12 of 52 Stage  Criteria  Required actions  
Maintenance  Feature -complete, security fixes 
only  Topic maintenance ; Dependabot security -only  
Deprecated  Replacement exists  Topic deprecated ; README banner naming successor + 
sunset date; no new features accepted  
Archived  Sunset date passed; no production 
traffic 90+ days  Final release tagged; secrets deleted; webhooks removed; 
repo archived (read -only)  
Archival policy:  archiving requires Engineering Lead sign -off and confirmation that (a) no CI/CD or client 
integration references the repo, (b) documentation is migrated, (c) a final annotated tag archive/YYYY -MM-DD 
exists. Archived repos are never deleted  — they are audit evidence. Repos with zero commits and zero deploy 
references for 12 months are flagged by a quarterly automation for archival review.  
Template repositories:  all new repos must be instantiated from an approved template -* repo (Python service, 
Node service, React app, Terraform module, library). Templates ship with CI workflows, pre -commit config, 
CODEOWNERS stub, Dockerfile, docs skeleton, and devcontainer — so a new service is compliant on day zero.  
Repository ownership:  every repository lists exactly one owning team in CODEOWNERS and in the README’s 
“Ownership” section (team, escalation contact, Slack channel). Unowned repositories are a governance violation 
flagged in quarterly audits.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 13 of 52 Section 3: Repository Structure  
3.1 Canonical Service Repository Layout  
All repositories derive from this canonical layout. Directories not needed may be omitted, but when present they 
must carry these names and meanings — consistency is what makes hundreds of repos navigable.  
<repo>/  
├── .github/                # GitHub -native automation & governance  
│   ├── workflows/          #   CI/CD pipelines (ci.yml, cd.yml, security.yml…)  
│   ├── ISSUE_TEMPLATE/     #   Structured issue forms  
│   ├── PULL_REQUEST_TEMPLATE.md  
│   ├── CODEOWNERS  
│   └── dependabot.yml  
├── src/                    # Application source code (the ONLY runtime code root)  
├── tests/                  # All automated tests, mirroring src/ layout  
│   ├── unit/  
│   ├── integration/  
│   ├── contract/  
│   └── e2e/  
├── api/                    # API contracts: OpenAPI specs, protobuf/gRPC IDL,  
│                           #   AsyncAPI for event schemas. Contract -first source of truth.  
├── migrations/             # Database migration scripts (Alembic/Flyway/knex),  
│                           #   sequential, immutable once merged  
├── docs/                   # Repository documentation  
│   ├── architecture.md     #   + diagrams (Mermaid source committed)  
│   ├── runbooks/           #   Operational procedures per failure mode  
│   ├── adr/                #   Architecture Decision Records (ADR -0001-….md)  
│   └── api/                #   Rendered/authored API docs  
├── deployment/             # Deployment descriptors: Helm charts / K8s manifests /  
│                           #   App Service configs, per -environment values files  
├── docker/                 # Dockerfile(s), .dockerignore, compose files for local dev  
├── terraform/              # Service -scoped infrastructure (module consumers only;  
│                           #   shared modules live in infra -* repos)  
├── config/                 # Non -secret configuration: defaults, feature -flag  
│                           #   definitions, environment schemas. NO secrets, ever.  
├── scripts/                # Automation: bootstrap.sh, db -seed, release helpers.  
│                           #   Every script has a --help and is idempotent.  
├── monitoring/             # Dashboards -as-code (Grafana JSON), alert rules,  
│                           #   SLO definitions  
├── security/               # Threat model, security notes, VAPT remediation log  
├── examples/               # Runnable usage examples (mandatory for libs/SDKs)  
├── assets/                 # Static assets: images, seeds, fixtures (small files  
│                           #   only; large binaries → Azure Blob, referenced)  
├── prompts/                # (AI services) versioned system prompts & prompt tests  
├── .devcontainer/          # Dev Container definition (Section 19)  
├── .pre -commit-config.yaml  
├── Makefile                # Uniform verbs: make setup|lint|test|build|run  
├── README.md  CHANGELOG.md  CONTRIBUTING.md  SECURITY.md  LICENSE  CODE_OF_CONDUCT.md  
└── .gitignore  .editorconfig  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 14 of 52 3.2 Per -Archetype Variations  
Archetype  Deltas from canonical  
Backend service  Full layout as above. src/  follows language convention ( src/app  Python packages; 
src/main/java  for Java; cmd/  + internal/  for Go).  
Frontend (React)  src/components|pages|hooks|store|services|styles ; public/  replaces assets/ ; api/  
holds the OpenAPI client -generation config; no migrations/ . 
Worker / 
consumer  Adds src/handlers/  (one handler per message type) and docs/dlq -runbook.md  (dead -letter 
handling is mandatory documentation).  
Library  No deployment/ , docker/  optional; examples/  mandatory; docs/api/  auto -generated 
(Sphinx/TypeDoc/Javadoc); strict SemVer discipline.  
SDK Library layout + examples/quickstart  per supported runtime + generated -client pipeline 
from api/  contracts of the source service.  
Terraform / 
Infrastructure  modules/<name>/  (reusable), environments/{dev,uat,prod}/  (compositions), policies/  
(Azure Policy as code), tests/  (Terratest / terraform test ). No src/ . 
Why each directory exists (rationale digest):  src–tests  mirroring makes coverage gaps visible; api/  first enables 
consumer -driven contracts and generated SDKs; migrations/  immutability guarantees replayable schema history 
for DR; docs/adr/  preserves decision context for audits and new joiners; deployment/  + terraform/  in-repo keeps 
a service self -describing (GitOps); monitoring/  as code means dashboards survive Grafana reinstalls and are 
reviewed like code; security/  gives auditors a single landing place per repo; prompts/  puts LLM behavior under 
the same change control as code — a Predixion -specific mandate.  
Anti -patterns  
• Code outside src/  (root -level utils.py  sprawl).  
• Tests colocated inconsistently or absent tests/  mirror.  
• Secrets in config/  “just for local” — use .env.example  + Key Vault.  
• Documentation in wikis/Notion instead of docs/  (wikis are not versioned with the code they describe).  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 15 of 52 Section 4: Branching Strategy  
4.1 Model Comparison  
Model  Strengths  Weaknesses  Fit for 
Predixion  
Git Flow  Explicit release/hotfix 
semantics; suits boxed 
releases  Heavy; long -lived develop  diverges; 
merge hell; slows CD  ✗ Too heavy 
for SaaS  
GitHub Flow  Simple: branch → PR → 
merge → deploy  No native answer for staged 
environments (UAT), release stabilization, 
or hotfixing an older version  Partial  
Trunk -Based 
Development  Small PRs, minimal 
divergence, fastest 
integration, best CI signal  Requires strong feature -flag discipline 
and mature CI  ✓ Core  
Release Flow 
(Microsoft)  TBD + short -lived release/*  
branches for stabilization & 
hotfix  Slight branch overhead  ✓ Complement  
Hybrid (TBD + 
Release Flow)  Trunk velocity + release/hotfix 
rigor for regulated clients  Needs clear rules (this section)  ✓ Adopted  
4.2 Adopted Standard: Trunk -Based Development with Release Branches  
Decision.  Predixion AI adopts Trunk -Based Development with short -lived release branches (Release Flow) . 
Rationale: our SaaS platforms deploy continuously to Dev, but BFSI clients require staged UAT sign -off and the 
ability to hotfix a certified version without shipping unreleased work — exactly what release branches provide, 
without Git Flow’s permanent develop  divergence. There is no permanent develop  branch . 
gitGraph  
    commit id: "feat: pulse billing"  
    commit id: "fix: retry logic"  
    branch release/2.4  
    commit id: "rc tag v2.4.0 -rc.1" tag: "v2.4.0 -rc.1"  
    checkout main  
    commit id: "feat: next work continues"  
    checkout release/2.4  
    commit id: "fix: uat finding (cherry -pick)"  
    commit id: "release" tag: "v2.4.0"  
    checkout main  
    commit id: "feat: more work"  
    checkout release/2.4  
    commit id: "hotfix" tag: "v2.4.1"  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 16 of 52  
4.3 Branch Catalogue and Lifecycles  
Branch  Pattern  Created 
from  Merges to  Lifetime  Purpose / lifecycle  
main  main  — — Permanent  The trunk. Always 
releasable. Protected 
(Section 2.6). Every 
commit arrives via 
squash -merged PR. 
Deploys automatically 
to Dev. 
feature  feature/<ticket> -
<slug>  main  main  ≤ 3 days  One logical change. 
Rebase on main  daily. 
Deleted on merge. 
Work >3 days must be 
sliced or flag -guarded.  
bugfix  bugfix/<ticket> -
<slug>  main  main  ≤ 2 days  Non -urgent defect fixes. 
Same mechanics as 
feature.  
release  release/<MAJOR.MINOR>  main  at cut  — (fixes flow 
main→release)  Until next 
release +1  Stabilization line. Cut 
when a release 
candidate enters UAT. 
Only cherry -picked fixes 
land here; all fixes are 
committed to main  first, 
then cherry -picked 
(prevents regression -by-
omission). Tagged 
vX.Y.0-rc.N  for UAT, 
vX.Y.0  for production.  
hotfix  hotfix/<ticket> -
<slug>  latest 
release/*  
(or prod 
tag) release branch 
+ cherry -pick to 
main  Hours  Emergency production 
fix. Follows the 
expedited approval path 
(Section 18.5). Produces 
patch tag vX.Y.Z+1 . 
experiment  experiment/<slug>  main  Usually never  ≤ 2 weeks  Throwaway exploration; 
CI runs but no deploy; 
deleted, never merged 
directly — learnings re -
implemented as clean 
features.  
spike  spike/<ticket> -<slug>  main  Never  ≤ 5 days  Time -boxed research 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 17 of 52 Branch  Pattern  Created 
from  Merges to  Lifetime  Purpose / lifecycle  
answering a specific 
question; output is an 
ADR or ticket comment, 
not merged code.  
support  support/<major>  Old release 
tag — Contractual  Long -term support line 
for a client contractually 
pinned to an old major 
(e.g., an on -prem BFSI 
deployment). Security 
fixes only. Requires MD 
approval to create.  
maintenance  maintenance/<slug>  main  main  ≤ 2 days  Dependency bumps, 
chores, tooling — same 
mechanics as feature; 
label distinguishes 
intent for changelog 
automation.  
Global rules:  branch names are lowercase -hyphenated and reference a ticket ( feature/PDX -482-pulse-billing ); 
no personal branches on origin older than 14 days (auto -flagged); no branch may be a merge target except main  
and release/* . 
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 18 of 52 Section 5: Commit Standards  
5.1 Conventional Commits (Mandatory)  
All commits merged to main  follow Conventional Commits 1.0.0 , enforced by commitlint in pre -commit and CI:  
<type>(<scope>)!: <imperative summary ≤ 72 chars>  
 
<body: what & why, wrapped at 100 chars>  
 
<footer: BREAKING CHANGE: …, Refs: PDX -123, Co-authored -by: …>  
5.2 Type Catalogue  
Type  Use for  SemVer effect  
feat  New user -facing capability  MINOR  
fix Bug fix  PATCH  
refactor  Code change, no behavior change  PATCH  
perf  Performance improvement  PATCH  
docs  Documentation only  none  
style  Formatting/whitespace only  none  
test  Adding/fixing tests only  none  
ci Pipeline/workflow changes  none  
build  Build system, Docker, packaging  PATCH  
chore  Housekeeping not covered above  none  
revert  Reverts a prior commit ( revert: feat(...): … , footer 
Reverts: <sha> ) mirrors reverted change  
security  Security fix/hardening (triggers security -release notes)  PATCH (or higher per impact)  
deps  Dependency updates  PATCH  
migration  Database/schema migrations  PATCH; flags deploy -time 
migration step  
infra  Terraform/infrastructure changes  per plan impact  
Any type with ! or a BREAKING CHANGE:  footer ⇒ MAJOR . 
5.3 Examples  
feat(billing): add pulse -based billing for concurrent channel usage  
 
Introduces per -pulse metering so client invoices reflect 30 -second  
pulses instead of per -minute rounding. Adds pulse_rate to tenant  
config with backward -compatible default of per -minute.  
 
Refs: PDX -517 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 19 of 52 fix(dialer)!: drop legacy amd_v1 answering -machine detection  
 
BREAKING CHANGE: tenants must migrate to amd_v2 config keys before  
upgrading; see docs/migrations/amd -v2.md.  
Refs: PDX -533 
security(auth): rotate JWT signing to RS256 and enforce kid validation  
migration(kollect): add settlement_offers table with tenant_id index  
infra(aks): enable workload identity on prod node pools  
revert: feat(billing): add pulse -based billing (Reverts: 9f2c1ab)  
5.4 Semantic Version Generation  
Versioning is fully automated by semantic -release  from commit history at release time: it scans commits since the 
last tag, computes the bump ( feat →minor, fix|perf|… →patch, BREAKING CHANGE →major), generates 
CHANGELOG.md , creates the annotated tag and GitHub Release. Humans never hand -pick version numbers; if the 
changelog reads wrong, the commits were wrong — fix the discipline, not the tag. Scopes ( billing , dialer , auth , 
infra ) must come from the repo’s documented scope list in CONTRIBUTING.md  so changelogs group coherently.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 20 of 52 Section 6: Pull Request Standards  
6.1 PR Rules  
• Small:  target ≤ 400 changed lines (excluding generated files/lockfiles). PRs > 800 lines are auto -labeled 
needs-splitting  and require lead justification. Review quality collapses beyond ~400 lines — this is the 
single highest -leverage review rule.  
• One concern per PR.  Refactors ride separately from features.  
• Draft until CI is green.  Reviewers’ time is spent only on passing code.  
• Linked issue mandatory  (Refs: PDX -###) — traceability from requirement → code → deploy is an audit 
requirement.  
• Description tells the story:  what, why, how verified. “See title” is a rejected description.  
• Author responds to every comment; unresolved conversations block merge (org ruleset).  
• Self-review first:  authors annotate their own diff before requesting review.  
6.2 PR Template Content (full file in Section 21.3)  
The template forces declaration of: summary & linked issue; type of change; screenshots/recordings  (mandatory 
for UI changes); architecture changes  (link to updated diagram/ADR); testing evidence  (what ran, coverage delta, 
manual steps); security impact  (auth, PII, secrets, new dependencies — triggers Security codeowner review); 
performance impact  (benchmarks for hot paths); breaking changes & migration plan ; rollback strategy  (how this 
change is reverted in production — “redeploy previous tag” is acceptable only if true, e.g., no irreversible 
migration); documentation updates  (README/runbook/CHANGELOG touched or N/A justified).  
6.3 Approval Policy  
Change class  Required approvals  
Standard code change  1 owning -team engineer (Project Lead or delegate)  
Security -sensitive paths (auth, PII, payments, 
prompts)  + 1 security  codeowner  
terraform/ , .github/workflows/  + 1 devops  codeowner  
Breaking change / public API  + Engineering Lead  
Production release PR (release branch tag)  Per Section 18.4 approval matrix (incl.  CEO/MD sign -off on 
production release tags)  
6.4 Review Checklist (reviewer obligations)  
Correctness against the ticket; tests exist and test the change (not just execute it); error handling and timeouts on 
all I/O; no secrets/PII in code or logs; input validation at trust boundaries; migration reversibility; observability 
(new code paths emit metrics/logs/traces); naming and readability; performance of queries (indexes, N+1); 
backward compatibility of APIs and events; docs updated. Reviewers approve only what they would be willing to 
support on -call. 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 21 of 52 6.5 Merge Strategy  
Strategy  When used  Rationale  
Squash 
merge  Default — all PRs into main  One PR = one atomic, revertible, conventional commit; keeps 
trunk linear; PR title becomes the commit message (validated 
by commitlint)  
Merge 
commit  Only release/*  back -merge 
bookkeeping and repo -import 
events  Preserves the fact that a branch landed, where that history 
matters  
Rebase 
merge  Disabled org -wide  Rewrites contributor SHAs, breaks signed commits, loses PR 
atomicity  
Cherry -picks to release/*  use git cherry -pick -x to retain provenance.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 22 of 52 Section 7: Versioning & Releases  
7.1 Semantic Versioning  
All deployables and libraries use SemVer 2.0.0 : MAJOR.MINOR.PATCH[ -PRERELEASE][+BUILD] . 
• MAJOR  — breaking API/contract/behavior change; requires migration guide + Engineering Lead approval 
+ client -communication plan (BFSI clients validate majors in their own UAT).  
• MINOR  — backward -compatible features.  
• PATCH  — backward -compatible fixes; hotfixes are always patches on the affected release line.  
• Pre-releases  — v2.4.0-rc.1 , -rc.2  … deployed to UAT only. An RC that passes UAT is re-tagged, not 
rebuilt : v2.4.0  points at the same commit and the same container digest is promoted (immutability, 
Section 1.8).  
• Internal 0.x is permitted only pre -GA; anything a client touches is ≥ 1.0.0.  
7.2 Release Types & Cadence  
Type  Source  Cadence  Path  
Minor 
release  release/X.Y  cut from 
main  Bi-weekly (per 
product train)  Dev (continuous) → RC to UAT → sign -off → Prod  
Patch 
release  Cherry -picks onto 
release/X.Y  As needed  UAT smoke → Prod  
Hotfix  hotfix/*  off release 
line Emergency  Expedited path (Section 18.5): smoke suite + 2 
approvals, full regression retro -actively  
Major 
release  Planned program  Quarterly at most  Full regression + client comms + migration guide  
7.3 Tags, Releases, Notes, Changelog — All Automated  
• Git tags:  annotated + signed , v-prefixed ( v2.4.1 ). Tag creation is restricted to the release workflow 
identity; humans cannot push v* tags (org ruleset).  
• GitHub Releases:  created by semantic -release; body = generated notes grouped by commit type (Features 
/ Fixes / Security / Breaking Changes / Dependencies), plus artifacts: SBOM (SPDX), image digest list, 
provenance attestation.  
• CHANGELOG.md:  maintained by semantic -release; hand edits limited to the “Upgrade notes” section.  
• Release notes for clients:  a sanitized external variant is generated from the same data (internal ticket IDs 
stripped) for client -facing majors/minors.  
7.4 Rollback Versioning  
Rollbacks never reuse or delete tags . Rolling production back from v2.4.1  → v2.4.0  redeploys the v2.4.0  image 
digest; the incident record notes it. If a broken release must be superseded, ship v2.4.2  containing the revert 
(revert:  commits), so history remains monotonic and auditable. Database rollbacks follow the expand/contract 
rules of Section 16.5 — schema is rolled forward  to compatibility, not backward.  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 23 of 52 Sample release (KOLLECT):  v2.4.0  — Features: pulse billing (PDX -517), settlement -offer engine v2 (PDX -528). 
Fixes: dialer retry storm (PDX -531). Security: JWT RS256 rotation. Breaking: none. Artifacts: kollect-
api@sha256:ab12… , SBOM kollect-api-2.4.0.spdx.json , signed provenance.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 24 of 52 Section 8: CI/CD  
8.1 Pipeline Architecture  
CI/CD is built on GitHub Actions  with reusable workflows  hosted in predixion -ai/.github  — product repos 
contain thin callers only, so pipeline upgrades roll out org -wide from one PR.  
flowchart LR  
    A[PR opened] --> B[ci.yml: lint · test · build · scan]  
    B -->|merge to main| C[cd.yml: build+sign image → deploy Dev]  
    C --> D[nightly.yml: e2e · load · full security]  
    C -->|release cut| E[release.yml: RC tag → deploy UAT]  
    E -->|UAT sign -off + approvals| F[promote same digest → Prod canary]  
    F -->|SLO gates pass| G[full rollout + post -deploy validation]  
    F -->|gates fail| H[auto rollback + notify]  
8.2 Workflow Catalogue  
Workflow  Trigger  Purpose  
ci.yml  pull_request , push to 
feature/**  Lint, format check, unit + integration tests, coverage gate, 
container build (no push), SAST, secret scan, license scan  
cd.yml  push to main  Build+sign image, SBOM, push to ACR, deploy Dev, smoke 
tests  
release.yml  tag v*-rc.*  / v* Promote immutable digest UAT → Prod with approval gates, 
canary, post -deploy validation  
hotfix.yml  push to hotfix/**  Expedited: critical tests + smoke + scans; deploy path per 
Section 18.5  
nightly.yml  schedule  (cron)  Full e2e, load/performance baselines, deep dependency scan, 
chaos smoke  
security.yml  PR + schedule  weekly  CodeQL, container scan (Trivy), IaC scan (Checkov/tfsec), 
secret scan (gitleaks full history weekly)  
terraform.yml  PR touching terraform/  fmt, validate, tflint, checkov, plan  posted to PR; apply  on 
merge with environment approvals  
docker.yml  Dockerfile changes  Hadolint, build matrix, Trivy, image -size budget check  
deps.yml  Dependabot/Renovate PRs  Auto -test; auto -merge patch -level dev -deps when green  
labeler.yml , 
stale.yml  events/cron  Hygiene automation  
8.3 Stage Definitions  
Quality:  lint & formatting (fail on diff, never auto -fix in CI); unit tests (parallel, ≤ 5 min budget); integration tests 
against ephemeral dependencies (Testcontainers: Postgres, Redis, Kafka); contract tests  (Pact / schemathesis 
against api/  specs — provider verification blocks merges that break consumers); API tests (newman/schemathesis 
on the built container); coverage gate (Section 9.4).  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 25 of 52 Security (every PR):  CodeQL (SAST), gitleaks (secrets), dependency review action (blocks known -vulnerable or 
license -violating additions), license scan against the org allowlist (Apache -2.0/MIT/BSD ok; AGPL requires Security 
approval). Build:  multi -stage Docker build with layer caching ( cache-from: gha ); Trivy scan — fail on 
HIGH/CRITICAL with fix available;  SBOM  generated (Syft, SPDX) and attached; image + attestations signed with 
cosign via OIDC (keyless) ; provenance attestation (SLSA v1) via actions/attest -build-provenance . 
Deploy:  environment -scoped OIDC login to Azure; Helm upgrade (AKS) or slot swap (App Service); approval gates  
— GitHub Environments uat and production  with required reviewers (Section 18.4) and tag -only branch policy; 
canary  10% → 50% → 100% with automated SLO gate between steps (Section 16.2); blue -green  for stateful -
sensitive services;  automatic rollback  on failed post -deploy validation (smoke suite + error -rate/latency queries 
against Azure Monitor); notifications to Slack #deployments  and Teams (client -facing releases), email for 
production sign -off records.  
8.4 Platform Standards  
• Runners:  GitHub -hosted for generic builds; self-hosted runners in Azure (ephemeral, VM Scale Set, one 
job per VM)  for workloads needing VNet access (integration tests against private UAT resources, 
Terraform applies). Self -hosted runners never run PRs from forks.  
• Workflow permissions:  org default contents: read ; every workflow declares an explicit least -privilege 
permissions:  block; id-token: write  only in deploy jobs.  
• Reusable workflows + composite actions:  all common logic (setup -python -cached, docker -build -sign, 
azure -deploy) is versioned and consumed by tag; third -party actions are pinned to full commit SHA  and 
allow -listed at org level.  
• Matrix builds  for libraries/SDKs across supported runtimes (e.g., Python 3.11/3.12/3.13; Node 20/22).  
• Caching:  dependency caches keyed on lockfile hash; Docker layer cache via GHA cache; caches are never 
shared from PR (untrusted) to protected -branch contexts.  
• Budgets:  PR CI ≤ 10 min p95; flaky tests quarantined within 24 h (flake label + owner + fix SLA of one 
sprint).  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 26 of 52 Section 9: Testing Strategy  
9.1 The Testing Pyramid  
        ▲  Manual/exploratory (UAT sign -off only)  
        │  E2E / UI journeys        (few, critical paths)  
        │  API / Contract tests     (per endpoint & consumer)  
        │  Integration tests        (service + real deps in containers)  
        │  Unit tests               (thousands, milliseconds)  
        ▼ 
Cost and flakiness rise toward the top; therefore volume concentrates at the bottom. Anything provable by a unit 
test must not be proven by an E2E test.  
9.2 Test -Type Standards  
Type  Scope & rules  Runs  
Unit  Pure logic, no network/disk; deterministic; ≤ 100 ms each  Every PR  
Integration  Service + real Postgres/Redis/Kafka via Testcontainers; covers 
repositories, queues, external -client wrappers with WireMock  Every PR  
API Black -box against built container; schema -validated responses 
(schemathesis from OpenAPI)  Every PR  
Contract  Consumer -driven (Pact broker); provider verification mandatory 
before merge; protects VOIZ ↔KOLLECT ↔AGENTX event/API 
boundaries  Every PR + broker 
webhook  
UI Component tests (Testing Library/Playwright CT); visual regression on 
design -system components  Every FE PR  
E2E Playwright; ≤ 15 critical journeys per product (login → campaign → 
call → disposition → invoice); tagged @smoke  subset for deploy gates  Nightly + pre -
release  
Smoke  ≤ 3 min; health, auth, one golden path  Post -every -
deploy  
Regression  Full automated suite (all of the above)  Release 
candidates  
Performance/Load  k6; per -service baseline (RPS, p95, error rate) checked into 
tests/perf/ ; nightly trend vs.  baseline, fail on >10% p95 regression  Nightly + pre -
release  
Stress  Push past capacity to find the breaking point & failure mode (graceful 
degradation required)  Pre-major + 
capacity planning  
Soak  8–24 h at expected load; hunts leaks (memory, FD, connection pools) 
— critical for long -running FreeSWITCH/LiveKit media workloads  Weekly on Dev  
Chaos  Kill pods, inject latency into ASR/TTS/LLM dependencies, drop SIP 
trunks in UAT; verify retries, circuit breakers, DLQs behave  Monthly game -
days  
Security  SAST/DAST per Section 11; annual external VAPT; findings tracked to 
closure in security/  Continuous + 
annual  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 27 of 52 Type  Scope & rules  Runs  
Accessibility  axe-core in FE CI; WCAG 2.1 AA for client -facing consoles  Every FE PR  
Recovery / DR 
validation  Restore latest backup to isolated environment, run smoke suite, 
measure RTO/RPO vs.  targets; evidence archived for client audits 
(SR#65 -style requests)  Quarterly  
AI-specific (Predixion mandate):  prompt regression tests — golden conversation sets replayed against 
prompt/model changes with scored assertions (Langfuse datasets); ASR/TTS quality gates on sampled audio; every 
prompts/  PR runs the eval suite.  
9.3 Coverage Targets  
Layer  Line coverage  Notes  
New/changed code (patch coverage)  ≥ 85%  The gate that actually matters — 
enforced per PR  
Repository overall  ≥ 75% services / ≥ 
90% libraries  Trend must not decline  
Critical modules (auth, billing, settlement math, 
telephony state machines)  ≥ 95% branch  CODEOWNERS -tagged paths  
Coverage is a floor, not a goal: PRs that game coverage with assertion -free tests fail review. Mutation testing 
(mutmut/Stryker) runs monthly on critical modules as the honesty check.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 28 of 52 Section 10: Code Quality  
10.1 Language Toolchains (Mandatory Defaults)  
Language  Format  Lint / Static analysis  Types  Test  Security  
Python 
3.12+  ruff format  
(black -
compatible)  ruff check  (includes 
isort rules, flake8, 
pyupgrade)  mypy --
strict  on 
new modules  pytest  + 
pytest-cov bandit , pip-
audit  
Node / 
TypeScript  prettier  eslint  (typescript -
eslint, security plugin)  tsc --
noEmit , 
strict: 
true  vitest  (+ 
Playwright)  npm audit , 
eslint -plugin -
security  
Java 21  google -java-
format  Checkstyle, PMD, 
SpotBugs (+ 
FindSecBugs)  — JUnit 5 + 
Testcontainers  OWASP 
dependency -
check  
Go gofumpt  golangci -lint  (govet, 
staticcheck, errcheck, 
gosec)  native  go test -race  govulncheck  
.NET 8  dotnet format  Roslyn analyzers + 
StyleCop, nullable 
enabled, warnings -as-
errors  native  xUnit  Security Code 
Scan  
Config lives in the template repos; product repos must not weaken  shared configs (may only add rules). One 
formatter per language, org -wide — formatting debates are closed by policy.  
10.2 Quality Gates  
A PR merges only when: format diff = 0; lint errors = 0 (warnings budgeted at 0 for new code); type check passes; 
patch coverage ≥ 85%; cyclomatic complexity ≤ 10 per function  (radon/eslint -complexity/gocyclo — refactor or 
justify inline with # noqa: complexity — reason ); duplicate -code detector (jscpd) below 3% for new code; dead -
code detection  (vulture / ts -prune / staticcheck U1000) clean; no TODO  without ticket reference. Coverage and 
quality reports are published as PR comments (Codecov/SonarQube) so trends are visible, and quality -gate 
regressions on main  page the owning team, not DevOps.  
Anti -patterns  
• Disabling linters file -wide instead of fixing findings.  
• “Warning debt”: warnings are errors after a 30 -day amnesty on legacy code.  
• Style comments in review — if a human can flag it, a tool must; add the rule instead.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 29 of 52 Section 11: Security (DevSecOps)  
11.1 Defense -in-Depth Map  
Layer  Controls  
Code  CodeQL SAST, secure -coding standards, security codeowners on sensitive paths  
Dependencies  Dependabot + dependency -review gate, license allowlist, weekly deep scan  
Secrets  GitHub secret scanning + push protection, gitleaks (pre -commit, PR, weekly full -history), Key Vault 
for runtime  
Artifacts  Trivy container scan, distroless bases, cosign signing, SBOM, SLSA provenance  
Pipeline  OIDC (no static cloud creds), SHA -pinned actions, least -privilege permissions , protected 
environments  
Repository  Protected branches, signed commits & tags, mandatory reviews, private vulnerability reporting  
Runtime  Managed identity, network policies, non -root containers, Azure Defender for Cloud  
People  Access reviews, security training, threat -modeling practice  
11.2 GitHub -Native Controls (org -enforced, non -optional)  
CodeQL  on all production repos (PR + weekly), extended query pack; new HIGH findings block merge. 
Dependabot : security updates enabled everywhere; version updates weekly, grouped; critical advisories create P1 
tickets automatically with a 72 -hour remediation SLA (7 days for HIGH, 30 for MEDIUM). Secret scanning + push 
protection  enabled org -wide; any confirmed leaked secret triggers the credential -compromise runbook: revoke → 
rotate → audit usage → RCA. History rewrites do not un -leak a secret; rotation is the only remediation . 
11.3 Supply Chain Security (SLSA)  
Target: SLSA Build Level 3  for production artifacts.  
• Builds run only in the hardened reusable workflow; provenance attestation generated ( actions/attest -
build-provenance ) and stored with the image in ACR.  
• SBOM  (Syft → SPDX JSON) for every image; retained ≥ 3 years; supplied to clients on request (BFSI SBOM 
audit asks, e.g., SR#71 -type requirements).  
• Signing:  images, SBOMs, and provenance signed with cosign keyless (OIDC) ; AKS admission policy verifies 
signature + provenance before pods schedule. Git tags for releases are signed; signed commits are 
required  on protected branches (Sigstore gitsign or SSH signing — org standard is SSH signing keys 
registered in GitHub).  
• Third -party GitHub Actions: allowlist + full -SHA pinning; Renovate keeps pins fresh.  
• Base images: only from the approved internal registry mirror ( acrpdx.azurecr.io/base/* ), rebuilt weekly 
to pick up OS patches.  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 30 of 52 11.4 Identity: OIDC Everywhere  
GitHub Actions → Azure uses federated identity credentials : one Azure AD app registration per repo -environment 
pair (gh-kollect-api-prod ), subject -scoped to repo:predixion -ai/kollect -api:environment:production . 
Benefits: no storable/leakable cloud secret exists; access is auditable per -deployment in Azure sign -in logs; blast 
radius is a single environment of a single repo.  
11.5 Azure Key Vault Standards  
• One vault per environment ( kv-pdx-{dev|uat|prod} ); prod vault has purge protection + soft delete; RBAC 
authorization mode (no access policies); private endpoint in prod.  
• Naming: <product> --<component> --<name>  (e.g., voiz--asr--deepgram -api-key). 
• Access: workloads via Managed Identity  with Key Vault Secrets User  on the specific vault; humans 
have no standing read  on prod secrets (JIT via PIM, time -boxed, ticketed).  
• Rotation: 90 -day default; provider keys (Deepgram, ElevenLabs, Azure OpenAI, Sarvam, telco SIP 
credentials) rotated via runbook with dual control; rotation dates tracked in the vault tags and reviewed 
monthly.  
11.6 Governance Controls  
Environment protection rules:  production  requires 2 reviewers (Engineering Lead + DevOps), tag -only 
deployments, 5 -minute wait timer (cancellation window). Threat modeling:  STRIDE -lite workshop for every new 
service/major feature; output committed to security/threat -model.md ; revisited when trust boundaries change. 
Vulnerability management:  single register (GitHub Security tab + Jira sync); SLAs above; monthly vulnerability 
review with Security; VAPT findings tracked in security/vapt/  per engagement. Security policies:  every repo’s 
SECURITY.md  + org security handbook; private vulnerability reporting enabled. Credential rotation  calendar owned 
by DevOps; unrotated credentials past SLA page the owner.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 31 of 52 Section 12: Infrastructure (Terraform)  
12.1 Repository & Folder Structure  
Shared modules and environment compositions are separated:  
infra-azure-core/                 # golden modules (versioned, released like a library)  
├── modules/  
│   ├── aks -cluster/   ├── keyvault/   ├── acr/   ├── vnet/  
│   ├── postgres -flexible/          ├── storage/  ├── monitor/  
│   └── app -service/  
├── tests/                         # terraform test / Terratest  
└── examples/  
 
infra-environments/                # compositions (the only place `apply` runs)  
├── environments/  
│   ├── dev/    ├── uat/    └── prod/  
│   │   ├── main.tf                # module calls only — no raw resources  
│   │   ├── backend.tf  variables.tf  terraform.tfvars  outputs.tf  
└── policies/                      # Azure Policy as code  
Rules:  environments differ only in tfvars , never in structure — this is what makes UAT a truthful rehearsal of prod. 
Raw resource  blocks in environment folders are a review -blocking violation; everything composes released 
module versions ( source = "git::…//modules/aks -cluster?ref=v1.7.0" ). 
12.2 State Management (Azure Remote Backend)  
• Backend: Azure Storage, one state container per environment ( stpdxtfstate/{dev,uat,prod} ), state key 
per composition.  
• Storage account: GRS replication, versioning + soft delete enabled (state recovery), private endpoint, 
RBAC -only access.  
• State locking  via Azure blob leases; humans never run apply  locally against uat/prod — applies happen 
only  in terraform.yml  under environment approvals (GitOps).  
• State contains secrets by nature ⇒ treated as Confidential; read access = DevOps only.  
12.3 Standards  
• Naming:  Azure resources follow <type>-pdx-<product|core> -<env>  (aks-pdx-core-prod , kv-pdx-prod , 
pg-pdx-kollect-uat); enforced with naming module + Checkov custom rule.  
• Versioning:  modules are SemVer -tagged; environments pin exact versions; provider versions pinned with 
~> on minor; Terraform version pinned in required_version  and in CI.  
• Validation pipeline (every PR):  terraform fmt -check  → validate  → tflint  → checkov /tfsec  (security 
misconfig gate: no public storage, TLS ≥ 1.2, encryption on, no * IAM) → plan  output posted to PR (with 
resource -change summary) → reviewer approves the plan , not just the code.  
• Drift detection:  nightly plan  on prod; non -empty diff opens a P2 ticket — drift means someone bypassed 
GitOps.  
• Destructive plans (any destroy ) require Engineering Lead approval label in addition to normal gates.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 32 of 52 Section 13: Docker Standards  
13.1 Image Construction  
• Multi -stage builds always:  build stage (compilers, dev deps) → runtime stage copying artifacts only.  
• Minimal runtime bases:  distroless ( gcr.io/distroless/* , mirrored internally) or -slim /alpine where 
distroless is impractical (e.g., FreeSWITCH media images use hardened debian -slim). Target sizes: Go < 30 
MB, Python service < 250 MB, Node < 200 MB; CI enforces an image -size budget per repo.  
• Non -root mandatory:  USER app  (uid ≥ 10000); read -only root FS where possible; no shell in prod images 
(distroless benefit).  
• Explicit base pinning by digest: FROM acrpdx.azurecr.io/base/python:3.12 -slim@sha256:… . 
• HEALTHCHECK  defined (or K8s probes documented in deployment/ ); .dockerignore  mandatory (never ship 
.git , tests, secrets).  
• Deterministic layering for cache efficiency: lockfile copy → dependency install → source copy; BuildKit 
cache mounts for package managers.  
# syntax=docker/dockerfile:1.7  
FROM acrpdx.azurecr.io/base/python:3.12 -slim@sha256:<digest> AS build  
WORKDIR /app  
COPY pyproject.toml uv.lock ./  
RUN --mount=type=cache,target=/root/.cache  uv sync --frozen --no-dev 
COPY src/ src/  
 
FROM gcr.io/distroless/python3 -debian12:nonroot  
WORKDIR /app  
COPY --from=build  /app /app  
USER nonroot  
EXPOSE 8000  
ENTRYPOINT  ["python" , "-m", "app.main" ] 
13.2 Versioning, Scanning, Signing  
• Tags:  immutable — v2.4.1 , plus sha-<gitsha> ; latest  is prohibited in any deployment descriptor. 
Deployments reference digests , resolved at release time.  
• Scanning:  Trivy in CI (fail HIGH/CRITICAL -with -fix) + ACR/Defender continuous registry scanning (catches 
CVEs published after build); weekly rebuild of base images.  
• Signing & runtime security:  cosign keyless signatures + SLSA provenance verified by AKS admission 
(Kyverno policy: only signed images from acrpdx.azurecr.io ); pods run with seccomp RuntimeDefault , 
no privilege escalation, dropped capabilities; resource requests/limits mandatory.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 33 of 52 Section 14: Documentation Standards  
14.1 Mandatory Documentation Set (every repository)  
Artifact  Location  Content standard  
README  /README.md  What/why, ownership block, quickstart ≤ 10 min, 
links to everything below. The front door — kept 
current or the repo fails audit  
Architecture  docs/architecture.md  C4 context + container diagrams (Mermaid source 
committed), data flows, trust boundaries  
API docs  docs/api/  + api/  Generated from OpenAPI/proto — never hand -
drifted  
Local setup  docs/local -setup.md  make setup && make run  must suffice; 
devcontainer referenced  
Development guide  CONTRIBUTING.md  Branching, commit scopes, test running, review 
expectations  
Deployment guide  docs/deployment.md  Pipelines, environments, approvals, manual 
fallback  
Runbooks  docs/runbooks/<symptom>.md  Per failure mode: detection → diagnosis → 
mitigation → escalation; written to be executable 
at 3 a.m.  
Operational guide  docs/operations.md  Routine ops: scaling, certs, tenant onboarding  
Monitoring guide  docs/monitoring.md  Dashboards, alerts, SLOs, where the metrics live  
Security guide  security/README.md  + 
SECURITY.md  Threat model, data classification, disclosure policy  
Disaster recovery  docs/disaster -recovery.md  RTO/RPO, backup locations, restore procedure, last 
test date + evidence link  
ADRs  docs/adr/ADR -NNNN-*.md  Context → Decision → Consequences; immutable 
once accepted (superseded, not edited)  
CHANGELOG  /CHANGELOG.md  Generated (Section 7.3)  
CODE_OF_CONDUCT / 
LICENSE  root  Org-standard files  
SUPPORTED_VERSIONS  /SUPPORTED_VERSIONS.md  Which release lines receive fixes, EOL dates — the 
contract behind hotfix policy  
Rules:  docs change in the same PR as the code they describe (“docs updated?” is a PR -template gate); diagrams 
are Mermaid/PlantUML source in Git, not binary exports; runbooks are validated during game -days — a runbook 
that fails a drill is a P2 defect.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 34 of 52 Section 15: Observability  
15.1 Stack  
Concern  Standard  
Instrumentation  OpenTelemetry  SDKs + auto -instrumentation; OTel Collector as the single egress — vendor -
neutral by design  
Metrics  Prometheus (AKS: Azure Monitor managed Prometheus)  
Dashboards  Grafana  (Azure Managed Grafana); dashboards -as-code in monitoring/  
Logs  Structured JSON → Azure Monitor / Log Analytics; 90 -day hot, 1 -year archive (client -auditable)  
Traces  OTel → Azure Monitor (App Insights); 100% sampling on errors, adaptive on success  
Errors  Sentry  — release -tagged, source -mapped, alert on new issue types  
LLM 
observability  Langfuse  — every agent conversation traced: prompt version, model, tokens, latency, cost, 
eval scores; linked to OTel trace IDs  
Alerting  Azure Monitor alerts + Grafana → PagerDuty/Slack routing  
15.2 Standards  
• Logging:  JSON only; mandatory fields timestamp, level, service, env, tenant_id, trace_id, 
span_id, message ; no PII in logs  — phone numbers and borrower identifiers are masked at the logger 
(enforced by log -scrubbing middleware + periodic PII -in-logs audit query). Log levels: ERROR pages, WARN 
trends, INFO is the narrative, DEBUG never enabled in prod globally.  
• Tracing:  W3C traceparent  propagated across HTTP, queues, and telephony session IDs; a single call must 
be traceable dial → ASR → LLM → TTS → disposition → webhook.  
• Metrics:  RED per service (Rate, Errors, Duration) + USE for infra + domain metrics (calls connected, AMD 
accuracy, promise -to-pay rate, cost per resolved account). Naming: pdx_<service>_<metric>_<unit> . 
• Dashboards:  one per service (“golden signals” top row), one per product (business KPIs), one platform 
overview. Reviewed in PRs like code.  
15.3 SLIs, SLOs, Error Budgets  
Service class  Example SLIs  SLO (rolling 30 d)  
Client -facing APIs  Availability; p95 latency  99.9%; p95 < 300 ms  
Voice/media path  Call setup success; media MOS proxy  99.5% setup success  
Async workers  Queue age p95; DLQ rate  < 60 s; < 0.1%  
Batch/billing  On-time completion  99%  
Error budget policy:  budget exhausted ⇒ feature deploys to that service freeze (hotfixes exempt); the team’s 
sprint pivots to reliability until the budget recovers. Burn -rate alerts: page at 14.4× (1 h window), ticket at 6× (6 h) 
— multi -window, multi -burn -rate per SRE practice. SLO reports are generated monthly and shared with 
leadership; they are also the factual basis for client SLA conversations.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 35 of 52 Section 16: Deployment Strategy  
16.1 Environment Topology  
Env Purpose  Deploy trigger  Data  
Dev Continuous integration target  Every merge to main  Synthetic only  
UAT  Client/QA sign -off; prod -parity  RC tags v*-rc.*  Masked/synthetic; never production PII  
Prod  Live tenants  Release tags v* + approvals  Production; DPDP -governed  
16.2 Progressive Delivery  
Default: canary  (stateless APIs/workers): 10% → 50% → 100%, each step gated on automated SLO checks (error 
rate, p95 latency, domain KPIs like call -setup success) over a 10 -minute window; any breach ⇒ automatic rollback 
to previous digest + page. Blue -green  (App Service slot swap / parallel AKS deployment) for services where mixed 
versions are risky (billing runs, schema -coupled components): full stack warmed, smoke -tested, traffic switched 
atomically, old color kept hot for instant rollback (24 h). Feature flags  (config -service backed, per -tenant targeting) 
decouple deploy from release: risky features ship dark, enable per pilot tenant, kill -switch without redeploy. Flags 
carry owners and expiry dates; stale flags (> 90 days) are tech -debt tickets.  
Zero downtime requirements:  rolling/canary only; graceful shutdown (SIGTERM → drain in -flight calls/requests → 
exit ≤ 30 s; media services drain active calls before pod termination via preStop); connection draining at the load 
balancer; readiness probe  = “can serve traffic” (deps warm), liveness probe  = “process not wedged” (never checks 
dependencies — a dead DB must not restart -loop the fleet); startup probes for slow -boot media services.  
16.3 Database Migration Strategy (Expand → Migrate → Contract)  
1. Expand:  additive change (new column/table, nullable, dual -write if needed) — deployed before  code that 
uses it; old code unaffected.  
2. Migrate:  backfill data asynchronously (batched, throttled, resumable); new code reads new -then -old. 
3. Contract:  only after all consumers upgraded and a full release cycle passed, remove old structures in a 
later release.  
Rules:  migrations are forward -only in production (rollback = deploy previous app version, which by 
expand/contract still works against the new schema); every migration states its rollback posture in the PR; 
destructive migrations ( DROP , type changes) require Engineering Lead approval + verified backup + off -peak 
window; long migrations must be online (no table locks on hot tables). Backward compatibility:  an API/event 
change must tolerate old consumers for ≥ 1 release (versioned endpoints, additive event fields). Forward 
compatibility:  consumers ignore unknown fields (tolerant reader).  
16.4 Rollback Doctrine  
• Application: redeploy previous image digest  (one command / one click); target < 5 minutes.  
• Config/flags: revert Git commit (GitOps) or kill -switch flag.  
• Never roll back the database; roll the application to the compatible previous version.  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 36 of 52 • Every release PR names its rollback plan; canary automation executes rollback without human latency on 
gate failure; post -rollback ⇒ incident record + RCA within 48 h.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 37 of 52 Section 17: Compliance  
Engineering controls in this handbook map directly to the frameworks Predixion AI is audited against by BFSI 
clients and certification bodies. The mapping below is the evidence index used during audits.  
Framework  Key requirements  Where satisfied in this handbook  
ISO 27001:2022  Change management (A.8.32), access 
control (A.5.15 –5.18), secure 
development (A.8.25 –8.31), logging 
(A.8.15), backup (A.8.13)  PR-based change control (§6), RBAC & access 
reviews (§2.5, §18.6), secure SDLC (§8, §11), audit 
logs (§15), DR validation (§9.2)  
SOC 2 (Security, 
Availability, 
Confidentiality)  Change authorization, monitoring, 
incident response, logical access  Approval matrix (§18.4), SLO monitoring (§15.3), 
incident checklists (§20), environment protection 
(§11.6)  
GDPR  Data minimization, purpose limitation, 
erasure, processor duties, breach 
notification  PII-free logs (§15.2), data classification in security 
guides (§14), UAT uses masked data (§16.1), 
incident process (§20.6)  
DPDP Act 2023 
(India)  Consent -bound processing of digital 
personal data, security safeguards, 
breach reporting to Data Protection 
Board, data -fiduciary/processor duties  Same controls as GDPR plus: borrower PII masked 
in logs and transcripts; per -tenant data isolation 
(multi -tenancy design); retention schedules in 
docs/data -retention.md ; DPDP breach -clock (72 
h posture) wired into the security -incident 
checklist (§20.6)  
OWASP ASVS 4.x / 
Top 10  Input validation, authN/Z, session 
mgmt, injection, SSRF, logging  Review checklist (§6.4), CodeQL rules (§11.2), API 
tests from contracts (§9.2), security testing (§9.2)  
NIST SSDF (SP 800 -
218)  Protect software (PS), produce well -
secured software (PW), respond to 
vulnerabilities (RV)  Signed artifacts & SLSA (§11.3), vuln SLAs (§11.2), 
threat modeling (§11.6)  
CIS Benchmarks  Hardened AKS, Docker, Azure 
baselines  Checkov/tfsec gates (§12.3), Docker runtime 
security (§13.2), Azure Policy as code (§12.1)  
Supply chain (SLSA)  Build integrity, provenance, SBOM  §11.3 end -to-end 
Operating rule:  compliance evidence is a byproduct of the pipeline , never a document written for the auditor. If an 
auditor asks “show change control,” the answer is a PR URL; “show SBOM,” a release asset; “show DR test,” the 
quarterly recovery -test artifact. Manual evidence assembly is an engineering -process failure.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 38 of 52 Section 18: Repository Governance  
18.1 Ownership Model  
• Repository ownership:  every repo → exactly one owning team  (CODEOWNERS + README ownership 
block). The owning team is accountable for CI health, dependency hygiene, on -call, docs currency, and 
audit readiness of that repo.  
• Engineering ownership:  the Engineering Lead (Harshal) owns cross -repo standards, this handbook’s 
technical content, and arbitration between teams.  
• Team ownership:  team leads own their repos’ quality gates and review SLAs (first review ≤ 1 business 
day).  
18.2 –18.4 Approval Matrix  
Action  Approver(s)  
Normal PR to main  1 owning -team reviewer ( Project Lead or delegate ) 
Security -sensitive / 
infra / workflow PR  + security / devops codeowner (§6.3)  
Breaking change  + Engineering Lead  
Release candidate to 
UAT Engineering Lead  
Production release 
tag ( vX.Y.Z ) Engineering Lead + DevOps + CEO/MD sign -off (GitHub production  environment required 
reviewer). CEO approval attests business readiness — client comms, contractual 
windows, billing impact — not code quality, which prior gates own  
New repository / 
archival / visibility 
change  Engineering Lead (+ MD for public)  
New org member / 
team change  Engineering Lead + HR trigger  
Break -glass admin 
action  MD, with post -hoc written record ≤ 24 h  
18.5 Emergency Hotfix Process  
1. Declare incident (severity per §20.5); open hotfix/PDX -###-slug  from the production release line.  
2. Expedited CI ( hotfix.yml ): critical tests + smoke + security scans (never skipped).  
3. Approvals: Engineering Lead or on-call lead + one senior engineer (2 humans minimum; CEO gate waived 
for P0/P1 with MD informed in real time via the incident channel).  
4. Deploy as patch tag vX.Y.Z+1  via canary (accelerated gates).  
5. Within 24 h: cherry -pick to main , backfill full regression, RCA scheduled; within 48 h: RCA published. Any 
waived gate is listed in the RCA — waivers are visible debts, not shortcuts.  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 39 of 52 18.6 Access Reviews & Permission Audits  
• Quarterly access review:  org members vs.  HR roster (SCIM -assisted); team memberships re -attested by 
team leads; dormant accounts (90 d no activity) suspended; external collaborators re -justified or 
removed.  
• Quarterly permission audit (automated report):  repos with individual collaborators, admin grants outside 
policy, branch -protection drift, secrets older than rotation SLA, repos missing 
CODEOWNERS/SECURITY.md. Findings tracked to closure like vulnerabilities.  
• Deprecation & archival:  per lifecycle §2.11; a deprecation requires named successor and sunset date; 
archival evidence retained for audit.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 40 of 52 Section 19: Developer Experience  
A standard nobody can comply with in one command is a standard that will be bypassed. DX investments below 
exist to make the compliant path the fastest path.  
• Pre-commit hooks (mandatory, via pre-commit ): formatters, linters, commitlint, gitleaks, trailing -
whitespace/large -file guards, terraform fmt  where relevant. Installed automatically by make setup . CI re -
runs everything — hooks are the fast local mirror, not the enforcement point.  
• Dev Containers:  every repo ships .devcontainer/  pinning language, tools, and extensions; “works on my 
machine” is eliminated because the machine is versioned. Compose file provides local 
Postgres/Redis/Kafka parity with CI Testcontainers.  
• VS Code settings:  .vscode/settings.json  + extensions.json  committed (format -on-save wired to the 
org formatter, recommended extensions). Editors are free; behavior is standardized via .editorconfig . 
• Bootstrap:  make setup  (or scripts/bootstrap.sh ) takes a fresh clone to running -tests in ≤ 10 minutes: 
installs toolchain (mise/uv/corepack), pre -commit, seeds local DB, copies .env.example . Idempotent; 
failure of bootstrap on a clean devcontainer is a build -breaking defect.  
• Uniform Makefile verbs org -wide:  setup · lint · format · test · test -int · build · run · clean  
— muscle memory transfers across every repo.  
• Git aliases & CLI tooling:  recommended alias pack in the handbook repo ( git new-feature PDX -123 
slug , git sync  = rebase on origin/main); gh CLI standard for PR flow; internal pdx CLI wraps repo creation 
from templates, secret scaffolding, and environment queries.  
• Repository templates  (§2.11) mean day -zero compliance; template updates are propagated by a monthly 
sync PR bot.  
• Onboarding:  day 1 = laptop + SSO + this handbook; day 2 = ship a real (small) PR through the full pipeline 
from the devcontainer; buddy assigned for 2 weeks; onboarding friction items are filed as DX tickets — 
new joiners are the best lint for our tooling.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 41 of 52 Section 20: Checklists  
20.1 New Repository  
• ☐ Created from approved template; naming per §2.2; description + ≥3 topics  
• ☐ Owning team assigned (CODEOWNERS + README ownership block)  
• ☐ Branch protection ruleset applied; environments (dev/uat/prod) configured with protection rules  
• ☐ OIDC federated credentials created per environment; no static cloud secrets  
• ☐ CI green on initial commit; secret scanning + Dependabot verified enabled  
• ☐ README quickstart works from devcontainer (validated by someone other than author)  
• ☐ Added to org project board and label sync  
20.2 New Service (in addition to 20.1)  
• ☐ ADR -0001 records service purpose & key decisions; architecture diagram committed  
• ☐ API contract in api/  (OpenAPI/proto) before implementation  
• ☐ Health/readiness/liveness endpoints; graceful shutdown verified  
• ☐ Dashboards + alerts + SLOs defined in monitoring/ ; Langfuse tracing if LLM -touching  
• ☐ Threat model in security/ ; data classification documented; Key Vault entries created  
• ☐ Runbooks: deploy, rollback, top -3 failure modes; DR section with RTO/RPO  
• ☐ Load -test baseline committed; capacity estimate documented  
20.3 Production Release  
• ☐ All RC findings closed; UAT sign -off recorded (client sign -off if contractual)  
• ☐ Regression suite green; perf within baseline; security scans clean or risk -accepted in writing  
• ☐ CHANGELOG/release notes generated; client -facing notes prepared if applicable  
• ☐ Migration plan reviewed (expand/contract stage identified); rollback plan named & tested  
• ☐ Approvals: Eng Lead + DevOps + CEO/MD (environment gate)  
• ☐ Deployment window confirmed (client calendars, campaign schedules — never mid -campaign for 
collections tenants)  
• ☐ Canary gates configured; on -call briefed; post -deploy validation passed; announcement sent  
20.4 Hotfix  
• ☐ Incident declared & severity set; ticket linked  
• ☐ Branch from correct release line; minimal diff (fix only)  
• ☐ Expedited CI green (tests + smoke + security — never skipped)  
• ☐ 2 human approvals per §18.5; MD informed (P0/P1)  
• ☐ Deployed as patch tag; canary watched to 100%  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 42 of 52 • ☐ Cherry -picked to main  ≤ 24 h; regression backfilled; RCA ≤ 48 h  
20.5 Incident  
• ☐ Severity assigned (P0 total outage / P1 major degradation / P2 partial / P3 minor)  
• ☐ Incident commander named; channel opened; client comms owner assigned (P0/P1)  
• ☐ Timeline recorded from first alert; mitigation before root cause  
• ☐ Status updates every 30 min (P0) / 60 min (P1)  
• ☐ Recovery verified via dashboards + smoke; incident closed with summary  
• ☐ Blameless RCA ≤ 48 h; action items ticketed with owners & dates  
20.6 Security Incident (in addition to 20.5)  
• ☐ Security lead engaged; evidence preserved before remediation (logs, images, memory where feasible)  
• ☐ Credentials rotated for anything plausibly exposed; sessions revoked  
• ☐ Blast radius assessed: data classes touched? tenants affected? PII involved?  
• ☐ Legal/MD engaged for notification duties (DPDP Board / client contractual clocks — assume 72 h)  
• ☐ Access reviews run on affected systems; IOCs documented  
• ☐ Post -incident: control -gap analysis mapped to this handbook; handbook updated if a standard failed  
20.7 Repository Audit (quarterly, automated + spot check)  
• ☐ Branch protection matches org ruleset; CODEOWNERS resolves to active teams  
• ☐ No individual collaborators; admin list compliant; secrets within rotation SLA  
• ☐ CI/CD workflows pin actions by SHA; permissions blocks least -privilege  
• ☐ Dependabot/CodeQL/secret -scanning active; open criticals within SLA  
• ☐ README/runbooks/DR doc current (last -reviewed date ≤ 6 months)  
• ☐ Lifecycle stage correct (active/maintenance/deprecated) and topics accurate  
20.8 CI/CD Audit  
• ☐ Reusable workflow versions current; no inline secrets; OIDC subjects correctly scoped  
• ☐ Environment protection rules intact (reviewers, tag policies, wait timers)  
• ☐ Artifact signing + provenance verified end -to-end (build → registry → admission)  
• ☐ Runner fleet patched; ephemeral policy enforced; fork -PR restrictions verified  
• ☐ Pipeline p95 within budget; flake quarantine list reviewed  
20.9 Code Review / 20.10 Architecture Review  
Code review: use §6.4 checklist. Architecture review (new service/major change): problem & constraints stated; ≥ 
2 options compared; failure modes & blast radius analyzed; scaling model (10× load) sketched; data lifecycle & 
DPDP classification; cost estimate; SLOs proposed; ADR written and circulated 48 h before the review meeting.  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 43 of 52 20.11 Deployment (routine) / 20.12 Disaster Recovery  
Deployment: correct digest promoted (UAT -tested bytes); flags default -off; migration stage known; canary gates 
armed; rollback command pre -typed; dashboards open. DR drill (quarterly): restore latest backups to isolated env; 
infra re -created from Terraform alone; smoke suite passes; RTO/RPO measured vs.  targets; secrets/DNS/cert 
recovery included; evidence archived; gaps ticketed.  
Anti -patterns (governance -wide)  
• Checklist theater: boxes ticked without artifacts. Every checkbox must link evidence (run URL, PR, 
dashboard).  
• Approval by seniority instead of by review.  
• Skipping the security scan “because it’s urgent” — urgency is when scans matter most.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 44 of 52 Section 21: Reference GitHub Files  
Canonical copies live in predixion -ai/.github  and the template -* repositories; the versions below are the 
normative standard. (Workflow YAML is abbreviated to the governing structure; full runnable versions ship in 
templates.)  
21.1 ci.yml  
name : ci 
on: 
  pull_request : 
  push : { branches : [ "feature/**" , "bugfix/**"  ] } 
permissions : { contents : read } 
concurrency : { group : ci-${{ github.ref }}, cancel -in-progress: true }  
jobs : 
  lint : 
    uses : predixion -ai/.github/.github/workflows/reusable -lint.yml@v3  
  test : 
    uses : predixion -ai/.github/.github/workflows/reusable -test.yml@v3  
    with : { coverage -threshold : 85 } 
  security : 
    permissions : { contents : read , security -events : write } 
    uses : predixion -ai/.github/.github/workflows/reusable -security.yml@v3  
    # runs CodeQL, gitleaks, dependency -review, license check  
  build : 
    needs : [lint , test ] 
    uses : predixion -ai/.github/.github/workflows/reusable -docker-build.yml@v3  
    with : { push : false , sbom : true } 
21.2 cd.yml  and release.yml  
name : cd 
on: { push : { branches : [main ] } } 
permissions : { contents : read , id-token : write , packages : write , attestations : write } 
jobs : 
  build-sign-push : 
    uses : predixion -ai/.github/.github/workflows/reusable -docker-build.yml@v3  
    with : { push : true , sign : true , provenance : true } 
  deploy-dev: 
    needs : build-sign-push  
    environment : dev 
    uses : predixion -ai/.github/.github/workflows/reusable -azure-deploy.yml@v3  
    with : { environment : dev, digest : ${{ needs.build -sign-push.outputs.digest }} } 
  smoke : 
    needs : deploy-dev 
    uses : predixion -ai/.github/.github/workflows/reusable -smoke.yml@v3  
name : release  
on: { push : { tags : ["v*" ] } } 
permissions : { contents : write , id-token : write , attestations : write } 
jobs : 
  verify-provenance : { ... }        # cosign verify + SLSA check on the tagged digest  
  deploy-uat:                        # runs for v* -rc.* tags  
    if: contains(github.ref_name, ' -rc.')  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 45 of 52     environment : uat                 # required reviewer: Engineering Lead  
    uses : predixion -ai/.github/.github/workflows/reusable -azure-deploy.yml@v3  
  deploy-prod :                       # runs for final v* tags  
    if: ${{ !contains(github.ref_name, ' -rc.') }}  
    environment : production           # reviewers: Eng Lead + DevOps + MD/CEO  
    uses : predixion -ai/.github/.github/workflows/reusable -azure-deploy.yml@v3  
    with : { strategy : canary , steps : "10,50,100" , slo-gate-minutes : 10 } 
  github-release : 
    needs : deploy-prod  
    uses : predixion -ai/.github/.github/workflows/reusable -semantic -release.yml@v3  
21.3 PULL_REQUEST_TEMPLATE.md  
## Summary  
<!-- What & why, 2 –5 sentences --> 
Refs: PDX -___ 
 
## Type of change  
- [ ] feat  - [ ] fix  - [ ] refactor  - [ ] security  - [ ] infra  - [ ] docs/chore  
 
## Testing evidence  
<!-- Suites run, coverage delta, manual verification steps --> 
 
## Screenshots / recordings (UI changes)  
 
## Architecture changes  
- [ ] None  /  - [ ] Diagram + ADR updated: <link> 
 
## Security impact  
- [ ] Touches auth / PII / secrets / new dependency → security review requested  
 
## Performance impact  
- [ ] None expected  /  - [ ] Benchmarks attached  
 
## Breaking changes & migration plan  
- [ ] None  /  - [ ] Documented in: <link> 
 
## Database migration  
- [ ] None  /  - [ ] Expand / Migrate / Contract stage: ___ ; reversible: yes/no  
 
## Rollback strategy  
<!-- How is this reverted in production? --> 
 
## Documentation  
- [ ] README/runbooks/CHANGELOG updated or N/A because ___  
21.4 CODEOWNERS  — see §2.7.  
21.5 dependabot.yml  
version : 2 
updates : 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 46 of 52   - package-ecosystem : pip 
    directory : "/" 
    schedule : { interval : weekly , day: monday } 
    groups : { dev-dependencies : { dependency -type : development } } 
    labels : ["type: tech -debt" , "deps" ] 
  - package-ecosystem : docker  
    directory : "/docker"  
    schedule : { interval : weekly } 
  - package-ecosystem : github-actions  
    directory : "/" 
    schedule : { interval : weekly } 
  - package-ecosystem : terraform  
    directory : "/terraform"  
    schedule : { interval : weekly } 
renovate.json  (optional, preferred for monorepos/lockfile -heavy repos): extends config:recommended , 
:pinDigests ; automerges patch dev -deps when CI is green; schedules after -hours IST.  
21.6 SECURITY.md  (skeleton)  
# Security Policy  
## Reporting  
Use GitHub Private Vulnerability Reporting on this repository, or  
email security@predixion.ai. Acknowledgement ≤ 24 h; triage ≤ 72 h.  
Do not open public issues for vulnerabilities.  
## Supported versions  
See SUPPORTED_VERSIONS.md. Only listed release lines receive fixes.  
## Scope & safe harbor  
Good-faith research on your own tenant data is authorized; do not  
access other tenants' data, degrade service, or exfiltrate PII.  
21.7 CONTRIBUTING.md  (skeleton)  
Covers: setup ( make setup ), branch naming (§4.3), commit scopes list, running tests, PR expectations (§6), review 
SLA, release process pointer, and the escalation path. Every template repo ships a filled version.  
21.8 README.md  (required skeleton)  
# <repo-name>  
One-sentence purpose. Product: VOIZ|KOLLECT|LEADX|AGENTX|Platform.  
 
## Ownership  
Team: @predixion -ai/team-___ · Slack: #team -___ · On -call: <rota link> 
 
## Quickstart  
make setup && make run        # ≤ 10 minutes from clone, in devcontainer  
 
## Documentation  
[Architecture ](docs/architecture.md)  · [API](docs/api/)  · 
[Runbooks ](docs/runbooks/)  · [Deployment ](docs/deployment.md)  · 
[Monitoring ](docs/monitoring.md)  · [DR](docs/disaster -recovery.md)  
 
## Environments  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 47 of 52 | Env | URL | Deployed by |  
|-----|-----|------------- | 
Other required files — terraform.yml , docker.yml , hotfix.yml , CodeQL workflow, issue forms, CHANGELOG.md  
(generated), stale.yml , labeler config — follow the same reusable -workflow pattern and ship in templates; their 
governing rules are §8.2, §12.3, §13, §18.5.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 48 of 52 Section 22: Best Practices Rationale  
Every standard in this handbook is justified on five axes. The table applies the framework to the highest -leverage 
rules; the same reasoning template must be used when proposing new standards or exceptions.  
Practice  Why it exists  Benefits  Risks if 
ignored  Enterprise 
precedent  Allowed 
exceptions  
Trunk -based + 
release 
branches (§4)  Long -lived branches 
create integration 
debt; releases still 
need stabilization  Fast 
integration, 
clean hotfix 
line, honest 
CI signal  Merge hell, 
“big bang” 
releases, 
untestable 
trunks  Google (monorepo 
trunk), Microsoft 
Release Flow  Contractual 
support/*  lines 
(§4.3)  
Squash -only to 
main (§6.5)  Atomic, revertible, 
changelog -grade 
history  One-commit 
rollback; 
semantic -
release 
accuracy  Noisy history, 
unrevertible 
partial 
merges  GitHub, Stripe 
practice  Release back -
merges  
Conventional 
Commits (§5)  Machines generate 
versions/changelog
s from history  Zero -cost 
release 
notes; 
enforced 
intent  Hand -rolled 
versioning 
errors; 
opaque 
history  Angular/Google 
convention; 
semantic -release 
ecosystem  None  
OIDC over static 
cloud secrets 
(§11.4)  Long -lived secrets 
leak; federation 
can’t be stored  Nothing to 
rotate or 
steal; per -
deploy audit 
trail Credential 
theft ⇒ full-
cloud 
compromise  GitHub/Azure/AW
S official guidance  Third -party SaaS 
without OIDC 
(vault -stored, 90 -
day rotation)  
Immutable 
promoted 
artifacts (§1.8, 
§7.1)  Tested bytes = 
shipped bytes  Trustworthy 
UAT sign -
off; instant 
rollback  Environment
-specific 
“mystery” 
bugs  Netflix, Google SRE 
practice  None  
Expand/contrac
t migrations 
(§16.3)  DB rollback is 
unsafe; app rollback 
must stay possible  Zero -
downtime 
schema 
change; safe 
reverts  Locked 
tables, 
irreversible 
outages  Stripe/GitHub 
online -migration 
practice  Greenfield pre -
launch schemas  
Canary + SLO 
gates (§16.2)  Humans watch 
dashboards slower 
than automation  Blast radius 
= 10%; 
machine -
speed 
rollback  Full-fleet bad 
deploys  Google SRE, Uber, 
Netflix  Blue -green for 
version -mixing -
unsafe services  
Error budgets 
(§15.3)  Reliability 
vs. velocity needs 
an objective arbiter  Depoliticize
d deploy -
freeze Chronic 
instability or 
chronic over -Google SRE (origin)  Client -mandated 
freeze windows 
override  

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 49 of 52 Practice  Why it exists  Benefits  Risks if 
ignored  Enterprise 
precedent  Allowed 
exceptions  
decisions  caution  
SBOM + signing 
+ SLSA (§11.3)  Provenance is a 
client and 
regulatory 
requirement  Audit 
answers in 
minutes; 
tamper 
evidence  Failed vendor 
audits; 
supply -chain 
compromise 
undetectable  SLSA 
(Google/OpenSSF), 
US EO 14028 
direction  Experimental 
repos never 
deployed  
Everything from 
templates 
(§2.11, §19)  Day-zero 
compliance beats 
retrofitting  Uniformity; 
instant 
onboarding  Config drift 
across 
hundreds of 
repos  Spotify golden -
path, Backstage 
model  Imported/acquire
d code (30 -day 
convergence plan)  
Docs & prompts 
in Git (§1.13 –
1.14)  Unversioned 
behavior -affecting 
artifacts escape 
change control  Reviewable, 
revertible, 
auditable 
prompts  Untraceable 
production 
behavior 
changes  GitOps norm; LLM -
ops emerging 
standard  None  
Exception process:  any deviation requires a written exception in docs/adr/  of the affected repo — rule bypassed, 
reason, compensating control, expiry date (≤ 6 months), approver per §18.4. Expired exceptions are audit findings.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 50 of 52 Section 23: Migration Roadmap — Startup to Enterprise  
Adoption is phased so delivery never stops. Each phase is a hard gate: the next begins only when the previous 
phase’s exit criteria are met.  
Phase  Timeline  Scope  Exit criteria  
0 — 
Foundations  Weeks 1 –2 Org hardening: SSO/2FA enforced, owner 
count cut to policy, team structure created, 
secret scanning + push protection org -wide, 
break -glass account established  Zero individual repo 
collaborators; org audit report 
clean  
1 — Golden 
path  Weeks 3 –6 Build predixion -ai/.github  (reusable 
workflows, templates, labels); create 
template -python-service  + template -react-
app; pre -commit + commitlint standard; this 
handbook v1 ratified  New repos possible only via 
templates; first service 
migrated end -to-end 
2 — CI/CD & 
security gates  Weeks 7 –
12 Roll ci.yml /cd.yml  to all active repos; branch 
protection rulesets org -wide; CodeQL + 
Dependabot everywhere; OIDC replaces every 
static Azure credential; coverage gates on (with 
legacy amnesty)  100% active repos on reusable 
CI; zero static cloud secrets in 
GitHub  
3 — GitOps 
infra  Weeks 10 –
16 
(overlaps)  Terraform module library; import existing 
Azure estate into state (aligned with the 
AWS/Azure migration program); environment 
compositions dev/uat/prod; drift detection 
nightly  No ClickOps changes in prod 
(Azure activity -log verified for 
30 days)  
4 — Release 
engineering  Weeks 14 –
20 semantic -release everywhere; release/hotfix 
flows live; environment protection + approval 
matrix incl.  MD production gate; canary 
automation with SLO gates on flagship services  Two consecutive releases 
shipped fully through the 
pipeline incl.  one drill hotfix  
5 — 
Observability 
& SLOs  Weeks 18 –
26 OTel rollout; dashboards -as-code; SLOs + error 
budgets for client -facing services; Langfuse 
tracing across all agent paths; PII log -scrub 
verification  On-call runs from 
dashboards/runbooks only; 
first monthly SLO report to 
leadership  
6 — 
Compliance & 
scale  Weeks 24 –
36 SBOM/signing/SLSA L3 on prod artifacts; 
quarterly access -review + DR -drill cadence 
started; compliance evidence index (§17) 
validated against a live client audit; chaos 
game -day #1  Client audit answered from 
pipeline artifacts only; DR drill 
meets RTO/RPO  
Sequencing principles:  security controls that close active risk (Phase 0, OIDC) come before convenience; per -repo 
migration follows strangler  order — highest -traffic production services first, experiments last; every phase names 
an owner and is tracked on the platform -roadmap  project; the handbook itself is re -versioned (v1.1, v1.2) as 
phases land.  
 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 51 of 52 Glossary  
Blast radius  — the scope of damage a failure or compromise can cause. Blue -green  — two identical production 
stacks with atomic traffic switch. Break -glass  — emergency privileged account used only under incident conditions 
with mandatory post -hoc review. Canary  — gradual traffic shift to a new version with automated health gates. 
Cherry -pick — applying a specific commit onto another branch (used main → release). Distroless  — container 
base images without shells/package managers. Drift  — divergence between declared (Git/Terraform) and actual 
state. Error budget  — allowed unreliability (1 − SLO) spent on change velocity. Expand/contract  — backward -
compatible two -phase schema migration pattern. Feature flag  — runtime switch decoupling deployment from 
release. Golden path  — the supported, templated way to build and ship. Immutable artifact  — build output 
promoted unchanged across environments. Keyless signing  — cosign signatures bound to OIDC identity instead of 
stored keys. Provenance  — verifiable metadata describing how an artifact was built. Runbook  — step -by-step 
operational procedure for a specific scenario. Strangler pattern  — incremental migration by routing traffic from 
old to new. Tolerant reader  — consumer that ignores unknown fields for forward compatibility. Trunk  — the 
single long -lived integration branch ( main ). 
References  
1. Conventional Commits 1.0.0 — conventionalcommits.org  
2. Semantic Versioning 2.0.0 — semver.org  
3. SLSA v1.0 Specification — slsa.dev  
4. Google SRE Book & Workbook (SLOs, error budgets, canarying) — sre.google  
5. Microsoft Release Flow — Azure DevOps engineering blog  
6. OWASP ASVS 4.x and OWASP Top 10 (2021) — owasp.org  
7. NIST SP 800 -218 Secure Software Development Framework  
8. ISO/IEC 27001:2022 — Annex A controls  
9. CIS Benchmarks (Docker, Kubernetes, Azure)  
10. GitHub Docs: rulesets, environments, OIDC federation, secret scanning  
11. HashiCorp Terraform Recommended Practices; Azure CAF naming guidance  
12. Digital Personal Data Protection Act, 2023 (India); GDPR (EU 2016/679)  
13. Accelerate / DORA research (deployment frequency, lead time, MTTR, change -failure rate)  
Appendix A: Sample Artifacts  
A.1 Sample commit sequence for a release  — see §5.3 examples; a release’s history should read as its changelog.  
A.2 Sample PR (abridged).  Title:  feat(billing): add pulse -based billing for concurrent channels . Refs:  
PDX-517. Testing:  unit 96% patch coverage; integration suite green; manual invoice diff on tenant t-042 attached. 
Security:  no PII paths touched; no new deps. Migration:  expand -stage add pulse_rate  (nullable, default per -
minute) — reversible. Rollback:  redeploy previous digest; column is inert to old code. Docs:  pricing runbook 
updated.  
A.3 Sample rollback drill record.  Trigger: canary gate breach at 50% (p95 620 ms > 450 ms gate) on kollect-api 
v2.4.1 . Action: automated rollback to v2.4.0  digest in 3 m 40 s; zero client impact beyond canary cohort; RCA: 

Predixion AI | Engineering Standards  Internal Confidential — v1.0.0  
Predixion AI — Engineering Standards & Production GitHub Repository Handbook | Internal Confidential  Page 52 of 52 connection -pool sizing regression; fix shipped as v2.4.2  next day. Evidence: workflow run URL, Grafana snapshot, 
incident PDX -INC-088.  
A.4 ADR template.  
# ADR-NNNN: <Title>  
Status: Proposed | Accepted | Superseded by ADR -MMMM  
Date: YYYY -MM-DD    Deciders: <names> 
## Context  
## Decision  
## Consequences (positive / negative / neutral)  
## Alternatives considered  
A.5 DORA targets (org KPIs).  Deployment frequency: ≥ daily to Dev, ≥ bi -weekly to Prod per product; lead time 
(merge→prod): < 1 week; change -failure rate: < 10%; MTTR: < 1 hour for P0 mitigation. Reviewed quarterly with 
leadership.  
Index  
Access reviews — §18.6 · ADR — §3.1, §14.1, A.4 · Approval matrix — §18.4 · Archival — §2.11 · Azure Key Vault — 
§2.10, §11.5 · Blue -green — §16.2 · Branch protection — §2.6 · Branching model — §4 · Canary — §8.3, §16.2 · 
Changelog — §7.3 · Checklists — §20 · CODEOWNERS — §2.7, §21.4 · CodeQL — §11.2 · Commit types — §5.2 · 
Compliance mapping — §17 · Coverage targets — §9.3 · Dependabot — §11.2, §21.5 · Dev containers — §19 · 
Distroless — §13.1 · DPDP — §17, §20.6 · DR drills — §9.2, §20.12 · Error budgets — §15.3 · Expand/contract — 
§16.3 · Feature flags — §16.2 · Hotfix — §4.3, §18.5, §20.4 · Immutable artifacts — §1.8, §7.1 · Labels — §2.8 · 
Langfuse — §15.1 · Least privilege — §1.9, §2.5 · Merge strategy — §6.5 · Naming (repos) — §2.2 · OIDC — §11.4 · 
Prompts in Git — §1.14, §3.1, §9.2 · Rollback — §7.4, §16.4 · Runbooks — §14.1 · SBOM — §11.3 · Secrets — §2.10 
· Self -hosted runners — §8.4 · SemVer — §7.1 · SLOs/SLIs — §15.3 · SLSA — §11.3 · Squash merge — §6.5 · 
Templates (repo) — §2.11 · Terraform — §12 · Testing pyramid — §9.1 · Threat modeling — §11.6 · Trunk -based 
development — §4.2 · VAPT — §9.2, §11.6 · Zero trust — §1.10  
 
End of Document — Predixion AI | Engineering Standards & Production GitHub Repository Handbook v1.0.0 — 
Internal Confidential  

