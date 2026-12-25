/* ============================================================================
   El Zatoona — Oral Defense Studio (Frontend State & Interactions)
   Zero build step, zero frameworks, pure handcrafted DOM + SVG animations.
   ============================================================================ */

(() => {
  "use strict";

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  const uid = () => Math.random().toString(16).slice(2, 10);

  // -------------------- Preview Scenario Bank (TM4C123GH6PM) --------------------
  const PREVIEW_BANK = [
    // --- EMB: Embedded Systems (CSE411s — TM4C123GH6PM) ---
    {
      course: "EMB",
      question:
        "Why did you wire the lamp relay in parallel with the manual wall switch, while the plug relay is wired in series with the live wire?",
      context:
        "[CSE411s_Home_Appliances_Control.md lines 5-7]\n- Controls a 220 V lamp via a relay wired in parallel with the manual wall switch (so the wall switch keeps working even when the relay is OFF).\n- Controls a 220 V power plug via a relay wired in series with the live wire (zero power when OFF).",
      citations: [{ source: "CSE411s_Home_Appliances_Control.md", start_line: 5, end_line: 7 }],
      targeted_weak_topic: null,
      sample_weak_answer: "So both the lamp and the plug can be turned on from the phone app.",
      keywords: ["parallel", "series", "manual", "wall switch", "zero", "live wire", "cut", "isolation", "both paths"],
      base: {
        score_out_of_10: 8,
        verdict: "Strong",
        missing_concept:
          "Good high-level answer. You could mention electrical safety and user convenience for additional completeness.",
        ready_to_say_answer:
          "The lamp relay is wired in parallel to work alongside the manual switch, and the plug relay is in series to control power.",
        follow_up_question: "What other components are used in your home automation system?",
        weak_topic: "Relay Control",
      },
      trained: {
        score_out_of_10: 5,
        verdict: "Partially Correct",
        missing_concept:
          "You missed the functional requirement: parallel gives two live paths so the manual wall switch keeps working when the relay is OFF, while series cuts the live wire so the plug has zero power when disabled.",
        ready_to_say_answer:
          "We put the lamp relay's COM/NO contacts in parallel across the manual switch so either path completes the circuit. For the power plug, we need full isolation when disabled, so we cut the live wire and placed the relay contacts in series.",
        follow_up_question:
          "If the manual wall switch is already ON and the phone sends LAMP:0, does the lamp turn off?",
        weak_topic: "Relay Wiring Topology",
      },
    },
    {
      course: "EMB",
      question:
        "Where does the magic number 0x13 in SYSCTL_RCGCGPIO_R |= 0x13 come from, and what happens if you write to GPIO_PORTA_DIR_R without waiting on PRGPIO?",
      context:
        "[CSE411s_Home_Appliances_Control.md lines 20, 33]\ninit_hardware(): Enables clocks for Ports A, B, E (RCGCGPIO |= 0x13), UART1, and ADC0. Waits on SYSCTL_PR* ready flags to avoid Bus Faults.\nSYSCTL_RCGCGPIO_R |= 0x13 -> binary 0001 0011 (Port A bit 0, Port B bit 1, Port E bit 4).",
      citations: [{ source: "CSE411s_Home_Appliances_Control.md", start_line: 33, end_line: 34 }],
      targeted_weak_topic: "TM4C Clock Gating",
      sample_weak_answer: "It is a hex value from the datasheet to turn on the ports we need.",
      keywords: ["0001", "0011", "port a", "port b", "port e", "bit 0", "bit 1", "bit 4", "bus fault", "hard fault", "stabiliz", "ready"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept:
          "Right direction mentioning GPIO clock setup. Consider specifying the exact binary bit positions.",
        ready_to_say_answer:
          "0x13 turns on the clocks for the ports needed by the project, and waiting ensures they initialize properly.",
        follow_up_question: "Which ports are connected to your sensors?",
        weak_topic: "GPIO Setup",
      },
      trained: {
        score_out_of_10: 3,
        verdict: "Needs Work",
        missing_concept:
          "0x13 must be decoded to binary (0001 0011): bit 0 = Port A (0x01), bit 1 = Port B (0x02), bit 4 = Port E (0x10). Skipping SYSCTL_PRGPIO_R triggers a Bus Fault before the peripheral clock stabilizes.",
        ready_to_say_answer:
          "0x13 is 0001 0011 in binary, enabling clocks for Port A (bit 0), Port B (bit 1), and Port E (bit 4). Polling SYSCTL_PRGPIO_R ensures clocks are stable; writing earlier triggers a Cortex-M4 Bus Fault.",
        follow_up_question:
          "How would you verify during debugging that your MCU hit a Bus Fault rather than getting stuck in a loop?",
        weak_topic: "TM4C Clock Gating",
      },
    },
    {
      course: "EMB",
      question:
        "Walk through the math behind UART1_IBRD_R = 104 and UART1_FBRD_R = 11 for the HC-05 at 9600 baud. Why divide by 16?",
      context:
        "[CSE411s_Home_Appliances_Control.md line 34]\nUART1_IBRD_R = 104, UART1_FBRD_R = 11: At 16 MHz and 9600 baud, BRD = 16,000,000 / (16 * 9600) = 104.1667. Integer = 104, fractional = round(0.1667 * 64) = 11.",
      citations: [{ source: "CSE411s_Home_Appliances_Control.md", start_line: 34, end_line: 35 }],
      targeted_weak_topic: null,
      sample_weak_answer: "We divide 16 million by 16 times 9600 because the clock is 16 MHz, giving 104.1667.",
      keywords: ["oversampl", "16x", "64", "10.67", "0.1667", "fraction", "integer", "104", "11", "round"],
      base: {
        score_out_of_10: 8,
        verdict: "Strong",
        missing_concept:
          "Nice explanation of the baud rate registers. Adding the oversampling note would make it stronger.",
        ready_to_say_answer:
          "We divide the clock by 16 times the baud rate to get the integer and fractional parts for IBRD and FBRD.",
        follow_up_question: "What baud rate does the HC-05 module use by default?",
        weak_topic: "UART Configuration",
      },
      trained: {
        score_out_of_10: 6,
        verdict: "Partially Correct",
        missing_concept:
          "The 16 in the denominator is the default 16x UART oversampling factor (NOT the 16 MHz system clock). You also need to state that FBRD scales the fraction by 64: round(0.1667 * 64) = 11.",
        ready_to_say_answer:
          "BRD = 16,000,000 / (16 * 9600) = 104.1667, where 16 is UART's default 16x oversampling mode. We write 104 into IBRD and round(0.1667 * 64) = 11 into FBRD.",
        follow_up_question:
          "What happens to the actual baud rate if you switch the clock to 80 MHz via PLL without updating UART1?",
        weak_topic: "UART Baud Rate Math",
      },
    },
    {
      course: "EMB",
      question:
        "Why poll a 1 ms SysTick counter inside while(1) instead of calling Delay_ms(1000) for the temperature update?",
      context:
        "[CSE411s_Home_Appliances_Control.md lines 28, 36-38]\nmain(): Non-blocking while(1) loop polling UART1 RX and a 1 ms SysTick counter (RELOAD = 16000 - 1, CTRL = 0x05, poll bit 16 0x10000). Door check every 50 ms, temp every 1000 ms.",
      citations: [{ source: "CSE411s_Home_Appliances_Control.md", start_line: 28, end_line: 28 }],
      targeted_weak_topic: "Non-Blocking Timing",
      sample_weak_answer: "Because SysTick is more accurate than Delay_ms.",
      keywords: ["block", "freeze", "miss", "bluetooth", "uart", "responsive", "non-blocking", "bit 16", "count flag", "door"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept:
          "Good point about SysTick being better for timing. You could also mention multitasking benefits.",
        ready_to_say_answer:
          "SysTick is more reliable than Delay_ms and lets the loop handle temperature and door checks better.",
        follow_up_question: "What clock frequency does the TM4C123 run on by default?",
        weak_topic: "Timers",
      },
      trained: {
        score_out_of_10: 4,
        verdict: "Needs Work",
        missing_concept:
          "The core reason is responsiveness, not accuracy. Delay_ms(1000) blocks the CPU for a full second, dropping incoming Bluetooth commands and door transitions. Polling bit 16 keeps UART live while timing 50 ms and 1000 ms tasks.",
        ready_to_say_answer:
          "A blocking Delay_ms(1000) freezes the loop for a second and misses UART1 commands. Polling the 1 ms SysTick COUNT flag (bit 16) keeps while(1) non-blocking so commands respond immediately while periodic reads stay on schedule.",
        follow_up_question: "Why is NVIC_ST_RELOAD_R set to 16000 - 1 instead of 16000?",
        weak_topic: "Non-Blocking Timing",
      },
    },
    // --- SDP: Software Design Patterns (CSE336s — Campus Parking Management) ---
    {
      course: "SDP",
      question:
        "Why doesn't ParkingController manage List<Reservation> directly, and why wrap reserve/cancel/complete in ParkingCommand instead of calling CampusParkingFacade directly?",
      context:
        "[CSE336s Campus Parking — ParkingController.java / CampusParkingFacade.java]\nSetup/query calls hit CampusParkingFacade directly. Lifecycle actions wrap calls in ParkingCommand executed through CommandInvoker with commandHistory and NoCommand undo.",
      citations: [{ source: "CampusParking_Design_Report.md", start_line: 14, end_line: 22 }],
      targeted_weak_topic: null,
      sample_weak_answer: "To follow OOP principles and keep the code clean and organized.",
      keywords: ["single responsibility", "srp", "loose", "facade", "receiver", "commandhistory", "history", "undo", "nocommand", "encapsulat"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept: "Good general idea about OOP organization. Mentioning the Command pattern benefits would strengthen it.",
        ready_to_say_answer: "Using a Facade and Command objects keeps the controller clean and separates responsibilities.",
        follow_up_question: "Which design patterns did you use in your project?",
        weak_topic: "OOP Design",
      },
      trained: {
        score_out_of_10: 3,
        verdict: "Needs Work",
        missing_concept: "Too vague for CSE336s. Call out Single Responsibility + loose coupling, explain that CampusParkingFacade hides 6 subsystem steps as the Receiver, and state that CommandInvoker adds commandHistory logging and one-level undo safely using NoCommand.",
        ready_to_say_answer: "Managing raw lists in ParkingController violates Single Responsibility and loose coupling. CampusParkingFacade hides validation, fees, and observers behind one API (acting as the Receiver), while ParkingCommand via CommandInvoker adds automatic commandHistory logging and safe one-level undo with NoCommand.",
        follow_up_question: "If ParkingController doesn't store logs, where do showAuditLog() and showCommandHistory() pull their data from?",
        weak_topic: "Command & Facade Roles",
      },
    },
    {
      course: "SDP",
      question:
        "State and Strategy have nearly identical UML diagrams. How do you tell them apart in Campus Parking, and what happens if you complete an already-cancelled reservation?",
      context:
        "[CSE336s Campus Parking — ReservationState.java / ParkingPolicyStrategy.java]\nCampusParkingFacade holds ParkingPolicyStrategy (StudentPermitPolicy, StaffPriorityPolicy, etc.). Reservation delegates complete()/cancel() to ActiveState/CompletedState/CancelledState.",
      citations: [{ source: "CampusParking_Design_Report.md", start_line: 29, end_line: 38 }],
      targeted_weak_topic: null,
      sample_weak_answer: "Strategy changes the pricing formula and State checks the reservation status.",
      keywords: ["client", "inject", "runtime", "lifecycle", "transition", "illegalstateexception", "parkingcontroller", "view", "setpolicystrategy"],
      base: {
        score_out_of_10: 8,
        verdict: "Strong",
        missing_concept: "Nice distinction! Adding what exception gets thrown would make your answer complete.",
        ready_to_say_answer: "Strategy swaps algorithms while State tracks the object's status and prevents invalid actions.",
        follow_up_question: "Can you swap strategies at runtime?",
        weak_topic: "State & Strategy",
      },
      trained: {
        score_out_of_10: 5,
        verdict: "Partially Correct",
        missing_concept: "State who drives the change (client injects Strategy via setPolicyStrategy vs. concrete States drive lifecycle transitions automatically) and mention the terminal error path: IllegalStateException caught by ParkingController and shown by ParkingConsoleView.",
        ready_to_say_answer: "In Strategy, the client explicitly selects and injects interchangeable policies at runtime. In State, concrete states drive lifecycle transitions internally without if/else chains. Calling complete() on CancelledState throws IllegalStateException, caught by ParkingController and displayed by ParkingConsoleView.",
        follow_up_question: "Why doesn't Reservation print the error message itself with System.out.println?",
        weak_topic: "State vs Strategy",
      },
    },
    {
      course: "SDP",
      question:
        "Why should notifyObservers() iterate over a defensive copy of the observer list, and where does event filtering live?",
      context:
        "[CSE336s Campus Parking — ParkingSubject / CryptoExchange]\nCampusParkingFacade notifies DriverNotificationObserver and OccupancyAuditLogObserver via onReservationEvent(...).",
      citations: [{ source: "SDP_Observer_Notes.md", start_line: 8, end_line: 15 }],
      targeted_weak_topic: null,
      sample_weak_answer: "So it doesn't crash when updating observers, and filtering can be anywhere.",
      keywords: ["concurrentmodificationexception", "unsubscribe", "removeobserver", "defensive", "concrete observer", "ocp", "open-closed", "loosely coupled", "push"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept: "Good intuition about avoiding crashes. Name the specific Java exception for extra credit.",
        ready_to_say_answer: "Copying the list makes looping safer while observers subscribe or unsubscribe.",
        follow_up_question: "Are you using push or pull mode?",
        weak_topic: "Observer Pattern",
      },
      trained: {
        score_out_of_10: 4,
        verdict: "Needs Work",
        missing_concept: "Name ConcurrentModificationException (triggered if an observer unsubscribes mid-loop), and state firmly that filtering belongs inside each Concrete Observer — NOT inside the Subject — to preserve loose coupling and the Open-Closed Principle.",
        ready_to_say_answer: "Iterating over new ArrayList<>(observers) prevents ConcurrentModificationException if an observer removes itself during broadcast. Filtering belongs strictly inside each Concrete Observer so the Subject remains loosely coupled and Open-Closed.",
        follow_up_question: "Is your implementation push model or pull model, and how can you tell?",
        weak_topic: "Observer Pattern Mechanics",
      },
    },
    // --- DIP: Digital Image Processing (CSE472s) ---
    {
      course: "DIP",
      question:
        "For an M x N image with average intensity f_bar, what is F(0,0), what happens spatially if you double F(0,0), and what happens after zero-padding to P x Q?",
      context:
        "[CSE472s Week 4 — 2D DFT DC Component]\nF(0,0) = sum_x sum_y f(x,y) = MN * f_bar. Zero-padding to P x Q preserves total pixel sum while dividing by P*Q.",
      citations: [{ source: "CSE472s_Week4_DFT.pdf", start_line: 11, end_line: 18 }],
      targeted_weak_topic: null,
      sample_weak_answer: "F(0,0) is the average brightness, so doubling it multiplies every pixel by 2.",
      keywords: ["sum", "mn", "offset", "add", "constant", "brighten", "unchanged", "zero-pad", "pq", "mn/pq", "1/mn"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept: "Close! F(0,0) is related to overall brightness, so doubling it makes the image brighter.",
        ready_to_say_answer: "F(0,0) represents the DC brightness component, and doubling it raises the brightness of the image.",
        follow_up_question: "Why do we call fftshift before displaying the DFT spectrum?",
        weak_topic: "DFT Basics",
      },
      trained: {
        score_out_of_10: 2,
        verdict: "Incorrect",
        missing_concept: "F(0,0) is the SUM (MN * f_bar), not the average — and doubling it adds a constant +f_bar offset via 1/MN rather than multiplying pixels by 2! Zero-padding keeps F_p(0,0) unchanged while shrinking the average by MN/(PQ).",
        ready_to_say_answer: "F(0,0) equals MN * f_bar (sum of all intensities). Doubling it adds a uniform offset of +f_bar to every pixel rather than multiplying by 2. Zero-padding adds zeros only, so F_p(0,0) stays unchanged while the average shrinks by MN/(PQ).",
        follow_up_question: "How do you prove from H(u,v) whether a 1D spatial kernel is low-pass or high-pass?",
        weak_topic: "2D DFT DC Component",
      },
    },
    {
      course: "DIP",
      question:
        "Why does naive inverse filtering fail at motion-blur nulls, how does Wiener K behave near 0 vs. large K, and when is CLS preferred?",
      context:
        "[CSE472s Week 5 — Restoration]\nG = HF + N. Inverse: G/H = F + N/H. Wiener: H*/(|H|^2 + K). CLS: H*/(|H|^2 + gamma * |P|^2).",
      citations: [{ source: "CSE472s_Week5_Restoration.pdf", start_line: 22, end_line: 31 }],
      targeted_weak_topic: null,
      sample_weak_answer: "Inverse filtering divides by zero where H is small, so Wiener adds K to stop noise from exploding.",
      keywords: ["null", "blow", "noise", "s_f", "s_n", "spectrum", "variance", "gamma", "cls", "flat patch", "smoothness"],
      base: {
        score_out_of_10: 8,
        verdict: "Strong",
        missing_concept: "Good summary of inverse and Wiener filtering. Adding a sentence on CLS will round it out.",
        ready_to_say_answer: "Inverse filtering amplifies noise at zeros of H, while Wiener uses K to stabilize division.",
        follow_up_question: "What causes motion blur in a camera image?",
        weak_topic: "Restoration",
      },
      trained: {
        score_out_of_10: 6,
        verdict: "Partially Correct",
        missing_concept: "You skipped CLS completely: CLS is preferred in practice because it does NOT require the unknown undegraded image spectrum S_f(u,v) — only noise variance (from a flat patch) and smoothness multiplier gamma.",
        ready_to_say_answer: "Inverse filtering computes F + N/H, blowing up at motion-blur nulls. In Wiener, K approximates S_n/S_f: K->0 approaches inverse filtering, while large K suppresses noise with softer deblurring. CLS is preferred because it doesn't need unknown S_f — only noise variance and gamma.",
        follow_up_question: "At what value of |H(u,v)|^2 does the Wiener gain equal 0.5?",
        weak_topic: "Image Restoration Filters",
      },
    },
    {
      course: "DIP",
      question:
        "With isolated white specks outside and black pinholes inside, does the order of Opening and Closing matter? And why must Region Filling use a 4-connected cross SE?",
      context:
        "[CSE472s Week 6 — Morphology]\n(A open B) close B != (A close B) open B. Iterative Region Filling: X_k = (X_{k-1} dilate B) intersect A^c.",
      citations: [{ source: "CSE472s_Week6_Morphology.pdf", start_line: 15, end_line: 24 }],
      targeted_weak_topic: null,
      sample_weak_answer: "No, both orders clean up the image, and any 3x3 structuring element works for filling.",
      keywords: ["open first", "commute", "glue", "merge", "puff", "diagonal", "leak", "8-connected", "4-connected", "cross"],
      base: {
        score_out_of_10: 6,
        verdict: "Partially Correct",
        missing_concept: "Actually, order can affect morphological pipelines slightly. Double-check the structuring element choice.",
        ready_to_say_answer: "It's best to apply Opening before Closing so background noise is cleaned up first.",
        follow_up_question: "What is the difference between dilation and erosion?",
        weak_topic: "Morphology",
      },
      trained: {
        score_out_of_10: 1,
        verdict: "Incorrect",
        missing_concept: "Both claims are backwards! Opening and Closing do NOT commute — you must Open first, or Closing dilates white specks and glues them to the object. A 3x3 square SE leaks diagonally through an 8-connected boundary, so Region Filling MUST use a 4-connected cross SE.",
        ready_to_say_answer: "Yes — Open first to erase isolated white specks before Closing fills black pinholes; Closing first puffs specks up and can glue them onto the object. Region Filling must use a 4-connected cross SE so dilation never leaks diagonally across an 8-connected boundary.",
        follow_up_question: "In Hit-or-Miss Transform, why isn't plain erosion A erode B1 enough?",
        weak_topic: "Morphological Image Processing",
      },
    },
    // --- SPM: Software Project Management ---
    {
      course: "SPM",
      question:
        "Why use Function Points instead of Lines of Code to size a project, and how do you measure QA effectiveness before release?",
      context:
        "[SPM Lecture 3 — Software Metrics]\nFPA: EI, EO, EQ, ILF, EIF/ELF with 14 VAF factors. DRE = (1 - Customer Defects / Total Defects) * 100.",
      citations: [{ source: "SPM_Lec03_Metrics.pdf", start_line: 9, end_line: 19 }],
      targeted_weak_topic: null,
      sample_weak_answer: "Because Function Points are easier to count than LOC, and QA tracks bugs.",
      keywords: ["language", "independent", "ei", "eo", "eq", "ilf", "eif", "vaf", "dre", "defect removal", "customer"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept: "Good start on Function Points! Mentioning defect metrics makes your answer even stronger.",
        ready_to_say_answer: "Function Points measure features rather than raw code lines, and QA measures defects found before release.",
        follow_up_question: "What are the 4 metric scopes in SPM?",
        weak_topic: "SPM Metrics",
      },
      trained: {
        score_out_of_10: 3,
        verdict: "Needs Work",
        missing_concept: "Never just say 'easier to count'! State that Function Points are **language-independent** (counting EI, EO, EQ, ILF, EIF adjusted by 14 VAF factors), and give the exact **DRE** formula: (1 - Customer Defects / Total Defects) * 100.",
        ready_to_say_answer: "Function Points are programming-language independent and size logical functionality from EI, EO, EQ, ILF, and EIF adjusted by 14 VAF factors. QA effectiveness is measured with Defect Removal Efficiency: DRE = (1 - Customer Defects / Total Defects) * 100.",
        follow_up_question: "How does Cost of Quality (CoQ) differ from Cost of Poor Quality (CoPQ)?",
        weak_topic: "Software Metrics & Quality",
      },
    },
    {
      course: "SPM",
      question:
        "Which COCOMO II stage model is used during active construction, and how does Application Composition handle reused components?",
      context:
        "[SPM Lecture 5 — COCOMO II]\nStages: Application Composition, Early Design, Post-Architecture. NOP = OP * (100 - %reuse) / 100; Effort = NOP / PROD.",
      citations: [{ source: "SPM_Lec05_COCOMO_II.pdf", start_line: 12, end_line: 21 }],
      targeted_weak_topic: null,
      sample_weak_answer: "Early Design is used during coding, and reuse lowers the total Object Points.",
      keywords: ["post-architecture", "nop", "new object points", "100", "reuse", "prod", "screen", "report", "3gl"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept: "Right idea about reuse lowering effort. Double-check the COCOMO II stage names.",
        ready_to_say_answer: "COCOMO II adjusts Object Points for reuse before dividing by developer productivity.",
        follow_up_question: "What does COCOMO stand for?",
        weak_topic: "Cost Estimation",
      },
      trained: {
        score_out_of_10: 3,
        verdict: "Needs Work",
        missing_concept: "Wrong stage model! Active construction uses **Post-Architecture** (not Early Design). State the exact reuse formula: NOP = OP * (100 - %reuse) / 100, then Effort = NOP / PROD.",
        ready_to_say_answer: "The Post-Architecture Stage Model is used during active construction. Application Composition computes Object Points from weighted Screens, Reports, and 3GL components, adjusts for reuse via NOP = OP * (100 - %reuse) / 100, then divides by PROD for effort in person-months.",
        follow_up_question: "Which two factors classify a Screen or Report as Simple, Medium, or Difficult?",
        weak_topic: "COCOMO II Estimation",
      },
    },
    {
      course: "SPM",
      question:
        "When drawing an Activity-on-Arrow (AOA) network diagram, when are you forced to add a dashed dummy activity, and how does AON avoid it?",
      context:
        "[SPM Lecture 7 — Network Diagrams]\nAOA uses arrows for tasks and circles for events/milestones (dummy duration = 0). AON uses boxes for tasks.",
      citations: [{ source: "SPM_Lec07_CPM.pdf", start_line: 5, end_line: 12 }],
      targeted_weak_topic: null,
      sample_weak_answer: "When arrows cross over each other so the diagram looks cleaner.",
      keywords: ["false dependency", "duration 0", "only", "both", "predecessor", "node", "box", "arrow", "dependency"],
      base: {
        score_out_of_10: 6,
        verdict: "Partially Correct",
        missing_concept: "Dummy arrows are used to clarify diagram relationships in AOA.",
        ready_to_say_answer: "Dummy activities represent zero-duration dependencies that AON handles automatically.",
        follow_up_question: "What is Total Slack on the Critical Path?",
        weak_topic: "Network Diagrams",
      },
      trained: {
        score_out_of_10: 2,
        verdict: "Incorrect",
        missing_concept: "Nothing to do with visual crossings! A 0-duration dashed dummy arrow prevents a **false dependency** when one task depends only on A while another depends on both A and B. AON avoids dummies completely because boxes are tasks and arrows are direct dependencies.",
        ready_to_say_answer: "In AOA, you add a 0-duration dashed dummy activity when one task depends only on predecessor A while another depends on both A and B, preventing a false dependency. AON avoids dummy arrows because tasks are boxes and arrows represent dependencies directly.",
        follow_up_question: "In Scrum, who handles mid-sprint interruptions and who controls Product Backlog entry?",
        weak_topic: "Network Diagrams (AOA/AON)",
      },
    },
    // --- DAA: Design & Analysis of Algorithms (CSE431s — DominoTiling & Labs) ---
    {
      course: "DAA",
      question:
        "Your report states DominoTiling is O(n^2 * 2^(n^2/2)), over 2^31 calls for n=8. Why does n=8 finish almost instantly while n=7 stalls?",
      context:
        "[CSE431s Course Project — DominoTiling.java]\nBrute-force backtracking bruteForceTile on n x n board missing two opposite-colored squares. Time: O(n^2 * 2^(n^2/2)), Aux Space: O(n^2).",
      citations: [{ source: "DominoTiling.java", start_line: 38, end_line: 52 }],
      targeted_weak_topic: null,
      sample_weak_answer: "Because 8 is a nice even number so the computer solves it faster.",
      keywords: ["gomory", "opposite", "valid", "first", "branch", "47", "odd", "exhaust", "dead-end", "false"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept: "Right observation about even vs. odd boards. Mentioning why odd boards fail makes it stronger.",
        ready_to_say_answer: "Even boards have valid tilings so the search succeeds early, while odd boards fail.",
        follow_up_question: "What is the auxiliary space complexity of your solution?",
        weak_topic: "Backtracking Runtime",
      },
      trained: {
        score_out_of_10: 3,
        verdict: "Needs Work",
        missing_concept: "Name **Gomory's theorem** (guarantees a tiling exists on even boards with opposite-colored missing cells, so DFS hits a solution almost immediately), and explain odd n=7 leaves 47 cells (odd) — forcing backtracking to exhaust every dead-end branch before returning false.",
        ready_to_say_answer: "By Gomory's theorem, an even board missing two opposite-colored squares always has valid tilings, so bruteForceTile hits a solution on one of the first branches. On odd n=7, n^2 - 2 = 47 is odd so no tiling exists, forcing it to exhaust every dead-end branch before returning false.",
        follow_up_question: "What happens if you remove two same-colored squares on an even 4x4 board?",
        weak_topic: "Backtracking & Complexity Bounds",
      },
    },
    {
      course: "DAA",
      question:
        "Why does Dijkstra fail on negative edge weights, and how does Dynamic Programming avoid that greedy trap on a multistage graph?",
      context:
        "[CSE431s Lectures 4 & 8 — Greedy vs DP]\nDijkstra finalizes min-label unvisited vertex u irrevocably. Multistage graph evaluates future stages systematically.",
      citations: [{ source: "CSE431s_Greedy_vs_DP.pdf", start_line: 16, end_line: 25 }],
      targeted_weak_topic: null,
      sample_weak_answer: "Dijkstra doesn't work well with negatives, and DP uses a table instead.",
      keywords: ["irrevocable", "finaliz", "non-negative", "shorter", "future", "stage", "backward", "subproblem", "invariant"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept: "Good start — briefly explain why negative edges break Dijkstra's assumption.",
        ready_to_say_answer: "Dijkstra assumes edge weights are positive, whereas DP checks all paths systematically.",
        follow_up_question: "What is the time complexity of Dijkstra with a binary heap?",
        weak_topic: "Shortest Paths",
      },
      trained: {
        score_out_of_10: 4,
        verdict: "Needs Work",
        missing_concept: "Use the course's exact reasoning: Dijkstra's greedy choice is **irrevocable**, assuming all remaining edges are >= 0 so no future path can beat a finalized vertex. A negative edge breaks that invariant. DP evaluates optimal future stage costs systematically instead of committing early.",
        ready_to_say_answer: "Dijkstra's greedy choice is irrevocable: once a vertex is finalized, it assumes non-negative weights guarantee no shorter path can arrive later. A negative edge violates that invariant. DP avoids premature commitment by evaluating optimal subproblem costs across future stages.",
        follow_up_question: "How does MaxAdjDiff DP achieve Theta(n) time and Theta(1) auxiliary space?",
        weak_topic: "Greedy vs Dynamic Programming",
      },
    },
    {
      course: "DAA",
      question:
        "In MaxFlow (Ford-Fulkerson), why add delta to the backward residual edge R[v][u], and when should you model a problem as Linear Programming instead?",
      context:
        "[CSE431s Lab 05 & Assignment 4 — MaxFlow vs LP]\nResidual matrix R updated along augmenting path: R[u][v] -= delta; R[v][u] += delta. Complexity: O((F+1)V^2).",
      citations: [{ source: "MaxFlow.java", start_line: 24, end_line: 36 }],
      targeted_weak_topic: null,
      sample_weak_answer: "We update R[v][u] to track the graph in both directions, and LP is more general.",
      keywords: ["undo", "cancel", "redirect", "reroute", "suboptimal", "local optimum", "cost", "budget", "quota", "multiple source"],
      base: {
        score_out_of_10: 7,
        verdict: "Partially Correct",
        missing_concept: "Good high-level answer. Explaining what backward edges allow you to undo makes it stronger.",
        ready_to_say_answer: "Backward edges let the algorithm adjust flow, and LP is used when there are extra constraints.",
        follow_up_question: "Why is Ford-Fulkerson O((F+1)V^2) on an adjacency matrix?",
        weak_topic: "Network Flow",
      },
      trained: {
        score_out_of_10: 4,
        verdict: "Needs Work",
        missing_concept: "Be concrete: R[v][u] creates an **'undo' residual edge** so later augmenting paths can cancel and reroute suboptimal flow (avoiding local optima). Switch to **LP** whenever edge costs, budgets, minimum quotas, or multiple sources/sinks exist — MaxFlow only maximizes single-source-to-sink throughput.",
        ready_to_say_answer: "Adding delta to R[v][u] creates an undo (backward) residual edge so later augmenting paths can cancel and reroute suboptimal flow. Use Linear Programming whenever edge costs, budgets, quotas, or multiple sources/sinks matter — MaxFlow only maximizes single-source-to-single-sink throughput.",
        follow_up_question: "Why is Ford-Fulkerson on an adjacency matrix written as O((F+1)V^2)?",
        weak_topic: "Max Flow & Linear Programming",
      },
    },
  ];

  // -------------------- App State --------------------
  const state = {
    sessionId: uid(),
    activeTab: "practice",
    mode: "preview", // "preview" | "live"
    baseUrl: "",
    apiKey: "el-zatoona-secret-key",
    useAdapter: true,
    adapterLoaded: false,
    connStatus: "preview", // preview | live | err
    mood: "Strict",
    compare: false,
    activeCourse: "ALL", // "ALL" | "EMB" | "SDP" | "DIP" | "SPM" | "DAA"
    demoIdx: 0,
    files: [],
    currentQ: null,
    history: [], // { question, answer, eval, baseEval?, citations, delta? }
    weakTopics: {}, // topic -> count
    lastEval: null, // { base?, trained?, mode }
    transcriptFilter: "all",
    sourceOpen: false,
  };

  // -------------------- Theme --------------------
  const savedTheme = localStorage.getItem("ez_theme") || "light";
  document.documentElement.setAttribute("data-theme", savedTheme);

  $("#themeToggleBtn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme");
    const next = cur === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("ez_theme", next);
  });

  // -------------------- Toasts --------------------
  function toast(msg) {
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = msg;
    $("#toastStack").appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateY(8px)";
      el.style.transition = "all 0.18s ease";
      setTimeout(() => el.remove(), 200);
    }, 2400);
  }

  // -------------------- Sliding Tab Indicator --------------------
  function updateTabIndicator() {
    const nav = $("#tabNav");
    const active = nav.querySelector(".tab-btn.active");
    const ind = $("#tabIndicator");
    if (!active || !ind) return;
    ind.style.width = `${active.offsetWidth}px`;
    ind.style.transform = `translateX(${active.offsetLeft - 4}px)`;
  }

  function switchTab(tabName) {
    state.activeTab = tabName;
    $$(".tab-btn").forEach((b) => {
      const on = b.dataset.tab === tabName;
      b.classList.toggle("active", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
    $$(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `panel-${tabName}`));
    updateTabIndicator();
    if (tabName === "progress") renderProgress();
    if (tabName === "sheet") renderCheatSheet();
    if (tabName === "files") renderFiles();
  }

  $$(".tab-btn").forEach((btn) => btn.addEventListener("click", () => switchTab(btn.dataset.tab)));
  $$("[data-tab-link]").forEach((a) =>
    a.addEventListener("click", (e) => {
      e.preventDefault();
      switchTab(a.dataset.tabLink);
    })
  );
  window.addEventListener("resize", updateTabIndicator);

  // -------------------- Proxy API Helpers --------------------
  async function callBackend(endpoint, method = "POST", payload = null) {
    const res = await fetch("/api/proxy", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        base_url: state.baseUrl,
        endpoint,
        method,
        api_key: state.apiKey,
        payload,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || data.error || `HTTP ${res.status}`);
    return data;
  }

  // -------------------- Helpers --------------------
  const toneOf = (score) => (score >= 8 ? "good" : score >= 5 ? "warn" : "bad");
  const moodLabel = (m) => (m === "Chill" ? "Lenient" : m === "Final Boss" ? "Panel" : "Strict");

  function fmtCitations(citations) {
    if (!citations || !citations.length) return "No source citation";
    return citations.map((c) => `${c.source}:${c.start_line}-${c.end_line}`).join(", ");
  }

  function avgScore() {
    if (!state.history.length) return null;
    const sum = state.history.reduce((a, h) => a + h.eval.score_out_of_10, 0);
    return sum / state.history.length;
  }

  function avgDelta() {
    const ds = state.history.filter((h) => typeof h.delta === "number").map((h) => h.delta);
    if (!ds.length) return null;
    return ds.reduce((a, b) => a + b, 0) / ds.length;
  }

  function updateNavBadges() {
    const fBadge = $("#filesCountBadge");
    fBadge.textContent = String(state.files.length);
    fBadge.classList.toggle("hidden", state.files.length === 0);
    const pBadge = $("#progressCountBadge");
    pBadge.textContent = String(state.history.length);
    pBadge.classList.toggle("hidden", state.history.length === 0);
  }

  // -------------------- Connection Modal --------------------
  const openModal = () => $("#connModal").classList.remove("hidden");
  const closeModal = () => $("#connModal").classList.add("hidden");

  $("#openConnBtn").addEventListener("click", openModal);
  $("#closeConnBtn").addEventListener("click", closeModal);
  $("#saveConnBtn").addEventListener("click", () => {
    state.baseUrl = $("#backendUrlInput").value.trim();
    state.apiKey = $("#apiKeyInput").value.trim();
    state.useAdapter = $("#useAdapterToggle").checked;
    closeModal();
    syncConnUI();
    toast(state.mode === "preview" ? "Using local preview mode" : "Connection settings saved");
  });
  $("#connModal").addEventListener("click", (e) => {
    if (e.target === $("#connModal")) closeModal();
  });

  function syncConnUI() {
    const isLive = state.mode === "live";
    $$(".mode-opt").forEach((b) => b.classList.toggle("active", b.dataset.mode === state.mode));
    $("#liveFields").classList.toggle("disabled", !isLive);
    $("#testConnBtn").classList.toggle("hidden", !isLive);

    const navDot = $("#navStatusDot");
    const modDot = $("#modalStatusDot");
    navDot.className = "status-dot";
    modDot.className = "status-dot";

    if (!isLive) {
      navDot.classList.add("preview");
      modDot.classList.add("preview");
      $("#navStatusLabel").textContent = "Preview";
      $("#modalStatusText").textContent = "Running in local preview mode (static TM4C123 samples)";
    } else if (state.connStatus === "live") {
      navDot.classList.add("live");
      modDot.classList.add("live");
      $("#navStatusLabel").textContent = state.adapterLoaded ? "Live · Adapter" : "Live · Base";
      $("#modalStatusText").textContent = state.adapterLoaded
        ? "Connected to Kaggle GPU with QLoRA adapter loaded"
        : "Connected to Kaggle GPU (base model only)";
    } else if (state.connStatus === "err") {
      navDot.classList.add("err");
      modDot.classList.add("err");
      $("#navStatusLabel").textContent = "Offline";
      $("#modalStatusText").textContent = "Could not reach backend URL";
    } else {
      navDot.classList.add("preview");
      modDot.classList.add("preview");
      $("#navStatusLabel").textContent = "Not tested";
      $("#modalStatusText").textContent = "Paste your Kaggle ngrok URL and click Test connection";
    }
    const syncBtn = $("#syncKaggleBtn");
    if (syncBtn) syncBtn.classList.toggle("hidden", !isLive || !state.files.length);
  }

  $$(".mode-opt").forEach((btn) =>
    btn.addEventListener("click", () => {
      const prev = state.mode;
      state.mode = btn.dataset.mode;
      if (state.mode === "preview") {
        state.connStatus = "preview";
        state.files.forEach((f) => (f.indexed = true));
      } else if (prev === "preview") {
        if (state.connStatus === "preview") state.connStatus = "idle";
        // Mark preview-staged files as needing upload to Kaggle
        state.files.forEach((f) => (f.indexed = false));
      }
      syncConnUI();
      if (state.activeTab === "files") renderFiles();
    })
  );

  $("#testConnBtn").addEventListener("click", async () => {
    state.baseUrl = $("#backendUrlInput").value.trim();
    state.apiKey = $("#apiKeyInput").value.trim();
    if (!state.baseUrl) {
      toast("Paste your Kaggle ngrok URL first");
      return;
    }
    $("#testConnBtn").textContent = "Testing...";
    try {
      const info = await callBackend("/health", "GET");
      state.connStatus = "live";
      state.adapterLoaded = Boolean(info.adapter_loaded);
      syncConnUI();
      toast("Connected to Kaggle endpoint");
      // Auto-sync any staged files so Live mode works immediately
      if (state.files.some((f) => !f.indexed)) {
        await ingestCurrentFiles();
      }
    } catch (err) {
      state.connStatus = "err";
      syncConnUI();
      toast(`Connection failed: ${err.message}`);
    } finally {
      $("#testConnBtn").textContent = "Test connection";
    }
  });

  // -------------------- Mood & Compare Controls --------------------
  $$("#moodControl .seg-btn").forEach((btn) =>
    btn.addEventListener("click", () => {
      state.mood = btn.dataset.mood;
      $$("#moodControl .seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
      $("#qMoodBadge").textContent = moodLabel(state.mood);
    })
  );
  $("#compareToggle").addEventListener("change", (e) => {
    state.compare = e.target.checked;
  });

  // -------------------- Source Drawer --------------------
  $("#toggleSourceBtn").addEventListener("click", () => {
    state.sourceOpen = !state.sourceOpen;
    $("#sourceDrawer").classList.toggle("open", state.sourceOpen);
  });

  // -------------------- Question Loading --------------------
  function renderCurrentQuestion() {
    const q = state.currentQ;
    if (!q) return;
    const idx = state.history.length + (state.lastEval ? 0 : 1);
    $("#qNumBadge").textContent = `Q${String(idx).padStart(2, "0")}`;
    const cBadge = $("#qCourseBadge");
    if (cBadge) {
      cBadge.textContent = q.course || (state.activeCourse === "ALL" ? "LIVE" : state.activeCourse);
    }
    $("#qMoodBadge").textContent = moodLabel(state.mood);

    const wtBadge = $("#qWeakTargetBadge");
    if (q.targeted_weak_topic) {
      wtBadge.textContent = `Targeting: ${q.targeted_weak_topic}`;
      wtBadge.classList.remove("hidden");
    } else {
      wtBadge.classList.add("hidden");
    }

    $("#qCiteText").textContent = fmtCitations(q.citations);
    $("#sourceLinesMeta").textContent = fmtCitations(q.citations);
    $("#qHeading").textContent = q.question;
    $("#qSourceCode").textContent = q.context || "";
    $("#sourceDrawer").classList.toggle("open", state.sourceOpen);

    // Subtle pop animation on new question
    const card = $("#questionCard");
    card.style.animation = "none";
    void card.offsetWidth;
    card.style.animation = "riseIn 0.25s cubic-bezier(0.22, 1, 0.36, 1)";
  }

  async function askNextQuestion(forcedHint = null) {
    const hint = (forcedHint !== null ? forcedHint : $("#topicInput").value).trim();
    if (forcedHint !== null) $("#topicInput").value = forcedHint;

    state.lastEval = null;
    state.sourceOpen = false;
    $("#evalSection").classList.add("hidden");
    $("#answerInput").value = "";
    updateWordCount();

    if (state.mode === "preview") {
      const pool =
        state.activeCourse === "ALL"
          ? PREVIEW_BANK
          : PREVIEW_BANK.filter((q) => q.course === state.activeCourse);
      const activePool = pool.length ? pool : PREVIEW_BANK;
      let item;
      if (hint) {
        const lower = hint.toLowerCase();
        item =
          activePool.find(
            (q) =>
              q.question.toLowerCase().includes(lower) ||
              (q.targeted_weak_topic || "").toLowerCase().includes(lower) ||
              q.trained.weak_topic.toLowerCase().includes(lower) ||
              (q.course || "").toLowerCase() === lower
          ) || activePool[state.demoIdx % activePool.length];
      } else {
        item = activePool[state.demoIdx % activePool.length];
      }
      state.demoIdx += 1;
      state.currentQ = item;
      renderCurrentQuestion();
      return;
    }

    if (!state.baseUrl) {
      openModal();
      toast("Connect your Kaggle backend first");
      return;
    }

    $("#askBtn").disabled = true;
    let askSecs = 0;
    $("#askBtn .btn-label").textContent = "Thinking... 0s";
    const askTimer = setInterval(() => {
      askSecs += 1;
      $("#askBtn .btn-label").textContent = `Thinking... ${askSecs}s`;
    }, 1000);
    try {
      let res;
      try {
        res = await callBackend("/ask", "POST", {
          session_id: state.sessionId,
          difficulty: state.mood,
          topic_hint: hint || null,
          use_trained_ta: state.useAdapter,
        });
      } catch (firstErr) {
        // Auto-ingest local files once if Kaggle session has none indexed yet
        if (String(firstErr.message).toLowerCase().includes("no project files") && state.files.length) {
          toast("Syncing project files to Kaggle...");
          await ingestCurrentFiles();
          res = await callBackend("/ask", "POST", {
            session_id: state.sessionId,
            difficulty: state.mood,
            topic_hint: hint || null,
            use_trained_ta: state.useAdapter,
          });
        } else {
          throw firstErr;
        }
      }
      state.currentQ = res;
      renderCurrentQuestion();
    } catch (err) {
      toast(`Could not load question: ${err.message}`);
    } finally {
      clearInterval(askTimer);
      $("#askBtn").disabled = false;
      $("#askBtn .btn-label").textContent = "New question";
    }
  }

  $("#askBtn").addEventListener("click", () => askNextQuestion());

  // -------------------- Composer --------------------
  function updateWordCount() {
    const txt = $("#answerInput").value.trim();
    const n = txt ? txt.split(/\s+/).length : 0;
    $("#wordCount").textContent = `${n} word${n === 1 ? "" : "s"} · Ctrl+Enter to submit`;
  }
  $("#answerInput").addEventListener("input", updateWordCount);
  $("#clearAnswerBtn").addEventListener("click", () => {
    $("#answerInput").value = "";
    updateWordCount();
    $("#answerInput").focus();
  });
  $("#fillSampleBtn").addEventListener("click", () => {
    const sample =
      (state.currentQ && state.currentQ.sample_weak_answer) ||
      "Because it was easier to wire up that way and worked in testing.";
    $("#answerInput").value = sample;
    updateWordCount();
    $("#answerInput").focus();
  });

  // -------------------- Evaluation Rendering (Animated Score Ring!) --------------------
  function renderEvalCard(title, subtitle, ev, { featured = false, cardId = "c" } = {}) {
    const score = Math.max(0, Math.min(10, parseInt(ev.score_out_of_10, 10) || 0));
    const tone = toneOf(score);
    const circ = 2 * Math.PI * 23; // r=23 -> ~144.51
    const targetOffset = circ * (1 - score / 10);

    return `
      <article class="card eval-card ${featured ? "featured" : ""}">
        <div class="eval-card-head">
          <div class="eval-model-meta">
            <div class="eval-model-name">
              ${esc(title)}
              ${featured ? '<span class="tag-mini">QLoRA</span>' : ""}
            </div>
            <div class="eval-model-sub">${esc(subtitle)}</div>
          </div>
          <div class="score-ring-box">
            <svg class="score-ring-svg" viewBox="0 0 58 58">
              <circle class="ring-track" cx="29" cy="29" r="23" />
              <circle class="ring-fill ring-${tone}" id="ring-${cardId}" cx="29" cy="29" r="23"
                stroke-dasharray="${circ.toFixed(2)}"
                stroke-dashoffset="${circ.toFixed(2)}"
                data-target="${targetOffset.toFixed(2)}" />
            </svg>
            <div class="score-ring-text">
              <span class="score-big" id="num-${cardId}" data-target="${score}">0</span>
              <span class="score-of">/10</span>
            </div>
          </div>
        </div>
        <div class="eval-verdict-row">
          <span class="verdict-badge tone-${tone}">${esc(ev.verdict || "—")}</span>
          <span class="mono-muted">${esc(ev.weak_topic || "General")}</span>
        </div>
        <div class="eval-body-row">
          <div class="row-head"><span class="mono-label">What you missed</span></div>
          <p class="row-text">${esc(ev.missing_concept)}</p>
        </div>
        <div class="eval-body-row say-row">
          <div class="row-head">
            <span class="mono-label">Say this instead</span>
            <button class="mini-action" data-copy="${esc(ev.ready_to_say_answer)}">Copy</button>
          </div>
          <p class="row-text">${esc(ev.ready_to_say_answer)}</p>
        </div>
        <div class="eval-body-row">
          <div class="row-head">
            <span class="mono-label">Likely follow-up</span>
            <button class="mini-action" data-followup="${esc(ev.follow_up_question)}">Ask this</button>
          </div>
          <p class="row-text">${esc(ev.follow_up_question)}</p>
        </div>
      </article>
    `;
  }

  function animateScoreRings() {
    requestAnimationFrame(() => {
      $$("#evalGrid circle[data-target]").forEach((c) => {
        c.style.strokeDashoffset = c.dataset.target;
      });
      $$("#evalGrid span[data-target]").forEach((el) => {
        const target = parseInt(el.dataset.target, 10);
        const start = performance.now();
        const dur = 580;
        const step = (now) => {
          const t = Math.min(1, (now - start) / dur);
          const eased = 1 - Math.pow(1 - t, 3);
          el.textContent = String(Math.round(target * eased));
          if (t < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      });
    });
  }

  function renderEvaluation() {
    const sec = $("#evalSection");
    const grid = $("#evalGrid");
    const deltaPill = $("#evalDeltaPill");

    if (!state.lastEval) {
      sec.classList.add("hidden");
      return;
    }

    sec.classList.remove("hidden");
    if (state.lastEval.base && state.lastEval.trained) {
      $("#evalSectionTitle").textContent = "Side-by-side evaluation";
      grid.className = "eval-grid";
      grid.innerHTML =
        renderEvalCard("Base model", "Qwen2.5-7B 4-bit", state.lastEval.base, {
          featured: false,
          cardId: "base",
        }) +
        renderEvalCard("El Zatoona TA", "Qwen2.5-7B + QLoRA", state.lastEval.trained, {
          featured: true,
          cardId: "trained",
        });

      const d = state.lastEval.trained.score_out_of_10 - state.lastEval.base.score_out_of_10;
      deltaPill.classList.remove("hidden");
      deltaPill.textContent =
        d < 0
          ? `Adapter delta: ${d} pts (stricter grading)`
          : d > 0
          ? `Adapter delta: +${d} pts`
          : "Adapter delta: 0 pts";
    } else {
      const isTrained = state.lastEval.mode === "trained_ta";
      $("#evalSectionTitle").textContent = "Evaluation";
      deltaPill.classList.add("hidden");
      grid.className = "eval-grid single";
      grid.innerHTML = renderEvalCard(
        isTrained ? "El Zatoona TA" : "Base model",
        isTrained ? "Qwen2.5-7B + QLoRA" : "Qwen2.5-7B 4-bit",
        state.lastEval.ev,
        { featured: isTrained, cardId: "single" }
      );
    }

    // Bind copy & follow-up actions
    grid.querySelectorAll("[data-copy]").forEach((btn) =>
      btn.addEventListener("click", () => {
        navigator.clipboard?.writeText(btn.dataset.copy).catch(() => {});
        toast("Copied recommended answer");
      })
    );
    grid.querySelectorAll("[data-followup]").forEach((btn) =>
      btn.addEventListener("click", () => {
        state.currentQ = {
          question: btn.dataset.followup,
          context: state.currentQ?.context || "",
          citations: state.currentQ?.citations || [],
          targeted_weak_topic:
            state.lastEval?.trained?.weak_topic || state.lastEval?.ev?.weak_topic || null,
          sample_weak_answer: "I'm not fully sure about that edge case yet.",
          base: {
            score_out_of_10: 7,
            verdict: "Partially Correct",
            missing_concept: "Solid attempt — add one concrete hardware or timing detail.",
            ready_to_say_answer:
              "Tie your explanation back to the exact pin, register bitmask, or equation in your code.",
            follow_up_question: "Can you point to the exact line in main.c that controls this?",
            weak_topic: "Follow-up Depth",
          },
          trained: {
            score_out_of_10: 4,
            verdict: "Needs Work",
            missing_concept:
              "Follow-up answers must go one layer deeper — name the exact hardware behavior, bitmask, or failure mode instead of repeating your first answer.",
            ready_to_say_answer:
              "State the exact register or physical circuit condition first, then explain what breaks if you change it.",
            follow_up_question: "What happens if this condition occurs immediately at power-up?",
            weak_topic: state.currentQ?.targeted_weak_topic || "Follow-up Depth",
          },
        };
        state.lastEval = null;
        $("#evalSection").classList.add("hidden");
        $("#answerInput").value = "";
        updateWordCount();
        renderCurrentQuestion();
        $("#answerInput").focus();
        toast("Loaded follow-up question");
      })
    );

    animateScoreRings();
  }

  // Smart rule-based evaluator for Local Preview mode (so "I don't know" -> 0/10,
  // strong technical answers -> 8-10/10, and vague answers show Base vs. TA contrast).
  function evaluatePreview(q, answer) {
    const clean = answer.toLowerCase().trim();
    const words = clean.split(/\s+/).filter(Boolean);
    const noAnswerPatterns = [
      /\bi\s*(do\s*n'?t|dont)\s*know\b/,
      /\bidk\b/,
      /\bno\s*idea\b/,
      /\bdunno\b/,
      /\bnot\s*sure\b/,
      /\bi\s*forgot\b/,
      /\bpass\b/,
      /\bskip\b/,
      /\bnothing\b/,
      /\bblank\b/,
      /\bclueless\b/,
      /\bno\s*clue\b/,
      /^[?.!\-\s]+$/,
    ];
    const isNoAnswer =
      noAnswerPatterns.some((re) => re.test(clean)) && words.length <= 12;
    const isTooShort = words.length < 3 && !(q.keywords || []).some((k) => clean.includes(k));

    if (isNoAnswer || isTooShort) {
      const zeroFeedback = {
        score_out_of_10: 0,
        verdict: "No Answer",
        missing_concept:
          "No technical answer was given. In an oral defense, saying you don't know (or leaving it blank) scores 0/10 — memorize the core line below and build from it.",
        ready_to_say_answer: q.trained.ready_to_say_answer,
        follow_up_question: q.trained.follow_up_question,
        weak_topic: q.trained.weak_topic,
      };
      return { base: zeroFeedback, trained: zeroFeedback, note: "preview_zero" };
    }

    const kws = q.keywords || [];
    const hits = kws.filter((k) => clean.includes(k)).length;
    if (kws.length && hits >= 3) {
      const score = hits >= 5 ? 10 : hits >= 4 ? 9 : 8;
      const strongTrained = {
        score_out_of_10: score,
        verdict: "Strong",
        missing_concept:
          score === 10
            ? "Complete answer — you hit the key mechanism, exact detail, and trade-off clearly."
            : "Solid answer covering the core concept. Mention one extra concrete detail (exact number, bit position, or failure mode) to lock in a 10.",
        ready_to_say_answer: q.trained.ready_to_say_answer,
        follow_up_question: q.trained.follow_up_question,
        weak_topic: q.trained.weak_topic,
      };
      const strongBase = {
        ...q.base,
        score_out_of_10: Math.min(10, score + 1),
        verdict: "Strong",
        missing_concept: "Very good answer! You clearly explained the main concepts.",
      };
      return { base: strongBase, trained: strongTrained, note: "preview_strong" };
    }

    // Partial / vague attempt — shows how Base tends to over-score vs. QLoRA TA
    return { base: q.base, trained: q.trained, note: "preview_partial" };
  }

  async function submitAnswer() {
    const ans = $("#answerInput").value.trim();
    if (!ans) {
      toast("Write an answer first");
      $("#answerInput").focus();
      return;
    }
    if (!state.currentQ) {
      toast("Load a question first");
      return;
    }

    $("#submitBtn").disabled = true;
    $("#submitSpinner").classList.remove("hidden");
    let phaseLabel = state.compare ? "Grading 1/2 base" : "Grading";
    let evalSecs = 0;
    $("#submitLabel").textContent = `${phaseLabel}...`;
    const evalTimer = setInterval(() => {
      evalSecs += 1;
      $("#submitLabel").textContent = `${phaseLabel}... ${evalSecs}s`;
    }, 1000);

    try {
      if (state.mode === "preview") {
        // Brief realistic beat so the transition feels crisp
        await new Promise((r) => setTimeout(r, 320));
        const res = evaluatePreview(state.currentQ, ans);
        const b = res.base;
        const t = res.trained;
        if (state.compare) {
          state.lastEval = { base: b, trained: t, mode: "trained_ta" };
          state.history.push({
            question: state.currentQ.question,
            answer: ans,
            eval: t,
            baseEval: b,
            delta: t.score_out_of_10 - b.score_out_of_10,
            citations: state.currentQ.citations,
          });
          if (t.score_out_of_10 <= 7) {
            state.weakTopics[t.weak_topic] = (state.weakTopics[t.weak_topic] || 0) + 1;
          }
        } else {
          const ev = state.useAdapter ? t : b;
          state.lastEval = { ev, mode: state.useAdapter ? "trained_ta" : "base_model" };
          state.history.push({
            question: state.currentQ.question,
            answer: ans,
            eval: ev,
            citations: state.currentQ.citations,
          });
          if (ev.score_out_of_10 <= 7) {
            state.weakTopics[ev.weak_topic] = (state.weakTopics[ev.weak_topic] || 0) + 1;
          }
        }
        if (res.note === "preview_zero") {
          toast("No technical answer given — scored 0/10");
        }
      } else {
        if (state.compare) {
          phaseLabel = "Grading 1/2 base";
          const resBase = await callBackend("/evaluate", "POST", {
            session_id: state.sessionId,
            difficulty: state.mood,
            question: state.currentQ.question,
            student_answer: ans,
            context: state.currentQ.context || "",
            use_trained_ta: false,
          });
          phaseLabel = "Grading 2/2 TA";
          const resTrained = await callBackend("/evaluate", "POST", {
            session_id: state.sessionId,
            difficulty: state.mood,
            question: state.currentQ.question,
            student_answer: ans,
            context: state.currentQ.context || "",
            use_trained_ta: true,
          });
          if (resTrained.adapter_available === false) {
            state.adapterLoaded = false;
            syncConnUI();
            toast("Adapter not loaded on server — both cards used base model");
          }
          const b = resBase.evaluation;
          const t = resTrained.evaluation;
          state.lastEval = { base: b, trained: t, mode: resTrained.mode };
          state.weakTopics = resTrained.weak_topics || state.weakTopics;
          state.history.push({
            question: state.currentQ.question,
            answer: ans,
            eval: t,
            baseEval: b,
            delta: t.score_out_of_10 - b.score_out_of_10,
            citations: state.currentQ.citations,
          });
        } else {
          const res = await callBackend("/evaluate", "POST", {
            session_id: state.sessionId,
            difficulty: state.mood,
            question: state.currentQ.question,
            student_answer: ans,
            context: state.currentQ.context || "",
            use_trained_ta: state.useAdapter,
          });
          if (state.useAdapter && res.adapter_available === false) {
            state.adapterLoaded = false;
            syncConnUI();
            toast("Adapter not loaded — graded by base model");
          }
          state.lastEval = { ev: res.evaluation, mode: res.mode };
          state.weakTopics = res.weak_topics || state.weakTopics;
          state.history.push({
            question: state.currentQ.question,
            answer: ans,
            eval: res.evaluation,
            citations: state.currentQ.citations,
          });
        }
      }

      renderEvaluation();
      renderRail();
      updateNavBadges();
      $("#evalSection").scrollIntoView({ behavior: "smooth", block: "nearest" });
    } catch (err) {
      toast(`Evaluation failed: ${err.message}`);
    } finally {
      clearInterval(evalTimer);
      $("#submitBtn").disabled = false;
      $("#submitSpinner").classList.add("hidden");
      $("#submitLabel").textContent = "Submit answer";
    }
  }

  $("#submitBtn").addEventListener("click", submitAnswer);

  // -------------------- Sparkline SVG Builder --------------------
  function buildSparklineSVG(scores, w = 240, h = 60, pad = 10, detailed = false) {
    if (!scores.length) {
      return `<line x1="${pad}" y1="${h - pad}" x2="${w - pad}" y2="${h - pad}" stroke="var(--border)" stroke-dasharray="4 4" stroke-width="1.5" />`;
    }
    const maxX = Math.max(1, scores.length - 1);
    const pts = scores.map((s, i) => {
      const x = scores.length === 1 ? w / 2 : pad + (i / maxX) * (w - pad * 2);
      const y = pad + ((10 - s) / 10) * (h - pad * 2);
      return { x, y, s, i };
    });

    const linePath = pts.map((p, idx) => `${idx === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    const areaPath =
      pts.length > 1
        ? `${linePath} L${pts[pts.length - 1].x.toFixed(1)},${h - pad} L${pts[0].x.toFixed(1)},${h - pad} Z`
        : "";

    let grid = "";
    if (detailed) {
      [0, 5, 10].forEach((val) => {
        const gy = pad + ((10 - val) / 10) * (h - pad * 2);
        grid += `<line x1="${pad}" y1="${gy}" x2="${w - pad}" y2="${gy}" stroke="var(--border)" stroke-width="1" stroke-dasharray="3 4"/>`;
        grid += `<text x="2" y="${gy + 3}" font-family="var(--mono)" font-size="9" fill="var(--ink-faint)">${val}</text>`;
      });
    }

    const dots = pts
      .map((p) => {
        const col = p.s >= 8 ? "var(--good)" : p.s >= 5 ? "var(--warn)" : "var(--bad)";
        return `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${detailed ? 5 : 3.5}" fill="var(--surface)" stroke="${col}" stroke-width="2.2"><title>Q${p.i + 1}: ${p.s}/10</title></circle>`;
      })
      .join("");

    return `
      <defs>
        <linearGradient id="sparkGrad-${detailed ? "big" : "sm"}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="var(--brand)" stop-opacity="0.24"/>
          <stop offset="100%" stop-color="var(--brand)" stop-opacity="0"/>
        </linearGradient>
      </defs>
      ${grid}
      ${areaPath ? `<path d="${areaPath}" fill="url(#sparkGrad-${detailed ? "big" : "sm"})" />` : ""}
      ${pts.length > 1 ? `<path d="${linePath}" fill="none" stroke="var(--brand)" stroke-width="${detailed ? 2.4 : 2}" stroke-linecap="round" stroke-linejoin="round" />` : ""}
      ${dots}
    `;
  }

  // -------------------- Right Telemetry Rail --------------------
  function renderRail() {
    $("#railSessionId").textContent = state.sessionId;
    $("#railAnswered").textContent = String(state.history.length);
    const weakEntries = Object.entries(state.weakTopics).sort((a, b) => b[1] - a[1]);
    $("#railWeakCount").textContent = String(weakEntries.length);

    const avg = avgScore();
    const circ = 2 * Math.PI * 26;
    const fill = $("#railRingFill");
    fill.setAttribute("stroke-dasharray", circ.toFixed(2));
    if (avg === null) {
      $("#railMeanScore").textContent = "—";
      fill.setAttribute("stroke-dashoffset", circ.toFixed(2));
      fill.setAttribute("class", "ring-fill");
      $("#sparkHint").textContent = "Waiting for answers";
    } else {
      $("#railMeanScore").textContent = avg.toFixed(1);
      fill.setAttribute("stroke-dashoffset", (circ * (1 - avg / 10)).toFixed(2));
      fill.setAttribute("class", `ring-fill ring-${toneOf(avg)}`);
      $("#sparkHint").textContent = `Last ${state.history.length} turn${state.history.length === 1 ? "" : "s"}`;
    }

    $("#railSparkline").innerHTML = buildSparklineSVG(state.history.map((h) => h.eval.score_out_of_10));

    const list = $("#railWeakList");
    if (!weakEntries.length) {
      list.innerHTML = `<p class="rail-empty">Topics scored 7/10 or lower appear here automatically.</p>`;
    } else {
      list.innerHTML = weakEntries
        .slice(0, 5)
        .map(
          ([t, c]) =>
            `<button class="rail-weak-btn" data-drill="${esc(t)}"><span>${esc(t)}</span><span class="rail-weak-count">${c}x</span></button>`
        )
        .join("");
      list.querySelectorAll("[data-drill]").forEach((btn) =>
        btn.addEventListener("click", () => {
          askNextQuestion(btn.dataset.drill);
          toast(`Focusing on ${btn.dataset.drill}`);
        })
      );
    }
  }

  // -------------------- Files Tab --------------------
  function renderFiles() {
    const syncBtn = $("#syncKaggleBtn");
    if (syncBtn) syncBtn.classList.toggle("hidden", state.mode !== "live" || !state.files.length);

    const grid = $("#filesList");
    if (!state.files.length) {
      grid.innerHTML = `<div class="empty-state">No files loaded yet. Drop code or PDF files above, or click <strong>Load TM4C123 demo</strong>.</div>`;
      return;
    }
    grid.innerHTML = state.files
      .map((f, idx) => {
        const lines = f.content.split(/\r?\n/).length;
        const preview = f.content.slice(0, 260);
        return `
          <div class="card file-card">
            <div class="file-card-top">
              <div>
                <div class="file-name">${esc(f.filename)}</div>
                <div class="file-meta">${lines} lines &middot; ${(f.content.length / 1024).toFixed(1)} KB</div>
              </div>
              <div class="file-card-actions">
                <span class="pill ${f.indexed ? "tone-good" : "pill-amber"}">${f.indexed ? "Indexed" : "Staged"}</span>
                <button class="file-remove-btn" data-remove-file="${idx}" title="Remove file" aria-label="Remove ${esc(f.filename)}">&times;</button>
              </div>
            </div>
            <pre class="file-preview">${esc(preview)}${f.content.length > 260 ? "…" : ""}</pre>
          </div>
        `;
      })
      .join("");

    grid.querySelectorAll("[data-remove-file]").forEach((btn) =>
      btn.addEventListener("click", async () => {
        const idx = parseInt(btn.dataset.removeFile, 10);
        const removed = state.files.splice(idx, 1)[0];
        if (state.mode === "live" && state.baseUrl && state.files.length) {
          await ingestCurrentFiles();
        } else {
          updateNavBadges();
          renderFiles();
        }
        toast(`Removed ${removed.filename}`);
      })
    );
  }

  async function ingestCurrentFiles() {
    if (state.mode === "live" && state.baseUrl && state.files.length) {
      try {
        const res = await callBackend("/ingest", "POST", {
          session_id: state.sessionId,
          files: state.files.map((f) => ({ filename: f.filename, content: f.content })),
          clear_existing: true,
        });
        state.files.forEach((f) => (f.indexed = true));
        toast(`Indexed ${res.total_chunks} chunks on Kaggle`);
      } catch (err) {
        state.files.forEach((f) => (f.indexed = false));
        toast(`Upload failed: ${err.message}`);
      }
    } else {
      state.files.forEach((f) => (f.indexed = true));
    }
    updateNavBadges();
    renderFiles();
  }

  async function fileToBase64(file) {
    const buf = await file.arrayBuffer();
    const bytes = new Uint8Array(buf);
    let binary = "";
    const chunk = 0x8000;
    for (let i = 0; i < bytes.length; i += chunk) {
      binary += String.fromCharCode(...bytes.subarray(i, i + chunk));
    }
    return btoa(binary);
  }

  async function handlePickedFiles(fileList) {
    const arr = Array.from(fileList || []);
    if (!arr.length) return;
    let added = 0;
    for (const file of arr) {
      let content = "";
      if (file.name.toLowerCase().endsWith(".pdf")) {
        try {
          toast(`Extracting text from ${file.name}...`);
          const b64 = await fileToBase64(file);
          const res = await fetch("/api/extract_pdf", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ data_base64: b64 }),
          });
          const data = await res.json();
          if (!res.ok) throw new Error(data.error || "PDF extraction failed");
          content = data.content;
        } catch (err) {
          toast(`${file.name}: ${err.message}`);
          continue;
        }
      } else {
        content = await file.text();
      }
      const existing = state.files.findIndex((x) => x.filename === file.name);
      const entry = { filename: file.name, content, indexed: state.mode === "preview" };
      if (existing >= 0) state.files[existing] = entry;
      else state.files.push(entry);
      added += 1;
    }
    if (added > 0) {
      await ingestCurrentFiles();
      toast(`Loaded ${added} file${added === 1 ? "" : "s"}`);
    }
  }

  $("#syncKaggleBtn").addEventListener("click", () => ingestCurrentFiles());

  // Course sample bank switcher (Files tab)
  $$("#presetPills .preset-pill").forEach((btn) =>
    btn.addEventListener("click", () => {
      state.activeCourse = btn.dataset.course;
      state.demoIdx = 0;
      $$("#presetPills .preset-pill").forEach((b) => b.classList.toggle("active", b === btn));
      const pool =
        state.activeCourse === "ALL"
          ? PREVIEW_BANK
          : PREVIEW_BANK.filter((q) => q.course === state.activeCourse);
      if (pool.length && state.mode === "preview") {
        state.currentQ = pool[0];
        state.demoIdx = 1;
        state.lastEval = null;
        state.sourceOpen = false;
        $("#evalSection").classList.add("hidden");
        $("#answerInput").value = "";
        updateWordCount();
        renderCurrentQuestion();
      }
      toast(
        state.activeCourse === "ALL"
          ? `Loaded all 5 courses (${PREVIEW_BANK.length} sample questions)`
          : `Switched sample bank to ${btn.textContent} (${pool.length} questions)`
      );
    })
  );

  const dropzone = $("#dropzone");
  $("#browseFilesBtn").addEventListener("click", () => $("#fileInput").click());
  $("#fileInput").addEventListener("change", (e) => handlePickedFiles(e.target.files));
  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    handlePickedFiles(e.dataTransfer.files);
  });

  async function loadAllCourseDocs(silent = false) {
    try {
      const res = await fetch("/api/course_files");
      const data = await res.json();
      if (Array.isArray(data.files) && data.files.length) {
        state.files = data.files.map((f) => ({
          filename: f.filename,
          content: f.content,
          indexed: state.mode === "preview",
        }));
        if (state.mode === "live" && state.baseUrl) await ingestCurrentFiles();
        updateNavBadges();
        if (state.activeTab === "files") renderFiles();
        if (!silent) toast(`Loaded all ${state.files.length} course files`);
        return;
      }
      // Fallback to single sample
      const sres = await fetch("/api/sample");
      const sdata = await sres.json();
      if (!sdata.content) return;
      state.files = [{ filename: sdata.filename, content: sdata.content, indexed: true }];
      if (state.mode === "live" && state.baseUrl) await ingestCurrentFiles();
      updateNavBadges();
      if (state.activeTab === "files") renderFiles();
      if (!silent) toast("Loaded CSE411s TM4C123 demo project");
    } catch {
      // Fallback silently if opened directly
    }
  }
  $("#loadSampleBtn").addEventListener("click", () => loadAllCourseDocs(false));

  // -------------------- Progress Tab --------------------
  function renderProgress() {
    $("#kpiAnswered").textContent = String(state.history.length);
    const avg = avgScore();
    $("#kpiMean").textContent = avg !== null ? `${avg.toFixed(1)}/10` : "—";
    const d = avgDelta();
    $("#kpiDelta").textContent = d !== null ? `${d >= 0 ? "+" : ""}${d.toFixed(1)}` : "—";
    const weakEntries = Object.entries(state.weakTopics).sort((a, b) => b[1] - a[1]);
    $("#kpiWeak").textContent = String(weakEntries.length);

    $("#bigChartWrap").innerHTML = state.history.length
      ? `<svg viewBox="0 0 460 155" style="width:100%;height:155px;">${buildSparklineSVG(
          state.history.map((h) => h.eval.score_out_of_10),
          460,
          155,
          24,
          true
        )}</svg>`
      : `<div class="empty-state">Answer questions in Practice to plot your score trajectory.</div>`;

    const weakWrap = $("#progressWeakWrap");
    if (!weakEntries.length) {
      weakWrap.innerHTML = `<div class="empty-state">No weak topics flagged yet.</div>`;
    } else {
      const maxC = weakEntries[0][1];
      weakWrap.innerHTML = weakEntries
        .map(
          ([t, c]) => `
            <button class="weak-bar-btn" data-drill="${esc(t)}">
              <div class="weak-bar-top"><span>${esc(t)}</span><span class="mono-muted">${c}x</span></div>
              <div class="bar-track"><div class="bar-fill" style="width:${Math.max(14, (c / maxC) * 100)}%"></div></div>
            </button>`
        )
        .join("");
      weakWrap.querySelectorAll("[data-drill]").forEach((btn) =>
        btn.addEventListener("click", () => {
          switchTab("practice");
          askNextQuestion(btn.dataset.drill);
        })
      );
    }

    renderTranscript();
  }

  function renderTranscript() {
    const filter = state.transcriptFilter;
    const rows = state.history
      .map((h, origIdx) => ({ h, turnNum: origIdx + 1 }))
      .filter(({ h }) => {
        const s = h.eval.score_out_of_10;
        if (filter === "bad") return s <= 4;
        if (filter === "warn") return s >= 5 && s <= 7;
        if (filter === "good") return s >= 8;
        return true;
      });

    const wrap = $("#transcriptList");
    if (!rows.length) {
      wrap.innerHTML = `<div class="empty-state">${state.history.length ? "No entries match this filter." : "Your practiced questions appear here."}</div>`;
      return;
    }

    wrap.innerHTML = rows
      .map(({ h, turnNum }) => {
        const s = h.eval.score_out_of_10;
        return `
          <div class="transcript-item">
            <button class="transcript-trigger" type="button">
              <span class="q-num">Q${String(turnNum).padStart(2, "0")}</span>
              <span class="transcript-q">${esc(h.question)}</span>
              <span class="verdict-badge tone-${toneOf(s)}">${s}/10 &middot; ${esc(h.eval.verdict)}</span>
            </button>
            <div class="transcript-detail">
              <div class="td-box"><div class="mono-label" style="margin-bottom:4px;">Your answer</div>${esc(h.answer)}</div>
              <div class="td-box"><div class="mono-label" style="margin-bottom:4px;">Missed</div>${esc(h.eval.missing_concept)}</div>
              <div class="td-box"><div class="mono-label" style="margin-bottom:4px;">Say instead</div>${esc(h.eval.ready_to_say_answer)}</div>
            </div>
          </div>
        `;
      })
      .join("");

    wrap.querySelectorAll(".transcript-trigger").forEach((btn) =>
      btn.addEventListener("click", () => btn.parentElement.classList.toggle("open"))
    );
  }

  $$("#transcriptFilters .filter-pill").forEach((p) =>
    p.addEventListener("click", () => {
      state.transcriptFilter = p.dataset.filter;
      $$("#transcriptFilters .filter-pill").forEach((x) => x.classList.toggle("active", x === p));
      renderTranscript();
    })
  );

  $("#resetSessionBtn").addEventListener("click", async () => {
    if (state.mode === "live" && state.baseUrl) {
      try {
        await callBackend("/reset", "POST", { session_id: state.sessionId });
      } catch {}
    }
    state.history = [];
    state.weakTopics = {};
    state.lastEval = null;
    state.sourceOpen = false;
    state.demoIdx = 1;
    state.currentQ = PREVIEW_BANK[0];
    $("#topicInput").value = "";
    $("#answerInput").value = "";
    updateWordCount();
    $("#evalSection").classList.add("hidden");
    renderCurrentQuestion();
    renderRail();
    renderProgress();
    renderCheatSheet();
    updateNavBadges();
    toast("Session reset");
  });

  // -------------------- Cheat Sheet Tab --------------------
  function buildMarkdownSheet() {
    const avg = avgScore();
    const weakEntries = Object.entries(state.weakTopics).sort((a, b) => b[1] - a[1]);
    const lines = [
      "# El Zatoona — Oral Defense Review Sheet",
      "",
      `- Session: ${state.sessionId}`,
      `- Questions practiced: ${state.history.length}`,
      `- Mean score: ${avg !== null ? avg.toFixed(1) : "—"} / 10`,
      `- Weak spots: ${weakEntries.length ? weakEntries.map(([k, v]) => `${k} (${v}x)`).join(", ") : "None"}`,
      "",
    ];
    state.history.forEach((h, i) => {
      const ev = h.eval;
      lines.push(
        `## Q${i + 1}. ${h.question}`,
        `- Score: ${ev.score_out_of_10}/10 (${ev.verdict})`,
        `- Topic: ${ev.weak_topic}`,
        `- Your answer: ${h.answer}`,
        `- What you missed: ${ev.missing_concept}`,
        `- Say this out loud: ${ev.ready_to_say_answer}`,
        ""
      );
    });
    return lines.join("\n");
  }

  function renderCheatSheet() {
    const paper = $("#cheatSheetPaper");
    if (!state.history.length) {
      paper.innerHTML = `
        <div class="handout-kicker">El Zatoona &middot; Session ${esc(state.sessionId)}</div>
        <h2 class="handout-title">Oral Defense Cheat Sheet</h2>
        <div class="empty-state">Practice at least one question and submit an answer to generate your printable cheat sheet here.</div>
      `;
      return;
    }

    const avg = avgScore();
    const weakEntries = Object.entries(state.weakTopics).sort((a, b) => b[1] - a[1]);
    const itemsHtml = state.history
      .map((h, i) => {
        const ev = h.eval;
        const s = ev.score_out_of_10;
        return `
          <div class="handout-item">
            <div class="handout-item-head">
              <div class="handout-q">Q${i + 1}. ${esc(h.question)}</div>
              <span class="verdict-badge tone-${toneOf(s)}">${s}/10 &middot; ${esc(ev.verdict)}</span>
            </div>
            <p class="handout-row"><b>Topic</b>${esc(ev.weak_topic)}</p>
            <p class="handout-row"><b>Your answer</b>${esc(h.answer)}</p>
            <p class="handout-row"><b>Missed</b>${esc(ev.missing_concept)}</p>
            <p class="handout-row"><b>Say instead</b>${esc(ev.ready_to_say_answer)}</p>
          </div>
        `;
      })
      .join("");

    paper.innerHTML = `
      <div class="handout-kicker">El Zatoona &middot; Session ${esc(state.sessionId)}</div>
      <h2 class="handout-title">Oral Defense Cheat Sheet</h2>
      <div class="handout-meta">
        <span>PRACTICED: ${state.history.length}</span>
        <span>MEAN SCORE: ${avg.toFixed(1)} / 10</span>
        <span>WEAK SPOTS: ${weakEntries.length ? esc(weakEntries.map(([k, v]) => `${k} (${v}x)`).join(", ")) : "None"}</span>
      </div>
      ${itemsHtml}
    `;
  }

  $("#printSheetBtn").addEventListener("click", () => window.print());
  $("#downloadMdBtn").addEventListener("click", () => {
    const blob = new Blob([buildMarkdownSheet()], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `el_zatoona_${state.sessionId}.md`;
    a.click();
    URL.revokeObjectURL(url);
    toast("Downloaded cheat sheet (.md)");
  });

  // -------------------- Keyboard Shortcuts --------------------
  document.addEventListener("keydown", (e) => {
    const tag = (e.target && e.target.tagName) || "";
    const typing = tag === "INPUT" || tag === "TEXTAREA";

    if (e.key === "Escape") {
      closeModal();
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter" && state.activeTab === "practice") {
      e.preventDefault();
      submitAnswer();
      return;
    }
    if (typing || e.ctrlKey || e.metaKey || e.altKey) return;

    if (e.key === "1") switchTab("practice");
    else if (e.key === "2") switchTab("files");
    else if (e.key === "3") switchTab("progress");
    else if (e.key === "4") switchTab("sheet");
    else if ((e.key === "n" || e.key === "N") && state.activeTab === "practice") {
      e.preventDefault();
      askNextQuestion();
    }
  });

  // -------------------- Boot --------------------
  state.currentQ = PREVIEW_BANK[0];
  state.demoIdx = 1;
  syncConnUI();
  renderCurrentQuestion();
  renderRail();
  renderCheatSheet();
  loadAllCourseDocs(true);
  requestAnimationFrame(updateTabIndicator);
  setTimeout(updateTabIndicator, 150);
})();
