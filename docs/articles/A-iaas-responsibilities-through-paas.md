# Teaching IaaS Responsibilities by Building a Pedagogical PaaS

**Draft A — internal review. Preferred language: English.**

## Abstract
Infrastructure as a Service (IaaS) is often introduced as a catalogue of virtual machines. We argue that IaaS is primarily a responsibility contract. We report a reproducible teaching device in which students operate a laboratory IaaS, then build a minimal Platform as a Service (PaaS) and a multi-tenant Software as a Service (SaaS) on top of it. The PaaS and SaaS are not the research object; they make the residual client-side duties observable: operating system hardening, networking, runtime, backup, monitoring and cost.

## 1. Introduction
NIST SP 800-145 defines IaaS as the provision of processing, storage, networks and other fundamental computing resources. Unlike PaaS and SaaS, operating systems, middleware and applications remain customer responsibilities. Classroom practice, however, frequently stops at “create a VM”. We ask whether constructing a small platform on that VM is a more faithful demonstration of IaaS mastery.

## 2. Device
The laboratory provides a compute instance with SSH, persistent volumes and filtered networks. Infrastructure is described as code (Terraform/Ansible). A mini-PaaS deploys a Git source to a Docker image and an HTTP URL, with environment variables, logs and health checks. A SaaS named CloudCost Lab adds authentication, tenant isolation and a business function.

## 3. Responsibility mapping
We map fourteen domains, from physical facilities to compliance. For each domain we record provider duties, customer duties, tools, and the risk of omission. A RACI matrix links the map to team roles.

## 4. Hypotheses
H2 states that a team able to deploy a mini-PaaS and a SaaS on IaaS demonstrates greater infrastructural mastery than exclusive consumption of managed services. The evidence is artefactual and procedural: inventory, restore test, dashboard, tenant isolation, and a from-zero-to-demo path under one hour.

## 5. Discussion
Building a PaaS does not abolish IaaS duties; it industrialises a subset of them. Docker socket access, for example, is itself a privileged IaaS decision. The pedagogical value lies in making that remainder visible.

## 6. Limitations
A local laboratory is not a public cloud region. Machine prices used in the companion TCO draft are public list prices from 21 December 2026; human hours remain laboratory estimates. The survey sample must be collected in class before empirical claims.

## 7. Conclusion
IaaS literacy is demonstrated when learners can say who patches the OS, who restores the volume, and who pays the human hours—not merely who clicked “create instance”.

## References
- NIST SP 800-145. https://csrc.nist.gov/pubs/sp/800/145/final
- FinOps Foundation, What is FinOps? https://www.finops.org/introduction/what-is-finops/
- Platform engineering / internal developer platform literature.
- Software reproducibility guidelines.
