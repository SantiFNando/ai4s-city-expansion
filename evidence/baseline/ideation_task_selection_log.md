# Ideation & Task Selection Log — AI for Strategy (4603BSAS3)

**Date:** December 15, 2026  
**Session Purpose:** Narrow task selection, human-AI governance boundary definition, synthetic dataset design, and pre-fixed evaluation planning for the individual assignment (*"On your own: one small agent that can be trusted"*).

---

## 1. Initial Problem Exploration & Rejection of First Candidate

* **Goal:** Identify a narrow, realistic business decision distinct from the group project and worked course cases, featuring a deterministic rule-checking Python tool and a natural human-judgment conflict that forces a handoff.
* **Candidate 1 Considered:** *Event Door & VIP Lounge Access Agent* (verifying ticket tiers and room capacities for event attendees).
* **Human Decision (Rejected):** Rejected during ideation because simple entry verification felt too deterministic and lacked a compelling strategic trade-off. Shifted focus toward **strategy ideation** tasks.

---

## 2. Strategy Ideation Options Evaluated

Three strategy-oriented agent concepts were explored:
1. **New Market / City Expansion Screening:** Screening candidate European cities against hard rent, income, and competitor density thresholds, escalating high-demand/low-competition outliers that slightly exceed rent caps.
2. **Product Feature & Roadmap Prioritization:** Scoring backlog items by ROI and engineering capacity while protecting quarterly strategic pillars (e.g., Retention vs. Acquisition).
3. **Partnership / Acquisition Target Triage:** Screening acquisition targets on gross margin and customer overlap while escalating high-IP targets with cannibalization or brand risks.

* **Human Decision (Selected):** Selected **Option 1: New Market / City Expansion Screening** for a specialty European regional coffee chain, targeting the **Head of Retail Expansion**.

---

## 3. Clarification of Handoff Mechanics & Pre-Fixed Evaluation

* **Key Question Checked:** *If no city breaks the budget rule, will the agent ever hand off? Does a handoff have to happen on every run?*
* **Resolution:** Confirmed that the handoff is conditional—when all cities meet hard rules, the agent completes autonomously. However, to demonstrate and test the required governance boundary in the assignment, the synthetic test dataset must intentionally include a realistic high-upside conflict outlier (`Dusseldorf-Altstadt`: demand score 94/100, 0 competitors, monthly rent €8,600 vs. €8,000 cap).
* **Evaluation Discipline:** Confirmed that the expected behaviors for all **6 evaluation cases** (2 ordinary tool tasks, 1 no-tool query, 1 missing/malformed input, 1 out-of-scope request, and 1 simulated tool failure) must be fixed *before* running tests on the implemented app.

---

## 4. Specification Handoff & Data Provenance

* **Specification Brief Created:** Compiled the full task definition, Python tool schema (`validate_city_expansion`), mandatory handoff display logic, 6-case evaluation matrix, and TRACE rules into a structured specification document (*AI for Strategy - Individual Assignment Specification & Prompt Brief*) to guide implementation with Claude.
* **Data Provenance Verified:** Confirmed that `cities.json` (7 candidate European cities) is a newly created **synthetic dataset** designed to test boundary thresholds and handoff behavior cleanly without external API dependencies, and must be explicitly labelled as simulated data in `FINAL_ANSWER.ipynb` and `README.md`.