<!-- Copyright 2026 Timothy Place -->

# ASPICE mapping, checked against the standard's text (draft)

Sources, both fetched 2026-12-16 from VDA QMC and read as text (`pdftotext -layout`):

- **PAM 4.0**: *Automotive SPICE Process Reference Model / Process Assessment Model*, version
  4.0, 2023-11-29, 153 pages.
  <https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf>
- **PAM 3.1**: the same, version 3.1, 2017-11-01, 128 pages.
  <https://vda-qmc.de/wp-content/uploads/2023/02/Automotive_SPICE_PAM_31_EN.pdf>

Printed page numbers, equal to the PDF's. Titles are verbatim. No secondary source was used.
In section 1, † is "Ensure consistency and establish bidirectional traceability" and ‡ is
"Summarize and communicate results".

## 1. SWE.1 to SWE.6 in 4.0

| Process | Purpose (verbatim) | Base practices | PAM 4.0 |
|---|---|---|---|
| SWE.1 Software Requirements Analysis | "to establish a structured and analyzed set of software requirements consistent with the system requirements, and the system architecture." | BP1 Specify software requirements; BP2 Structure software requirements; BP3 Analyze software requirements; BP4 Analyze the impact on the operating environment; BP5 †; BP6 Communicate agreed software requirements and impact on the operating environment | pp.45–46 |
| SWE.2 Software Architectural Design | "to establish an analyzed software architecture, comprising static and dynamic aspects, consistent with the software requirements." | BP1 Specify static aspects of the software architecture; BP2 Specify dynamic aspects of the software architecture; BP3 Analyze software architecture; BP4 †; BP5 Communicate agreed software architecture | pp.47–48 |
| SWE.3 Software Detailed Design and Unit Construction | "to establish a software detailed design, comprising static and dynamic aspects, consistent with the software architecture, and to construct software units consistent with the software detailed design." | BP1 Specify the static aspects of the detailed design; BP2 Specify dynamic aspects of the detailed design; BP3 Develop software units; BP4 †; BP5 Communicate agreed software detailed design and developed software units | pp.49–50 |
| SWE.4 Software Unit Verification | "to verify that software units are consistent with the software detailed design." | BP1 Specify software unit verification measures; BP2 Select software unit verification measures; BP3 Verify software units; BP4 †; BP5 ‡ | pp.51–52 |
| SWE.5 Software Component Verification and Integration Verification | "to verify that software components are consistent with the software architectural design, and to integrate software elements and verify that the integrated software elements are consistent with the software architecture and software detailed design." | BP1 Specify software integration verification measures; BP2 Specify verification measures for verifying software component behavior; BP3 Select verification measures; BP4 Integrate software elements and perform integration verification; BP5 Perform software component verification; BP6 †; BP7 ‡ | pp.52–55 |
| SWE.6 Software Verification | "to ensure that the integrated software is verified to be consistent with the software requirements." | BP1 Specify verification measures for software verification; BP2 Select verification measures; BP3 Verify the integrated software; BP4 †; BP5 ‡ | pp.56–57 |

### Names and practice counts, 3.1 against 4.0

| ID | 3.1 name (BPs) | 4.0 name (BPs) | Provenance |
|---|---|---|---|
| SWE.1 | Software Requirements Analysis (8) | unchanged (6) | PAM 3.1 pp.47–48; PAM 4.0 pp.45–46 |
| SWE.2 | Software Architectural Design (9) | unchanged (5) | PAM 3.1 pp.49–50; PAM 4.0 pp.47–48 |
| SWE.3 | Software Detailed Design and Unit Construction (8) | unchanged (5) | PAM 3.1 pp.50–51; PAM 4.0 pp.49–50 |
| SWE.4 | Software Unit Verification (7) | unchanged (5) | PAM 3.1 pp.52–53; PAM 4.0 pp.51–52 |
| SWE.5 | Software Integration and Integration Test (9) | Software Component Verification and Integration Verification (7) | PAM 3.1 pp.54–55; PAM 4.0 pp.52–55 |
| SWE.6 | Software Qualification Test (7) | Software Verification (5) | PAM 3.1 pp.56–57; PAM 4.0 pp.56–57 |

