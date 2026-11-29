# Attribution & Academic Integrity Disclosure

## Architecture & Frameworks

* **Core Design:** The multi-agent topology, context-isolation boundaries, deterministic arbitration policy, §5 policy self-reflection loop, and row-level fault-isolation architecture for the **Multi-Agent Deal Validator** were designed and directed by **Brian Joynt** for **ONARIT804 — Master of Applied AI**, following an in-depth review of the course curriculum and supporting research literature to ensure the solution is fit for purpose and rigorously grounded in both course concepts and established multi-agent AI research.
* **Platform, Frameworks & Libraries:**
  * **Multi-Agent Orchestration Runtime:** Google Antigravity IDE / CLI (declarative Orchestrator rules in `AGENTS.md`, isolated subagent specifications under `.antigravity/agents/`, and procedural batch skill under `.agents/skills/batch-deal-validator/`), powered by **Google Gemini** models.
  * **Deterministic Ingestion & Audit CLI:** Python 3.10+ Standard Library only (`csv_processor.py` — zero third-party dependencies).
  * **Interactive Topology Simulator & Diagrams:** Standalone HTML5, vanilla JavaScript (ES6+), inline SVG, and Tailwind CSS Play CDN (`index.html`), alongside editorial HTML/SVG architecture blueprints (`docs/diagrams/`).
* **External References & Architectural Patterns:**
  * Parallel fan-out/fan-in orchestration, role specialization, and bounded routing patterns were informed by Anthropic's *Building Effective Agents* (2024) and classic distributed messaging patterns (Hohpe & Woolf, *Enterprise Integration Patterns*, 2003 — Scatter-Gather, Correlation Identifier, and Dead-Letter fault isolation).
  * Post-hoc invariant auditing (§5 Policy & Consistency Reflection Loop) adapts iterative self-verification principles from Shinn et al., *Reflexion: Language Agents with Verbal Reinforcement Learning* (2023).

---

## Generative AI Assistance Disclosure

In accordance with **AUT** academic integrity guidelines, generative AI tools were used during the development of this prototype as follows:

* **Tools Used:**
  * **Google Gemini:** Used for general conceptual research, deepening domain understanding, and exploring multi-agent AI design patterns and industry best practices.
  * **Google NotebookLM:** Used for structured research synthesis across course and academic literature, and for infographic generation.
  * **Google Antigravity (AGY):** Powered by Google Gemini models; used for agentic development, prototyping, documentation, and deployment.
* **Scope of Use:**
  * Using **Google Gemini** for exploratory research on multi-agent orchestration concepts, enterprise governance patterns, architectural trade-offs, and software engineering best practices to validate and refine design thinking.
  * Using **Google NotebookLM** to synthesize course and research literature and to generate visual infographics (including the hero conceptual diagram in `hero.jpg`).
  * Assisting with drafting and refining declarative agent specifications (`AGENTS.md`, `.antigravity/agents/*.md`, and `batch-deal-validator/SKILL.md`).
  * Generating boilerplate and iterating on the Python CSV sanitization/export CLI (`csv_processor.py`) and synthetic benchmark suites (`data/inputs/test_deals.csv`, `data/inputs/test_deals_large.csv`).
  * Building and deploying the GitHub Pages website (`index.html`, `docs.html`, `.nojekyll`), architecture diagrams (`docs/diagrams/`), and rendered project documentation (`README.md`, `docs/ARCHITECTURE.md`, `docs/DISCLOSURE.md`) under the author's direction and assistance.
  * Debugging syntax, improving UI layout/accessibility (dark & light mode contrast, anchor navigation, SVG connector rendering), and polishing documentation phrasing.
* **Author Direction & Verification:**
  * All core architectural decisions, business rules (pricing tier boundaries, risk-score bands, hard-stop sanctions vetoes, discount caps, upfront wire/KYC controls, and zero-leakage context isolation), and presentation requirements were specified, reviewed, and approved by the author.
  * All AI-assisted code, prompts, and simulator logic were tested and verified by the author—achieving **15/15 PASS** on the functional edge-case suite (`test_deals.csv`) and **100/100 PASS** on the scale stress suite (`test_deals_large.csv`), with correlated audit traces logged in `logs/deal-validator-log.txt`.

---

## Assessment Scope Disclaimer

> **Note:** As a proof-of-concept tailored to ONARIT804 assessment parameters, this system represents a simplified governance model operating on synthetic deal data, local CSV/text-log persistence, and a deterministic browser-based topology simulator. Production enterprise deployment would require authenticated CRM/ERP integrations, live third-party KYC and international sanctions/PEP screening APIs, tamper-evident cryptographic audit storage, role-based access control (RBAC), and formal legal/compliance sign-off.

---

## References

* Amershi, S., Weld, D., Vorvoreanu, M., Fourney, A., Nushi, B., Collisson, P., Suh, J., Iqbal, S., Bennett, P. N., Inkpen, K., Teevan, J., Kikin-Gil, R., & Horvitz, E. (2019). Guidelines for human-AI interaction. In *Proceedings of the 2019 CHI Conference on Human Factors in Computing Systems* (Paper 3, pp. 1–13). Association for Computing Machinery. https://doi.org/10.1145/3290605.3300233
* Anthropic. (2024, December 19). *Building effective agents*. https://www.anthropic.com/engineering/building-effective-agents
* Hohpe, G., & Woolf, B. (2003). *Enterprise integration patterns: Designing, building, and deploying messaging solutions*. Addison-Wesley Professional.
* Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023). Reflexion: Language agents with verbal reinforcement learning. In *Advances in Neural Information Processing Systems* (Vol. 36, pp. 8634–8652). https://arxiv.org/abs/2303.11366
