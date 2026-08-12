# 5-Minute Judge Presentation Script: Financial Document Intelligence Agent

This script is structured to deliver a maximum-impact, 5-minute presentation and live demo path for hackathon judges.

---

### Segment 1: Introduction & Problem (0:00 - 1:00)
- **Speaker**: "Hello, judges. Today, small and medium enterprises make up over 90% of global businesses. Yet, when it comes to financial health auditing, they struggle. CPAs are expensive, and financial data is trapped in fragmented sources: digital PDFs, multi-tab Excel workbooks, and raw CSV ledger dumps."
- **Visual**: Slide 1 (Title) & Slide 2 (Problem Statement).
- **Speaker**: "The result? SMEs fly blind. They risk running out of cash runway, failing compliance checks, or missing crucial balance sheet structural gaps because they don't have an automated, continuous way to read the signals. That's why we built the **Financial Document Intelligence Agent**."

---

### Segment 2: The Solution & Agentic AI (1:00 - 2:00)
- **Speaker**: "Our platform is not another basic Q&A chat box where the user has to guess what questions to ask. Instead, it is an **Agentic AI Reasoning Engine**. When a user uploads a financial file, it is automatically parsed page-by-page, mapping key parameters into an analytics pipeline. Then, an autonomous AI Orchestrator spins up specialized sub-agents that audit the data without human intervention."
- **Visual**: Slide 3 (Solution) & Slide 4 (Why Agentic AI).
- **Speaker**: "First, the **Current State Agent** calculates essential financial health ratios—liquidity, profit margins, and debt ratios. Next, the **Gap Detection Agent** scans for structural anomalies, such as listing accounts payable without mapping receivables. Finally, the **Forward Flags Agent** scans for risk signs like cash drain and OpEx runway shortages. And crucially, every output is **fully traceable** back to its source coordinates—eliminating black-box hallucinations."

---

### Segment 3: System Architecture & Tech Stack (2:00 - 3:00)
- **Speaker**: "Behind this intelligence is a robust developer stack. We built the backend using **FastAPI** for high-concurrency request routing and **SQLAlchemy/SQLite** for reliable catalog storage. Our parsers leverage **pandas**, **openpyxl**, and **pdfplumber** to extract text and cell vectors accurately."
- **Visual**: Slide 5 (Architecture Diagram) & Slide 6 (Technology Stack).
- **Speaker**: "On the front end, we built a premium, glassmorphic single-page application using **React and TypeScript**, utilizing **Tailwind CSS** for design cohesion, **Recharts** for interactive visual analytics, and **Framer Motion** for smooth transition timelines."

---

### Segment 4: Live Walkthrough (3:00 - 4:15)
- **Speaker**: "Let's look at the product. We begin in the **Upload Workspace**. To assist with our demo, we created a generator script which populates mock corporate P&L spreadsheets and balance sheets. We drag and drop the XLSX file."
- **Visual**: Act out drag-and-drop. Show the parsing timeline.
- **Speaker**: "As the file uploads, our interactive timeline visualizes the extraction milestones in real-time. Immediately upon completion, we are taken to the **Dashboard Home**."
- **Visual**: Slide 7 (Demo Flow) & Show Dashboard UI.
- **Speaker**: "The first thing we notice is the **Health Safety Gauge**, which rates the overall health of the business. Beside it, cards display eight crucial metrics with indicators. If we look down, we see the observations timeline. Here, we can expand an anomaly. Notice the verification card: it lists the source document, page, and confidence. We can click it to see the exact evidence. If we navigate to **Analysis Report**, we get the detailed narrative with segments for Executive Summary, Current State, Gaps, and Forward-Looking Flags."

---

### Segment 5: Limitations, Roadmaps & Conclusion (4:15 - 5:00)
- **Speaker**: "We designed this structure with transparency in mind. The tool identifies structural parameters but makes it clear it is not tax or investment advice. In our roadmap, we plan to connect QuickBooks and bank webhooks directly, deploy containerized OCR, and launch a conversational partner assistant."
- **Visual**: Slide 9 (Limitations) & Slide 10 (Roadmap).
- **Speaker**: "By automating audits and grounding AI steps in verifiable data, the Financial Document Intelligence Agent changes how SMEs navigate their growth. Thank you, and we're ready for your questions."