By comparison of the two lists (this draft's, not a quotation): 3.1's separate "Establish
bidirectional traceability" and "Ensure consistency" are one practice in 4.0; 3.1's strategy
practices (SWE.4.BP1, SWE.5.BP1–2, SWE.6.BP1, and BP1 of SUP.1, 8, 9, 10) have no level 1
counterpart, a strategy being GP 2.1.1's; SWE.1.BP5 "Develop verification criteria" is gone.
4.0 itself states that SUP.2 "has been removed in favor of advancing the respective SWE and SYS
processes from pure testing to verification" (PAM 4.0 p.152).

## 2. Capability level 2

Level 2 needs PA 1.1 rated Fully and PA 2.1 and PA 2.2 each rated Largely or Fully (PAM 4.0
p.23, Table 20).

| ID | Title (verbatim) | PAM 4.0 |
|---|---|---|
| PA 2.1 | Process performance management process attribute | p.101 |
| GP 2.1.1 | Identify the objectives and define a strategy for the performance of the process. | p.101 |
| GP 2.1.2 | Plan the performance of the process. | p.102 |
| GP 2.1.3 | Determine resource needs. | p.102 |
| GP 2.1.4 | Identify and make available resources. | p.102 |
| GP 2.1.5 | Monitor and adjust the performance of the process. | p.102 |
| GP 2.1.6 | Manage the interfaces between involved parties. | p.102 |
| PA 2.2 | Work product management process attribute | p.104 |
| GP 2.2.1 | Define the requirements for the work products. | p.104 |
| GP 2.2.2 | Define the requirements for storage and control of the work products. | p.104 |
| GP 2.2.3 | Identify, store and control the work products. | p.105 |
| GP 2.2.4 | Review and adjust work products. | p.105 |

- 4.0 names PA 2.1 three ways: as above (pp.23, 101), "Performance management process
  attribute" (p.19, and PAM 3.1 p.79) and "Process Performance Management" (p.103).
- 3.1 had seven GPs under PA 2.1 and four under PA 2.2 (PAM 3.1 pp.79–82); their titles are
  not reproduced here.
- PA 2.1's output information items: 19-01 Process performance strategy, 18-58 Process
  performance objectives, 14-10 Work package, 08-56 Schedule, 13-14 Progress status, 17-55
  Resource needs, 08-61 Resource allocation, 08-62 Communication matrix, 13-52 Communication
  evidence (PAM 4.0 p.103). PA 2.2's are in section 4.

## 3. Supporting and management processes

| ID | 4.0 name | Change from 3.1 (by comparison) | Provenance |
|---|---|---|---|
| SUP.1 | Quality Assurance | 6 BPs to 7; new BP1 "Ensure independence of quality assurance" | PAM 4.0 pp.79–80; PAM 3.1 pp.58–59 |
| SUP.8 | Configuration Management | 9 BPs to 8; BP5 "Establish baselines" | PAM 4.0 pp.81–83; PAM 3.1 pp.63–65 |
| SUP.9 | Problem Resolution Management | 9 BPs to 7 | PAM 4.0 pp.83–85; PAM 3.1 pp.65–66 |
| SUP.10 | Change Request Management | 8 BPs to 6; BP4 "Establish bidirectional traceability" | PAM 4.0 pp.85–86; PAM 3.1 pp.67–68 |
| MAN.3 | Project Management | 10 BPs in both; BP4 now "Define and monitor work packages" | PAM 4.0 pp.89–91; PAM 3.1 pp.69–70 |
| SUP.2 Verification, SUP.4 Joint Review, SUP.7 Documentation | absent from 4.0 | SUP.2's removal is stated; the others by absence | PAM 3.1 p.14; PAM 4.0 pp.17, 152 |
| SUP.11 | Machine Learning Data Management | new | PAM 4.0 pp.17, 87 |

**Is level 2 of SWE.x rated without rating these?** The text supports it; no passage says so
in those words:

- "The process capability level achieved by a process shall be derived from the process
  attribute ratings for that process" (PAM 4.0 p.23).
- "Generic practices relate to one or more process attribute achievements, thus applying to any
  process." (PAM 4.0 p.24).
- "A work product to be considered as evidence when rating a process attribute may not necessary
  be outputs from the processes assessed but can also be originated from other processes of the
  organization." (PAM 4.0 p.26).

So SWE.x at level 2 is rated on GP 2.1.1 to 2.2.4 applied to that process, and its evidence
may come from configuration, change or project management work. The PAM gives no rule tying a
GP rating to a SUP or MAN rating. Such rules, and the set of processes an assessment includes
(the "VDA scope"), are in the VDA *Automotive SPICE Guidelines* (from memory, unverified).

## 4. Information items

4.0 separates the terms: "Information items are defining relevant pieces of information used by
the assessors"; "Work products are produced by the organization assessed"; "There is no 1:1
relationship" between them (PAM 4.0 p.26). 3.1 called both "work products".

| Topic | 4.0 information items | Cited by | 3.1 equivalent | Provenance |
|---|---|---|---|---|
| Software requirements | 17-00 Requirement; 17-54 Requirement Attribute; 15-51 Analysis Results | SWE.1 | 17-11 Software requirements specification; 17-50 Verification criteria | PAM 4.0 p.46; PAM 3.1 p.49 |
| Software architecture | 04-04 Software Architecture; 15-51 Analysis Results | SWE.2 | 04-04 | PAM 4.0 p.48; PAM 3.1 p.96 |
| Detailed design, units | 04-05 Software Detailed Design; 11-05 Software Unit | SWE.3 | same IDs | PAM 4.0 p.50; PAM 3.1 pp.97, 105 |
| Verification measures | 08-60 Verification Measure; 08-58 Verification Measure Selection Set; SWE.5 adds 06-50 Integration Sequence Instruction | SWE.4–6 | 08-50 Test specification; 08-52 Test plan | PAM 4.0 pp.52, 55, 57; PAM 3.1 pp.53, 56 |
| Verification results | 15-52 Verification Results; 03-50 Verification Measure Data | SWE.4–6 | 13-50 Test result | PAM 4.0 pp.52, 55, 57; PAM 3.1 p.111 |
| Traceability, consistency | 13-51 Consistency Evidence | SWE.1–6, SUP.8, SUP.10, MAN.3 | 13-22 Traceability record | PAM 4.0 pp.46–57, 136; PAM 3.1 p.110 |
| Communication | 13-52 Communication Evidence | SWE.1–6, PA 2.1 | 13-04 Communication record | PAM 4.0 pp.46–57, 103; PAM 3.1 p.107 |
| Review records | 13-19 Review evidence; 18-59 Review and approval criteria for work products; 18-07 Quality criteria | PA 2.2 (13-19 also SUP.1) | 13-19 Review record | PAM 4.0 pp.80, 105, 135; PAM 3.1 p.109 |
| Baselines, control | 13-08 Baseline ("Is unique and may not be changed"); 16-00 Repository (no Annex B entry); 17-05 Requirements for work products | PA 2.2 (13-08 also SUP.8) | 13-08 Baseline | PAM 4.0 pp.82, 105, 134; PAM 3.1 p.107 |

- **No review item at level 1.** No SWE process in 4.0 lists 13-19; in 3.1 SWE.2 to SWE.6 did (PAM 3.1 pp.50–57).
- **13-51 is more than links**: also evidence "that the content … coheres semantically"
  (p.136); traceability alone "does not necessarily mean that the information is consistent"
  (p.46).
- **08-60**: "A verification measure can be a test case, a measurement, a calculation, a
  simulation, a review, an optical inspection, or an analysis" (p.131).

## 5. Where the statement's wording is wrong or loose

1. **"the verification of each"** undersells SWE.3 and SWE.5, which include constructing the
   units (SWE.3.BP3) and integrating (SWE.5.BP4).
2. **"planned and tracked"** is two of PA 2.1's six practices. Missing: objectives and a
   strategy (GP 2.1.1), resources (GP 2.1.3, 2.1.4), interfaces (GP 2.1.6).
3. **"has stated requirements, is reviewed and is kept under control"** matches PA 2.2 but
   skips GP 2.2.2, the defined requirements for storage and control.
4. **"quality assurance, configuration management, change requests and project management"**
   omits SUP.9 Problem Resolution Management, to which SWE.4.BP3's Note 3 points (p.51). "as
   that needs" asserts a dependency the PAM does not state.
5. **System engineering is out of scope**, yet SWE.1 is defined against system requirements and
   architecture. SWE.1.BP1 Note 3 allows it: in "software-only development … stakeholder
   requirements can be used as the basis" (p.45).
6. **"an ASPICE assessor accepts at capability level 2"** (What it is): a level is rated for a process in an
   assessed project, and the indicators "are not intended to be regarded as a mandatory set of
   checklists" (p.24). A method supplies evidence; it does not hold a level.
7. Outside Scope: chapter 6 says "tests" where 4.0 says "verification measures"; "agents review
   agents" must meet SUP.1.BP1, "without conflicts of interest … (no self-monitoring)" (p.79).

## 6. Not verified from a primary source

- Any rule tying GP ratings to SUP.1, SUP.8, SUP.9, SUP.10 or MAN.3 ratings, and the "VDA
  scope": the VDA Guidelines were not fetched.
- The 3.1-to-4.0 differences, other than SUP.2's removal and testing becoming verification, are
  this draft's comparison; Annex C.7 (pp.151–152) does not itemise them.
- Base practice bodies beyond those quoted: only titles were transcribed.
- PAM 4.1 exists as a preview on the VDA QMC site (search result only); not read.
