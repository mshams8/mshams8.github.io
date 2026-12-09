"""Author-owned descriptions. Keys resolve against the audited publication and video catalogues."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Program:
    title: str
    question: str
    challenge: str
    method: str
    result: str
    evidence: tuple
    software: str
    direction: str
    collaborate: str
    chapter: int
    experiment: int
    film: str
    topics: tuple

PROGRAMS = {
    "power-systems-for-ai": Program(
        "Power systems for AI", "What happens at the grid connection when a computing campus changes operating mode?",
        "A server can stay online through a voltage dip while its UPS rapidly reduces grid demand. A utility sees the combined response of rectifiers, batteries, cooling and controls.",
        "Draw the power paths in each mode. Compare connection-point MW, MVAr and voltage across a common disturbance and include battery recharge after voltage recovers.",
        "The three-mode UPS study examines simulated converter behaviour under current and storage constraints. The frequency-response study examines coordination between computing demand and storage.",
        ("centralized-ups-control", "data-centre-frequency-response", "cigre-2026-large-loads"),
        "Use the editable dip and recovery calculation to distinguish cooling demand from UPS input. Its inputs are illustrative.",
        "Which site measurements distinguish load transfer from a complete interruption, and how well does a fitted model predict a second event?",
        "Field-record interpretation, anonymized test protocols and comparisons of campus controls.",
        3, 3, "kATOO9KGCEo", ("voltage-ride-through", "ups-grid-stability", "commissioning")),
    "ai-for-power-systems": Program(
        "AI for power systems", "When can an automated screen help an engineer decide which cases need detailed study?",
        "A model can achieve high average accuracy while missing a rare insecure case near an operating limit. Inputs shift as topology, weather and resources change.",
        "Keep training and evaluation scenarios distinct. Check missed violations, physical feasibility and performance near the decision boundary. Route marginal cases to an engineering study.",
        "DSA-SafetyBench examines safety-relevant classification errors. The LVRT screening paper investigates a surrogate against the detailed simulator used to generate its targets.",
        ("dsa-safetybench", "lvrt-margin-screening", "grid-mind"),
        "The Grid-Mind publication page identifies its preprint status and links to the project. The held-out dip exercise illustrates the distinction between fitting and prediction.",
        "How can a screen identify unfamiliar inputs early enough for a reviewer to use a higher-fidelity study?",
        "Comparisons on documented study cases, evaluation design and engineer-supervised decision support.",
        8, 19, "7Iptuisx2Zc", ("perc-models", "commissioning", "grid-planning")),
    "hydrogen-integrated-energy": Program(
        "Hydrogen and integrated energy systems", "When does a flexible electrolyzer reduce grid demand without missing its production commitment?",
        "Electrical headroom, converter behaviour, hydrogen storage and delivery obligations constrain different timescales. A site can meet its MW target and still miss a delivery window.",
        "Track grid imports, electrolyzer loading, hydrogen inventory and battery state of charge against the same schedule. Then study converter interactions at operating points that dispatch actually visits.",
        "The hydrogen-hubs paper examines grid integration at large scale. The co-location and impedance studies examine shared electrical infrastructure and interactions with large converter loads.",
        ("cigre-hydrogen-hubs", "co-located-ai-hydrogen-storage", "hydrogen-ai-impedance"),
        "Use the editable dispatch and recovery exercise to track stored energy. To analyze hydrogen delivery, add an explicit inventory and a production obligation.",
        "Which inventory and interconnection limits constrain a facility first under repeated calls for flexibility?",
        "Joint electricity and hydrogen planning, equipment tests and dispatch studies with explicit recovery obligations.",
        7, 7, "T0ImsvfRydY", ("grid-side-storage", "connection-economics", "grid-planning")),
    "modelling-simulation": Program(
        "Advanced power-system modelling and simulation", "Which model can answer a connection question at the relevant time and location?",
        "A steady-state network limit, a control interaction and a transient protection operation require different evidence. The starting operating point can change the conclusion.",
        "Match network topology, pre-event P and Q, voltage bases, disturbances and measurement windows. Compare the same observable and record unresolved differences.",
        "Published work includes radial AC power-flow certification, meshed distribution analysis and load-modulation studies. These answer distinct questions about feasibility, network representation and dynamic response.",
        ("radial-power-flow-certification", "meshed-distribution-power-flow", "load-modulation-resonance"),
        "Editable reconnection and held-out-event calculations expose their assumptions. The shaft-response calculation illustrates sensitivity to forcing frequency and damping.",
        "Which modelling detail changes the engineering recommendation, and which measurements can resolve disagreement?",
        "Benchmark design, independent reproduction, and interpretation of field and simulated responses.",
        8, 8, "FufHCR011O4", ("perc-models", "oscillations", "commissioning")),
}

@dataclass(frozen=True)
class Topic:
    title: str
    summary: str
    question: str
    action: str
    limit: str
    chapter: int
    experiment: int
    paper: str
    film: str
    program: str
    related: str

TOPICS = {
    "voltage-ride-through": Topic("Data center voltage ride-through",
        "Follow the power path from a voltage dip to the measured campus demand.",
        "If the servers remain available, how much demand did the grid retain?",
        "Put voltage, UPS AC input, cooling and connection-point MW on a common time axis. Mark the onset of the dip, transfer, restoration and recharge. Compare the minimum import and the recovery ramp with the applicable criteria.",
        "An IT equipment tolerance curve describes the equipment terminal. Transformer voltage drops, converter current limits and protection logic can produce a different response at the grid connection.",
        3,3,"centralized-ups-control","kATOO9KGCEo","power-systems-for-ai","ups-grid-stability"),
    "oscillations": Topic("Data center load oscillations and generator shafts",
        "Separate the periodic MW forcing from amplification by a grid or shaft mode.",
        "Does a spectral peak indicate a repeated workload, a weakly damped mode or both?",
        "Compare frequency, phase and amplitude across electrical locations. Inspect the recorder’s sampling and filter response. To assess shaft exposure, compare the forcing with torsional modes and examine a suitable coupled model.",
        "A PMU reporting rate alone does not establish measurement bandwidth. A coincident spectral peak alone cannot identify the source or establish shaft damage.",
        4,15,"load-modulation-resonance","-LXX-BA4Mg0","modelling-simulation","grid-side-storage"),
    "ups-grid-stability": Topic("UPS controls and grid stability",
        "Distinguish continuity at the server from active and reactive power at the connection point.",
        "What changes if many rectifiers transfer to battery and return together?",
        "Draw the normal supply, battery supply and recharge paths. Check rectifier input current at the depressed voltage, load retained during the dip and the coincidence of the return ramps.",
        "Battery nameplate energy does not determine the permitted grid response. Reserve obligations, active controls and instantaneous current limits all matter.",
        3,17,"centralized-ups-control","TAWakKkTgx0","power-systems-for-ai","voltage-ride-through"),
    "perc-models": Topic("PERC1, PERC2 and data center load models",
        "Choose an aggregate load representation and a validation test that fit the study.",
        "Which features of a voltage disturbance must the model reproduce?",
        "Represent site branches separately when their equipment behaves differently. For PERC1, examine filtered voltage, the fraction ceasing, delays and reconnection. In PowerWorld’s PERC2, voltage and time zones can select different return behaviour, and an optional total current limit constrains combined active and reactive current. Choose these features when site evidence supports their settings. Benchmark the aggregate response against measured data or an independently supported detailed model.",
        "A fit to one dip does not validate a second dip or reveal internal controls. An EMT study can represent fast converter behaviour only to the extent its control and protection models support it.",
        8,19,"lvrt-margin-screening","FufHCR011O4","modelling-simulation","commissioning"),
    "grid-side-storage": Topic("Battery storage, STATCOMs and load mitigation",
        "Match each mitigation to its active-power, reactive-current or energy requirement.",
        "Does the limiting event require MW for seconds or MVAr during a voltage dip?",
        "For active-power support integrate the requested MW over time, check reserved state of charge and include recovery. For a STATCOM, examine available reactive current at the disturbed voltage and the network’s voltage sensitivity. Verify converter current sharing when both services are requested.",
        "A conventional STATCOM does not supply sustained active energy. A battery converter can also reach its current limit before the stored energy is exhausted.",
        6,6,"data-centre-frequency-response","4EMBF0CClxI","power-systems-for-ai","oscillations"),
    "connection-requirements": Topic("Large-load connection requirements",
        "Turn a local performance provision into a measurable test at the connection point.",
        "Which entity sets the criterion for this connection, and which version applies?",
        "Record the jurisdiction, connection route, provision, effective date and operating modes covered. Specify the observable, the tolerance and the study or measurement used to demonstrate it.",
        "A proposal, a research threshold and an effective contractual condition carry different authority. Recheck the current primary document before applying an example.",
        5,18,"cigre-2026-large-loads","t6JOV_ugyxE","power-systems-for-ai","commissioning"),
    "commissioning": Topic("Data center commissioning and model validation",
        "Define the acceptance evidence before the site is energized.",
        "Can a third party reproduce the decision from the measured channels and settings?",
        "Record the as-built topology, time reference, settings and test envelope. Align grid voltage, P and Q with the equipment event log. Fit on one record and evaluate predictions on a second record before accepting a parameter set.",
        "A site commissioning test samples only permitted operating conditions. Record any performance that still depends on simulation and reopen the check after material changes.",
        9,19,"staged-data-centre-assessment","QnW8Phwrq_8","modelling-simulation","perc-models"),
    "connection-economics": Topic("Data center connection economics and cost recovery",
        "Connect a capacity reservation to incremental investment, timing and payment obligations.",
        "Who pays if a reserved site opens late, and what cost remains exposed?",
        "Separate works dedicated to the customer from common network or resource investments. Compare forecast use with the minimum billing demand, security and exit terms in the applicable agreement.",
        "Annual purchased energy in MWh does not reserve firm delivery capacity in MW. A tariff example is jurisdiction-specific, and a forecast saving requires a defensible counterfactual.",
        11,11,"large-load-governance","QWiNZH35qE0","hydrogen-integrated-energy","grid-planning"),
    "grid-planning": Topic("Data center demand growth and grid planning",
        "Test when a connection can use available capacity and when it needs additional resources or network works.",
        "Which element limits service first as background demand and the campus grow?",
        "Build a year-by-year ledger of coincident MW and usable network headroom. Check the limiting contingency and the lead time for reinforcements. Compare firm, phased and conditional offers using enforceable relief.",
        "A national energy forecast cannot establish local headroom. A flexible offer supports a deferral only if performance, duration and availability match the binding hours.",
        10,12,"large-load-governance","t6JOV_ugyxE","modelling-simulation","connection-economics"),
}


# Original, explicitly illustrative cases. Field observations are linked separately.
CHECKS = {
    "voltage-ride-through": "A campus draws 80 MW through UPS rectifiers and 20 MW for cooling. If the rectifiers reduce grid input to 40 MW and cooling stays at 20 MW, the meter falls from 100 to 60 MW. Identifying the lost 40 MW requires a UPS input measurement or a documented operating state.",
    "oscillations": "At 30 reports per second, a 23 Hz variation in the reported quantity can appear at 7 Hz because the sampled sinusoid folds around 15 Hz. The instrument filter also changes amplitude. Compare with a higher-bandwidth recorder before attributing a 7 Hz peak to a physical mode.",
    "ups-grid-stability": "Ten UPS blocks each restoring 2 MW over one second can produce a 20 MW change in that second when the ramps coincide. Starting the ramps at different times changes the aggregate peak rate. Retest the staggered sequence for repeated disturbances and equipment limits.",
    "perc-models": "Fit a cessation fraction and return delay to a moderate dip. Freeze the settings and apply a deeper held-out dip. If measured reconnection becomes much slower only for the deeper dip, test whether a separate voltage zone explains it. A second fitted curve alone provides no independent check.",
    "grid-side-storage": "A battery delivering 5 MW for 10 minutes supplies 0.83 MWh before losses. Converter current capability, usable charge and the allowed recharge window determine whether that response is feasible. Reactive-current delivery requires its own voltage and current check.",
    "connection-requirements": "For a return-time criterion, identify when the clock starts, what counts as restored demand and where MW is measured. Two reviewers using different start triggers can reach different conclusions from the same record.",
    "commissioning": "A 100 ms reporting interval cannot establish a 20 ms detection delay. Document the fastest required timing measurement and use a suitably synchronized recording channel before scheduling the test.",
    "connection-economics": "Assume an agreement bills at least 75 MW in a month and the customer uses 50 MW. The billing demand still includes 25 MW above actual use. That floor changes customer payments. Whether those payments cover the committed investment requires the tariff, contract term and cost record.",
    "grid-planning": "With 105 MW of deliverable capacity and 70 MW of coincident background load, a 40 MW request initially needs 5 MW of dependable relief. If background demand rises by 10 MW next year, the relief grows to 15 MW with capacity unchanged. A one-year operating offer cannot secure a four-year deferral.",
}
