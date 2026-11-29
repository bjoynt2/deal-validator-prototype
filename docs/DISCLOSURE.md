# Attribution & Academic Integrity Disclosure

## Architecture & Frameworks

* **Core Design:** The multi-agent topology, context-isolation boundaries, deterministic arbitration policy, §5 policy self-reflection loop, and row-level fault-isolation architecture for the **Multi-Agent Deal Validator** were designed and directed by **Brian Joynt** for **ONARIT804 Assessment 2A: Designing an Agentic AI System** (Master of Applied AI), following an in-depth review of the course curriculum and supporting research literature to ensure the solution is fit for purpose and rigorously grounded in both course concepts and established multi-agent AI research.
* **Platform, Frameworks & Libraries:**
  * **Multi-Agent Orchestration Runtime:** Google Antigravity IDE / CLI (declarative Orchestrator rules in `AGENTS.md`, isolated subagent specifications under `.antigravity/agents/`, and procedural batch skill under `.agents/skills/batch-deal-validator/`), powered by **Google Gemini** models.
  * **Deterministic Ingestion & Audit CLI:** Python 3.10+ Standard Library only (`csv_processor.py` — zero third-party dependencies).
  * **Interactive Topology Simulator & Diagrams:** Standalone HTML5, vanilla JavaScript (ES6+), inline SVG, and Tailwind CSS Play CDN (`index.html`), alongside editorial HTML/SVG architecture blueprints (`docs/diagrams/`) generated using the open-source [`diagram-design`](https://github.com/cathrynlavery/diagram-design) agent skill (Lavery, 2026).
* **External References & Architectural Patterns:**
  * Parallel fan-out/fan-in orchestration, role specialization, and bounded routing patterns were informed by Anthropic's *Building Effective Agents* (2024) and classic distributed messaging patterns (Hohpe & Woolf, *Enterprise Integration Patterns*, 2003 — Scatter-Gather, Correlation Identifier, and Dead-Letter fault isolation).
  * Post-hoc invariant auditing (§5 Policy & Consistency Reflection Loop) adapts iterative self-verification principles from Shinn et al., *Reflexion: Language Agents with Verbal Reinforcement Learning* (2023).

---

## Generative AI Assistance Disclosure

In accordance with **AUT** academic integrity guidelines, generative AI tools were used during the development of this prototype as follows:

* **Tools Used:**
  * **Google Gemini:** Used for general conceptual research, deepening domain understanding, and exploring multi-agent AI design patterns and industry best practices.
  * **Google NotebookLM:** Used for structured research synthesis across course and academic literature, and for infographic generation.
  * **Google Antigravity (AGY):** Powered by Google Gemini models; used for agentic development, prototyping, documentation, and deployment, together with the open-source [`diagram-design`](https://github.com/cathrynlavery/diagram-design) skill (Lavery, 2026) for generating editorial HTML/SVG architecture diagrams (`docs/diagrams/`).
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

> *For a direct mapping showing how each reference below informed specific ADRs, governance rules, and failure mitigations, see the [Research-to-Architecture Traceability Matrix](ARCHITECTURE.md#9-research-to-architecture-traceability-matrix).*

* Amershi, S., Weld, D., Vorvoreanu, M., Fourney, A., Nushi, B., Collisson, P., Suh, J., Iqbal, S., Bennett, P. N., Inkpen, K., Teevan, J., Kikin-Gil, R., & Horvitz, E. (2019). Guidelines for human-AI interaction. In *Proceedings of the 2019 CHI Conference on Human Factors in Computing Systems* (Paper 3, pp. 1–13). Association for Computing Machinery. [https://doi.org/10.1145/3290605.3300233](https://doi.org/10.1145/3290605.3300233)
* Anthropic. (2024, December 19). *Building effective agents*. [https://www.anthropic.com/engineering/building-effective-agents](https://www.anthropic.com/engineering/building-effective-agents)
* Bhavsar, P. (2026). Types of multi-agent system failures: 7 common failures. *Splunk Blogs*. [https://www.splunk.com/en_us/blog/artificial-intelligence/multi-agent-system-failures.html](https://www.splunk.com/en_us/blog/artificial-intelligence/multi-agent-system-failures.html)
* Bryan, P., Severi, G., de Gruyter, J., Jones, D., Bullwinkel, B., Minnich, A., Chawla, S., Lopez, G., Pouliot, M., Fourney, A., Maxwell, W., Pratt, K., Qi, S., Chikanov, N., Lutz, R., Dheekonda, R. S. R., Jagdagdorj, B.-E., Kim, E., Song, J., ... Siva Kumar, R. S. (2025). *Taxonomy of failure modes in agentic AI systems* [White paper]. Microsoft AI Red Team, Microsoft Corporation. [https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/final/en-us/microsoft-brand/documents/Taxonomy-of-Failure-Mode-in-Agentic-AI-Systems-Whitepaper.pdf](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/final/en-us/microsoft-brand/documents/Taxonomy-of-Failure-Mode-in-Agentic-AI-Systems-Whitepaper.pdf)
* Devane, H. (2026). *Multi-agent scaling: Why context-free agents create scale hell*. Atlan AI Platform Research. [https://atlan.com/multi-agent-scaling](https://atlan.com/multi-agent-scaling)
* Endsley, M. R. (2017). From here to autonomy: Lessons learned from human–automation research. *Human Factors*, *59*(1), 5–27. [https://doi.org/10.1177/0018720816681350](https://doi.org/10.1177/0018720816681350)
* European Parliament, & Council of the European Union. (2024). Article 14: Human oversight. In *Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act)* (OJ L, 2024/1689). Official Journal of the European Union. [https://artificialintelligenceact.eu/article/14/](https://artificialintelligenceact.eu/article/14/)
* Fink, M. (2026). Human oversight (Article 14). In G. Malgieri, G. González Fuster, A. Mantelero, & G. Zanfir-Fortuna (Eds.), *The EU Artificial Intelligence Act: A thematic commentary* (pp. 299–314). Hart Publishing. [https://doi.org/10.5040/9781509988570.ch-018](https://doi.org/10.5040/9781509988570.ch-018)
* Guo, T., Chen, X., Wang, Y., Chang, R., Pei, S., Chawla, N. V., Wiest, O., & Zhang, X. (2024). Large language model based multi-agents: A survey of progress and challenges. In *Proceedings of the Thirty-Third International Joint Conference on Artificial Intelligence (IJCAI-24)* (pp. 8048–8057). International Joint Conferences on Artificial Intelligence Organization. [https://doi.org/10.24963/ijcai.2024/890](https://doi.org/10.24963/ijcai.2024/890)
* Hohpe, G., & Woolf, B. (2003). *Enterprise integration patterns: Designing, building, and deploying messaging solutions*. Addison-Wesley Professional. [https://www.enterpriseintegrationpatterns.com/](https://www.enterpriseintegrationpatterns.com/)
* Hong, S., Zhuge, M., Chen, J., Zheng, X., Cheng, Y., Zhang, C., Wang, J., Wang, Z., Yau, S. K. S., Lin, Z., Zhou, L., Ran, C., Xiao, L., Wu, C., & Schmidhuber, J. (2024). MetaGPT: Meta programming for a multi-agent collaborative framework. In *Proceedings of the Twelfth International Conference on Learning Representations (ICLR 2024)*. [https://arxiv.org/abs/2308.00352](https://arxiv.org/abs/2308.00352)
* Htet, E. (2026). *What are agentic workflows? Design patterns & when to use them*. Neo4j Agentic AI Architecture Guides. [https://neo4j.com/blog/developer/what-are-agentic-workflows-design-patterns/](https://neo4j.com/blog/developer/what-are-agentic-workflows-design-patterns/)
* Kim, Y., Gu, K., Park, C., Park, C., Schmidgall, S., Heydari, A. A., Yan, Y., Zhang, Z., Zhuang, Y., Liu, Y., Malhotra, M., Liang, P. P., Park, H. W., Yang, Y., Xu, X., Du, Y., Patel, S., Althoff, T., McDuff, D., & Liu, X. (2025). *Towards a science of scaling agent systems*. arXiv. [https://doi.org/10.48550/arXiv.2512.08296](https://doi.org/10.48550/arXiv.2512.08296)
* Lavery, C. (2026). *diagram-design* [Computer software]. GitHub. [https://github.com/cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design)
* Lee, J. D., & See, K. A. (2004). Trust in automation: Designing for appropriate reliance. *Human Factors*, *46*(1), 50–80. [https://doi.org/10.1518/hfes.46.1.50.30392](https://doi.org/10.1518/hfes.46.1.50.30392)
* Li, Y., Du, Y., Zhang, J., Hou, L., Grabowski, P., Li, Y., & Ie, E. (2024). Improving multi-agent debate with sparse communication topology. In *Findings of the Association for Computational Linguistics: EMNLP 2024* (pp. 7281–7294). Association for Computational Linguistics. [https://doi.org/10.18653/v1/2024.findings-emnlp.427](https://doi.org/10.18653/v1/2024.findings-emnlp.427)
* Miles K. (2026, March 2). The silent failures: When AI agents break without alerts. *Medium*. [https://medium.com/@milesk_33/the-silent-failures-when-ai-agents-break-without-alerts-23a050488b16](https://medium.com/@milesk_33/the-silent-failures-when-ai-agents-break-without-alerts-23a050488b16)
* Papanaboina, S. (2026, August 1). *12 failure patterns of agentic AI systems—and how to design against them* [Enterprise AI brief]. Concentrix Insights. [https://www.concentrix.com/insights/](https://www.concentrix.com/insights/)
* Parasuraman, R., & Manzey, D. H. (2010). Complacency and bias in human use of automation: An attentional integration. *Human Factors*, *52*(3), 381–410. [https://doi.org/10.1177/0018720810376055](https://doi.org/10.1177/0018720810376055)
* Sharma, M., Tong, M., Korbak, T., Duvenaud, D., Askell, A., Bowman, S. R., Cheng, N., Durmus, E., Hatfield-Dodds, Z., Johnston, S. R., Kravec, S., Maxwell, T., McCandlish, S., Ndousse, K., Rausch, O., Schiefer, N., Yan, D., Zhang, M., & Perez, E. (2023). *Towards understanding sycophancy in language models*. arXiv. [https://doi.org/10.48550/arXiv.2310.13548](https://doi.org/10.48550/arXiv.2310.13548)
* Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023). Reflexion: Language agents with verbal reinforcement learning. In *Advances in Neural Information Processing Systems* (Vol. 36, pp. 8634–8652). Curran Associates. [https://arxiv.org/abs/2303.11366](https://arxiv.org/abs/2303.11366)
* Team Dataiku. (2026). *Agentic workflows guide: Definition, core patterns, and production use cases*. Dataiku Enterprise AI Whitepapers. [https://www.dataiku.com/resources/whitepapers/agentic-workflows-guide](https://www.dataiku.com/resources/whitepapers/agentic-workflows-guide)
* Wooldridge, M. (2009). *An introduction to multiagent systems* (2nd ed.). John Wiley & Sons. [https://www.wiley.com/en-us/An+Introduction+to+MultiAgent+Systems%2C+2nd+Edition-p-9780470519462](https://www.wiley.com/en-us/An+Introduction+to+MultiAgent+Systems%2C+2nd+Edition-p-9780470519462)
* Xu, W.-K., Huang, C.-R., Gao, S., & Shang, S. (2025). LLM-based agents for tool learning: A survey. *Data Science and Engineering*, *10*, 533–563. [https://doi.org/10.1007/s41019-025-00296-9](https://doi.org/10.1007/s41019-025-00296-9)
