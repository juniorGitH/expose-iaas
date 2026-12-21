# Short note — Industrialising IaaS responsibility with IaC and CI/CD

Hypothesis H4: infrastructure as code, continuous integration and containers reduce part of the operational debt of IaaS without removing responsibility; they make it governable, auditable and demonstrable.

In the laboratory, Terraform and Ansible replay compute, storage, network and hardening. GitHub Actions rebuild images and run tests. Docker packages the runtime once the instance exists. None of these tools patches a forgotten CVE by magic, restores an untested backup, or caps a cloud budget. They shorten the path from intent to evidence.

The oral claim should stay modest: industrialisation is a control system for responsibility, not an exit from it.
