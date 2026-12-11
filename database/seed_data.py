"""Seed data for NewsSphere: 32 realistic articles and a demo user account."""
import json
from datetime import datetime, timedelta, timezone
import bcrypt
from database.db import get_db, init_db
from database.models import (
    User,
    UserPreference,
    Article,
    UserActivity,
    Bookmark,
    FollowedTopic,
    Notification,
)

CATEGORIES = [
    "India & Current Affairs",
    "World News",
    "Technology",
    "Artificial Intelligence",
    "Science",
    "Business",
    "Finance",
    "Sports",
    "Politics",
    "Entertainment",
    "Health",
    "Education",
    "Startups",
]

SAMPLE_ARTICLES = [
    {
        "title": "Next-Gen Multimodal AI Models Redefine Real-Time Code & Video Understanding",
        "description": "Leading AI labs unveil compact multimodal architectures capable of reasoning across audio, video, and code with sub-second latency.",
        "content": (
            "Artificial intelligence research has reached a new inflection point as compact multimodal models demonstrate "
            "human-level comprehension across simultaneous video, audio, and text streams. Unlike earlier monolithic systems, "
            "these architectures use sparse mixture-of-experts routing to keep inference costs low while maintaining high accuracy.\n\n"
            "Enterprise engineering teams are already integrating these capabilities into automated debugging pipelines, "
            "interactive tutoring systems, and real-time accessibility tools. Benchmarks show a 38% improvement in long-context "
            "reasoning tasks compared to previous-generation models, signaling a shift toward ubiquitous edge-ready AI."
        ),
        "image_url": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800&q=80",
        "source": "TechCrunch",
        "category": "Artificial Intelligence",
        "days_ago": 0,
        "reading_time": 4,
        "popularity_score": 0.95,
    },
    {
        "title": "Open-Weight Reasoning Models Spark Wave of Local Developer Tools",
        "description": "Developers are building privacy-first coding assistants and autonomous research agents powered by open-weight models.",
        "content": (
            "A surge in high-performing open-weight reasoning models has empowered independent developers and startups to run "
            "sophisticated AI workflows entirely on local workstations. With quantized 8-bit weights fitting comfortably on consumer GPUs, "
            "teams no longer need to send proprietary codebases to external cloud endpoints.\n\n"
            "Community benchmarks highlight strong performance in unit-test generation, SQL optimization, and static security analysis. "
            "Analysts expect local-first AI tooling to become standard in regulated industries such as healthcare and finance."
        ),
        "image_url": "https://images.unsplash.com/photo-1555949963-aa79dcee981c?w=800&q=80",
        "source": "The Verge",
        "category": "Artificial Intelligence",
        "days_ago": 1,
        "reading_time": 5,
        "popularity_score": 0.89,
    },
    {
        "title": "Quantum Error Correction Milestone Brings Fault-Tolerant Computing Closer",
        "description": "Researchers demonstrate logical qubits with error rates below the physical threshold for the first time at scale.",
        "content": (
            "Physicists have achieved a landmark breakthrough in quantum error correction, showing that adding more physical qubits "
            "to a surface code exponentially suppresses logical error rates. The experiment sustained coherence across thousands of "
            "gate operations, clearing a hurdle that has challenged the field for two decades.\n\n"
            "While commercial fault-tolerant quantum computers remain several years away, pharmaceutical and materials science "
            "firms are accelerating their quantum-ready algorithm development."
        ),
        "image_url": "https://images.unsplash.com/photo-1635070041078-e363dbe005cb?w=800&q=80",
        "source": "MIT Technology Review",
        "category": "Technology",
        "days_ago": 1,
        "reading_time": 6,
        "popularity_score": 0.91,
    },
    {
        "title": "Solid-State EV Batteries Enter Pilot Production With 600-Mile Range",
        "description": "Automakers begin testing silicon-anode solid-state packs that charge from 10% to 80% in under 12 minutes.",
        "content": (
            "Electric vehicle manufacturers have begun pilot-line production of solid-state battery cells promising 600 miles of "
            "real-world driving range and dramatic reductions in charging time. By replacing flammable liquid electrolytes with a "
            "ceramic separator, the cells also improve thermal safety.\n\n"
            "Industry observers note that scaling manufacturing yields will be the decisive factor in bringing costs down to "
            "mass-market parity by late 2027."
        ),
        "image_url": "https://images.unsplash.com/photo-1593941707882-a5bba14938c7?w=800&q=80",
        "source": "Wired",
        "category": "Technology",
        "days_ago": 2,
        "reading_time": 4,
        "popularity_score": 0.86,
    },
    {
        "title": "Zero-Trust Cybersecurity Frameworks Become Mandatory for Cloud Infrastructure",
        "description": "New enterprise compliance standards require continuous identity verification and micro-segmented workloads.",
        "content": (
            "Asransomware and supply-chain attacks grow more automated, global regulators and cloud providers are tightening "
            "security baselines. Zero-trust architecture—where every API call and lateral network request is authenticated and "
            "encrypted—has moved from best practice to compliance requirement.\n\n"
            "Security leaders recommend adopting hardware-backed passkeys and automated secrets rotation to close the most "
            "common intrusion vectors."
        ),
        "image_url": "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=800&q=80",
        "source": "Ars Technica",
        "category": "Technology",
        "days_ago": 3,
        "reading_time": 5,
        "popularity_score": 0.82,
    },
    {
        "title": "James Webb Telescope Detects Complex Organic Molecules in Distant Exoplanet",
        "description": "Spectroscopic observations reveal carbon-bearing compounds in the atmosphere of a temperate sub-Neptune world.",
        "content": (
            "Astronomers using the James Webb Space Telescope have identified methane, carbon dioxide, and hints of dimethyl "
            "sulfide in the atmosphere of an exoplanet orbiting a cool red dwarf star 120 light-years away.\n\n"
            "Scientists caution that abiotic geological processes must be ruled out before drawing biological conclusions, "
            "but the precision of the infrared spectrum marks a triumph for exoplanet atmospheric science."
        ),
        "image_url": "https://images.unsplash.com/photo-1462331940025-496dfbfc7564?w=800&q=80",
        "source": "Nature News",
        "category": "Science",
        "days_ago": 0,
        "reading_time": 5,
        "popularity_score": 0.93,
    },
    {
        "title": "SpaceX Starship Completes Full Orbital Flight and Booster Catch",
        "description": "The reusable heavy-lift rocket demonstrated precision orbital insertion and a controlled tower catch.",
        "content": (
            "SpaceX's Starship vehicle has completed a full orbital test flight, culminating in a pinpoint booster catch by "
            "the launch tower's mechanical arms. Engineers validated upgraded heat-shield tiles during atmospheric reentry.\n\n"
            "The milestone clears a major technical gate for upcoming lunar lander missions and high-capacity satellite deployments."
        ),
        "image_url": "https://images.unsplash.com/photo-1516849841032-87cbac4d88f7?w=800&q=80",
        "source": "Space.com",
        "category": "Science",
        "days_ago": 2,
        "reading_time": 4,
        "popularity_score": 0.94,
    },
    {
        "title": "CRISPR Gene Therapy Shows Durable Remission in Rare Blood Disorder Trial",
        "description": "Two-year follow-up data confirms sustained hemoglobin production in 94% of participating patients.",
        "content": (
            "Long-term clinical trial results for a single-dose CRISPR-Cas9 gene-editing therapy show durable remission in patients "
            "with severe sickle cell disease and beta-thalassemia. Participants remained free of painful vaso-occlusive crises "
            "throughout the 24-month observation window.\n\n"
            "Hospitals are now expanding specialized cellular therapy centers to make the treatment more accessible."
        ),
        "image_url": "https://images.unsplash.com/photo-1532187863486-abf9dbad1b69?w=800&q=80",
        "source": "ScienceDaily",
        "category": "Science",
        "days_ago": 4,
        "reading_time": 5,
        "popularity_score": 0.84,
    },
    {
        "title": "Global Chipmakers Announce $40B Fab Expansion Across Asia and Europe",
        "description": "Semiconductor giants accelerate 2nm foundry capacity to meet surging AI accelerator demand.",
        "content": (
            "Major semiconductor foundries have unveiled a coordinated $40 billion capital expenditure plan to expand 2-nanometer "
            "and advanced packaging facilities. The investments aim to alleviate bottlenecks in high-bandwidth memory and AI server "
            "chips that have constrained cloud providers.\n\n"
            "Supply-chain analysts project that new capacity will begin coming online in late 2027."
        ),
        "image_url": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&q=80",
        "source": "Bloomberg",
        "category": "Business",
        "days_ago": 1,
        "reading_time": 4,
        "popularity_score": 0.88,
    },
    {
        "title": "Remote-First Enterprises Adopt 4-Day Deep-Work Sprints to Boost Output",
        "description": "A multi-company study finds structured asynchronous workweeks reduce burnout while lifting code and product velocity.",
        "content": (
            "A six-month study across 45 technology and consulting firms found that replacing ad-hoc meetings with structured "
            "four-day deep-work sprints improved employee retention by 22% and raised project delivery predictability.\n\n"
            "Executives emphasized that clear written documentation and automated status dashboards are essential for making "
            "asynchronous collaboration succeed."
        ),
        "image_url": "https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=800&q=80",
        "source": "Harvard Business Review",
        "category": "Business",
        "days_ago": 3,
        "reading_time": 6,
        "popularity_score": 0.79,
    },
    {
        "title": "Retail Giants Deploy AI Demand Forecasting to Cut Supply Chain Waste by 30%",
        "description": "Real-time inventory models dynamically adjust regional stock levels ahead of seasonal demand spikes.",
        "content": (
            "Leading retail chains are overhauling legacy ERP systems with machine learning demand-forecasting engines that "
            "ingest weather, local events, and social trends. Early adopters report a 30% reduction in perishable waste and "
            "fewer stockouts during peak shopping weekends."
        ),
        "image_url": "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800&q=80",
        "source": "Reuters",
        "category": "Business",
        "days_ago": 5,
        "reading_time": 3,
        "popularity_score": 0.74,
    },
    {
        "title": "Central Banks Signal Gradual Rate Normalization Amid Cooling Inflation",
        "description": "Bond yields stabilize as policymakers emphasize data-dependent monetary easing over the next two quarters.",
        "content": (
            "Global equity markets rallied after central bank governors indicated that core inflation has moved sustainably "
            "closer to target ranges. Fixed-income strategists expect a measured pace of rate adjustments, supporting corporate "
            "borrowing and infrastructure investment."
        ),
        "image_url": "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=800&q=80",
        "source": "Financial Times",
        "category": "Finance",
        "days_ago": 0,
        "reading_time": 4,
        "popularity_score": 0.90,
    },
    {
        "title": "Index ETFs Cross Record $15 Trillion in Assets as Retail Investing Matures",
        "description": "Low-cost passive funds continue to attract steady inflows from younger investors building long-term portfolios.",
        "content": (
            "Exchange-traded funds tracking broad equity and bond indices have surpassed $15 trillion in global assets under "
            "management. Financial planners attribute the trend to zero-commission brokerages, automated fractional-share "
            "investing, and heightened awareness of fee drag."
        ),
        "image_url": "https://images.unsplash.com/photo-1590283603385-17ffb3a7f29f?w=800&q=80",
        "source": "Wall Street Journal",
        "category": "Finance",
        "days_ago": 2,
        "reading_time": 5,
        "popularity_score": 0.83,
    },
    {
        "title": "India's UPI Crosses 16 Billion Monthly Transactions With Cross-Border Expansion",
        "description": "Instant digital payments expand to seven additional countries, simplifying remittances and merchant settlements.",
        "content": (
            "India's Unified Payments Interface (UPI) has set a new monthly volume record, processing over 16 billion real-time "
            "transactions. Newly inked bilateral agreements allow travelers and small businesses to settle cross-border payments "
            "instantly using QR codes."
        ),
        "image_url": "https://images.unsplash.com/photo-1556742502-ec7c0e9f34b1?w=800&q=80",
        "source": "Economic Times",
        "category": "Finance",
        "days_ago": 1,
        "reading_time": 4,
        "popularity_score": 0.87,
    },
    {
        "title": "India Clinches Thrilling Last-Over Victory in Test Series Decider",
        "description": "A disciplined bowling spell and calm lower-order batting sealed a memorable win at the final session.",
        "content": (
            "In a dramatic finish that went down to the final over, India's pace attack defended a modest target to clinch the "
            "Test series 3-2. The captain praised the team's resilience under pressure and highlighted the emergence of young "
            "all-rounders who delivered with both bat and ball."
        ),
        "image_url": "https://images.unsplash.com/photo-1531415074968-036ba1b575da?w=800&q=80",
        "source": "ESPNcricinfo",
        "category": "Sports",
        "days_ago": 0,
        "reading_time": 3,
        "popularity_score": 0.92,
    },
    {
        "title": "Champions League Quarterfinals Deliver High-Scoring Tactical Thrillers",
        "description": "High-pressing formations and late substitutions turned two tightly contested ties into classic European nights.",
        "content": (
            "Football fans witnessed an unforgettable week of Champions League action as underdogs pushed title favorites to "
            "extra time. Analysts pointed to aggressive counter-pressing and inverted fullbacks as the defining tactical trends "
            "of this year's knockout stage."
        ),
        "image_url": "https://images.unsplash.com/photo-1574629810360-7efbbe195018?w=800&q=80",
        "source": "BBC Sport",
        "category": "Sports",
        "days_ago": 2,
        "reading_time": 4,
        "popularity_score": 0.85,
    },
    {
        "title": "Wearable Biomechanics Sensors Transform Olympic Track & Field Training",
        "description": "Coaches use real-time stride and force-plate telemetry to fine-tune sprint mechanics and prevent injuries.",
        "content": (
            "Elite track and field programs are integrating ultra-lightweight inertial sensors into training regimens, capturing "
            "millisecond-level ground contact time and symmetry metrics. Sports scientists say the data helps athletes peak "
            "safely ahead of major championships."
        ),
        "image_url": "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?w=800&q=80",
        "source": "The Athletic",
        "category": "Sports",
        "days_ago": 4,
        "reading_time": 4,
        "popularity_score": 0.76,
    },
    {
        "title": "Global AI Governance Summit Agrees on Watermarking & Safety Testing Standards",
        "description": "Thirty nations endorse voluntary pre-deployment safety evaluations for frontier AI systems.",
        "content": (
            "Policymakers from 30 countries concluded the AI Governance Summit with a joint framework establishing shared "
            "red-teaming protocols and provenance watermarking for synthetic media. The agreement aims to harmonize cross-border "
            "compliance for software developers."
        ),
        "image_url": "https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?w=800&q=80",
        "source": "Associated Press",
        "category": "Politics",
        "days_ago": 1,
        "reading_time": 5,
        "popularity_score": 0.81,
    },
    {
        "title": "Clean Energy Grid Modernization Bill Advances With Bipartisan Support",
        "description": "The legislation streamlines permitting for high-voltage interstate transmission lines and battery storage.",
        "content": (
            "Lawmakers have advanced a comprehensive grid modernization package designed to accelerate interconnection for "
            "solar, wind, and utility-scale battery projects. Energy economists estimate the reforms could cut queue wait times "
            "by half over the next four years."
        ),
        "image_url": "https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?w=800&q=80",
        "source": "Politico",
        "category": "Politics",
        "days_ago": 3,
        "reading_time": 4,
        "popularity_score": 0.77,
    },
    {
        "title": "Indie Sci-Fi Film Sweeps International Box Office With Practical Effects",
        "description": "Audiences praise the handcrafted miniatures and gripping score of the surprise theatrical hit.",
        "content": (
            "An independently financed science-fiction drama has topped box office charts for a third consecutive week, "
            "earning acclaim for its reliance on physical sets and practical miniature photography rather than heavy CGI."
        ),
        "image_url": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=800&q=80",
        "source": "Variety",
        "category": "Entertainment",
        "days_ago": 1,
        "reading_time": 3,
        "popularity_score": 0.84,
    },
    {
        "title": "Streaming Platforms Experiment With Interactive Live Concerts and Spatial Audio",
        "description": "Music and video services roll out lossless spatial streams and real-time fan voting during live tours.",
        "content": (
            "Major streaming platforms are investing heavily in interactive live-event experiences, combining ultra-low-latency "
            "spatial audio with synchronized fan polls and multi-angle camera switching."
        ),
        "image_url": "https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4?w=800&q=80",
        "source": "Rolling Stone",
        "category": "Entertainment",
        "days_ago": 4,
        "reading_time": 3,
        "popularity_score": 0.75,
    },
    {
        "title": "Mediterranean Diet Plus Strength Training Linked to 35% Better Metabolic Health",
        "description": "A 10-year longitudinal study highlights the synergy of whole-food nutrition and resistance exercise.",
        "content": (
            "Researchers tracking 12,000 adults over a decade found that combining a Mediterranean-style diet with twice-weekly "
            "resistance training yielded significant improvements in insulin sensitivity, cardiovascular markers, and bone density."
        ),
        "image_url": "https://images.unsplash.com/photo-1490645935967-10de6ba17061?w=800&q=80",
        "source": "Medical News Today",
        "category": "Health",
        "days_ago": 2,
        "reading_time": 4,
        "popularity_score": 0.86,
    },
    {
        "title": "Sleep Consistency Proven More Predictive of Longevity Than Total Hours Alone",
        "description": "Large-scale wearable data reveals that regular sleep-wake schedules strongly support cardiovascular recovery.",
        "content": (
            "A new sleep-science study analyzing millions of nights of wearable data demonstrates that maintaining consistent "
            "bedtime and wake-up windows reduces metabolic stress and improves daytime cognitive performance."
        ),
        "image_url": "https://images.unsplash.com/photo-1541781774459-bb2af2f05b55?w=800&q=80",
        "source": "Harvard Health",
        "category": "Health",
        "days_ago": 5,
        "reading_time": 4,
        "popularity_score": 0.80,
    },
    {
        "title": "Universities Integrate AI Tutors Into Intro Computer Science Courses",
        "description": "Personalized Socratic hints help students debug code faster while preserving foundational problem-solving.",
        "content": (
            "Leading engineering universities are piloting Socratic AI teaching assistants in introductory programming courses. "
            "Rather than giving away full solutions, the tools ask guiding questions that help students spot logic bugs themselves."
        ),
        "image_url": "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?w=800&q=80",
        "source": "EdSurge",
        "category": "Education",
        "days_ago": 1,
        "reading_time": 4,
        "popularity_score": 0.83,
    },
    {
        "title": "Micro-Credentials and Project Portfolios Gain Weight in Tech Hiring",
        "description": "Employers increasingly evaluate verified open-source contributions and capstone projects alongside degrees.",
        "content": (
            "A survey of 500 engineering managers shows that 68% now prioritize hands-on project portfolios and verified skill "
            "assessments when screening early-career candidates."
        ),
        "image_url": "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=800&q=80",
        "source": "Chronicle of Higher Ed",
        "category": "Education",
        "days_ago": 3,
        "reading_time": 3,
        "popularity_score": 0.78,
    },
    {
        "title": "Global Renewable Capacity Surpasses Coal for the First Time in Annual Generation",
        "description": "Rapid solar and wind deployments in Asia, Europe, and the Americas mark a historic energy transition milestone.",
        "content": (
            "According to new international energy data, combined solar, wind, and hydro generation exceeded coal-fired power "
            "output globally over the past 12 months. Falling utility-scale battery costs have accelerated the shift."
        ),
        "image_url": "https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800&q=80",
        "source": "BBC News",
        "category": "World News",
        "days_ago": 0,
        "reading_time": 4,
        "popularity_score": 0.91,
    },
    {
        "title": "High-Speed Rail Corridors Expand Across Southeast Asia",
        "description": "New electrified rail links cut intercity travel times by more than half while reducing regional emissions.",
        "content": (
            "Regional infrastructure ministries inaugurated two new high-speed rail segments connecting major commercial hubs, "
            "boosting cross-border tourism and freight efficiency."
        ),
        "image_url": "https://images.unsplash.com/photo-1474487548417-781cb71495f3?w=800&q=80",
        "source": "Al Jazeera",
        "category": "World News",
        "days_ago": 4,
        "reading_time": 3,
        "popularity_score": 0.73,
    },
    {
        "title": "Indian Deep-Tech Startups Raise $1.8B in Q3 Led by Space & AI Infrastructure",
        "description": "Bengaluru and Hyderabad emerge as hubs for satellite propulsion, robotics, and domain-specific LLMs.",
        "content": (
            "Venture capital inflows into Indian deep-tech startups surged 42% year-over-year, with institutional investors "
            "backing founders building indigenous satellite launch vehicles, industrial robotics, and multilingual AI platforms."
        ),
        "image_url": "https://images.unsplash.com/photo-1559136555-9303baea8ebd?w=800&q=80",
        "source": "YourStory",
        "category": "Startups",
        "days_ago": 0,
        "reading_time": 5,
        "popularity_score": 0.92,
    },
    {
        "title": "YC-Backed Climate Tech Startup Turns Industrial CO2 Into Concrete",
        "description": "The carbon-mineralization process locks captured emissions permanently into construction aggregates.",
        "content": (
            "A fast-growing climate-tech startup has signed its first commercial supply agreements with regional builders, "
            "demonstrating that carbon-cured concrete can match traditional strength benchmarks at competitive cost."
        ),
        "image_url": "https://images.unsplash.com/photo-1504328345606-18bbc8c9d7d1?w=800&q=80",
        "source": "TechCrunch",
        "category": "Startups",
        "days_ago": 2,
        "reading_time": 4,
        "popularity_score": 0.85,
    },
    {
        "title": "Bootstrapped SaaS Founders Embrace Micro-Teams and AI Automation",
        "description": "Lean three-person software companies are reaching $2M ARR without external venture funding.",
        "content": (
            "A new generation of bootstrapped SaaS founders is leveraging automated customer onboarding, serverless infrastructure, "
            "and AI-assisted support to scale profitable B2B products with minimal headcount."
        ),
        "image_url": "https://images.unsplash.com/photo-1553877522-43269d4ea984?w=800&q=80",
        "source": "Inc42",
        "category": "Startups",
        "days_ago": 3,
        "reading_time": 4,
        "popularity_score": 0.81,
    },
    {
        "title": "Electric Aviation Startup Completes 250-Mile Regional Test Flight",
        "description": "The 19-seat hybrid-electric commuter aircraft targets short-haul regional routes with 60% lower fuel burn.",
        "content": (
            "Aviation engineers celebrated a successful 250-mile cross-country test flight of a 19-seat hybrid-electric commuter "
            "plane, bringing zero-emission regional air travel closer to commercial certification."
        ),
        "image_url": "https://images.unsplash.com/photo-1559060017-445fb9722f2a?w=800&q=80",
        "source": "Wired",
        "category": "Technology",
        "days_ago": 6,
        "reading_time": 4,
        "popularity_score": 0.78,
    },
    {
        "title": "Open-Source Python Data Stack Powers Next Wave of Scientific Discovery",
        "description": "Polars, DuckDB, and Scikit-learn integrations accelerate reproducible research workflows.",
        "content": (
            "Data scientists and academic researchers are increasingly standardizing on lightweight, high-performance Python "
            "dataframes and embedded analytical engines to process gigabytes of experimental data on a single laptop."
        ),
        "image_url": "https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=800&q=80",
        "source": "Ars Technica",
        "category": "Artificial Intelligence",
        "days_ago": 5,
        "reading_time": 4,
        "popularity_score": 0.84,
    },
    {
        "title": "India Semiconductor Mission Approves Three New Fab & ATMP Units in Gujarat and Assam",
        "description": "The Union Cabinet clears ₹1.26 lakh crore in semiconductor manufacturing investments to boost domestic chip self-reliance.",
        "content": (
            "Under the India Semiconductor Mission, the government has approved three major fabrication and assembly-testing-marking-packaging "
            "(ATMP) facilities across Gujarat and Assam. The plants will produce power management ICs, display drivers, and automotive microcontrollers.\n\n"
            "Officials stated that commercial wafer output will supply both domestic electronics manufacturers and export markets, creating over 20,000 skilled engineering jobs."
        ),
        "image_url": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&q=80",
        "source": "The Hindu",
        "category": "India & Current Affairs",
        "days_ago": 0,
        "reading_time": 5,
        "popularity_score": 0.94,
    },
    {
        "title": "ISRO Successfully Tests Reusable Launch Vehicle Pushpak & Gaganyaan Crew Module",
        "description": "Indian space scientists complete autonomous precision landing trials and orbital life-support validation ahead of human spaceflight.",
        "content": (
            "The Indian Space Research Organisation (ISRO) achieved two back-to-back milestones this week: an autonomous cross-range landing "
            "of its Reusable Launch Vehicle (RLV) 'Pushpak' and environmental control validation for the Gaganyaan crew module.\n\n"
            "ISRO leadership noted that indigenous cryogenic propulsion and recovery systems are on track for upcoming uncrewed orbital tests."
        ),
        "image_url": "https://images.unsplash.com/photo-1516849841032-87cbac4d88f7?w=800&q=80",
        "source": "Indian Express",
        "category": "India & Current Affairs",
        "days_ago": 0,
        "reading_time": 4,
        "popularity_score": 0.95,
    },
    {
        "title": "RBI Holds Repo Rate Steady While Upgrading India's FY GDP Growth Forecast to 7.2%",
        "description": "Stronger-than-expected manufacturing PMI and services exports prompt the central bank to revise growth projections upward.",
        "content": (
            "The Reserve Bank of India's Monetary Policy Committee voted to maintain the benchmark repo rate while highlighting "
            "resilient domestic demand, healthy bank balance sheets, and moderating food inflation.\n\n"
            "Economists welcomed the upgraded 7.2% GDP growth outlook, citing sustained public capex in highways, railways, and digital public infrastructure."
        ),
        "image_url": "https://images.unsplash.com/photo-1526304640581-d334cdbbf45e?w=800&q=80",
        "source": "Livemint",
        "category": "India & Current Affairs",
        "days_ago": 1,
        "reading_time": 4,
        "popularity_score": 0.90,
    },
    {
        "title": "India's Digital Public Infrastructure (DPI) Adopted by 12 Partner Nations",
        "description": "Aadhaar-style digital identity and UPI-inspired instant payment rails expand across Africa, Southeast Asia, and Latin America.",
        "content": (
            "Twelve partner countries have signed technical cooperation agreements with India to deploy open-source Digital Public Infrastructure "
            "modules for verifiable identity, instant payments, and health data exchange.\n\n"
            "Global development banks praised the modular, low-cost architecture for accelerating financial inclusion."
        ),
        "image_url": "https://images.unsplash.com/photo-1556742502-ec7c0e9f34b1?w=800&q=80",
        "source": "Press Trust of India",
        "category": "India & Current Affairs",
        "days_ago": 1,
        "reading_time": 4,
        "popularity_score": 0.88,
    },
    {
        "title": "UN Climate Summit Finalizes $300B Annual Adaptation & Clean Grid Financing Pact",
        "description": "Developed and emerging economies agree on blended finance mechanisms for grid storage and coastal resilience.",
        "content": (
            "Negotiators at the UN Climate Summit reached a landmark financing agreement committing $300 billion annually by 2030 "
            "toward clean-energy grids, methane reduction, and climate-resilient agriculture in developing nations."
        ),
        "image_url": "https://images.unsplash.com/photo-1509391366360-2e959784a276?w=800&q=80",
        "source": "Reuters",
        "category": "World News",
        "days_ago": 0,
        "reading_time": 5,
        "popularity_score": 0.92,
    },
    {
        "title": "European Union Enforces First Phase of AI Act Transparency & Copyright Rules",
        "description": "Foundation model providers must now publish training-data summaries and watermark synthetic audio-visual content.",
        "content": (
            "The European Union's AI Office has begun enforcing the first compliance milestones of the EU AI Act, requiring "
            "general-purpose AI developers to document copyright compliance and label AI-generated media."
        ),
        "image_url": "https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?w=800&q=80",
        "source": "BBC News",
        "category": "World News",
        "days_ago": 1,
        "reading_time": 4,
        "popularity_score": 0.89,
    },
    # --- Indian Politics (Abundant Coverage) ---
    {
        "title": "Parliament Passes Landmark Digital Personal Data Protection Rules & Amendments",
        "description": "Lok Sabha and Rajya Sabha clear operational guidelines for data fiduciaries, consent managers, and citizen privacy rights.",
        "content": (
            "Following detailed debates across party lines, Parliament has approved the operational framework for India's Digital Personal "
            "Data Protection regime. The rules mandate clear, plain-language consent notices in 22 scheduled Indian languages and establish "
            "an independent Data Protection Board to adjudicate breaches.\n\n"
            "Opposition members emphasized stronger safeguards for journalistic exemptions, while the government highlighted simplified "
            "compliance windows for startups and MSMEs."
        ),
        "image_url": "https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?w=800&q=80",
        "source": "The Hindu",
        "category": "Politics",
        "days_ago": 0,
        "reading_time": 5,
        "popularity_score": 0.93,
    },
    {
        "title": "Union Budget Consultative Meetings Focus on Rural Infrastructure, MSMEs, and Skilling",
        "description": "Finance Ministry convenes state finance ministers and industry bodies to shape fiscal priorities and capex allocations.",
        "content": (
            "In pre-budget consultations chaired in New Delhi, state finance ministers and industry leaders called for expanded "
            "interest-subvention schemes for MSMEs, targeted rural cold-chain investments, and outcome-linked skilling grants.\n\n"
            "Political analysts note that coalition consensus on cooperative federalism and GST compensation mechanisms remains a "
            "central theme ahead of the upcoming Parliamentary session."
        ),
        "image_url": "https://images.unsplash.com/photo-1526304640581-d334cdbbf45e?w=800&q=80",
        "source": "Indian Express",
        "category": "Politics",
        "days_ago": 0,
        "reading_time": 5,
        "popularity_score": 0.91,
    },
    {
        "title": "Election Commission Rolls Out Upgraded VVPAT Audit & Remote-Voter Pilot Protocols",
        "description": "New electoral reforms aim to boost transparency, speed up counting verification, and aid domestic migrant voters.",
        "content": (
            "The Election Commission of India announced upgraded electronic voting machine (EVM) and VVPAT verification protocols "
            "developed in consultation with technical experts and recognized national and state parties.\n\n"
            "The Commission also detailed a multi-constituency remote-voting pilot designed to make participation easier for "
            "students and migrant workers without requiring travel back to home constituencies."
        ),
        "image_url": "https://images.unsplash.com/photo-1540910419892-4a36d2c3266c?w=800&q=80",
        "source": "Press Trust of India",
        "category": "Politics",
        "days_ago": 1,
        "reading_time": 4,
        "popularity_score": 0.89,
    },
    {
        "title": "India-ASEAN & Quad Ministerial Talks Strengthen Indo-Pacific Maritime Security",
        "description": "External Affairs Ministry concludes bilateral dialogues on supply-chain resilience, semiconductor corridors, and maritime safety.",
        "content": (
            "India's External Affairs Ministry hosted ministerial delegations for high-level strategic talks focused on Indo-Pacific "
            "maritime domain awareness, critical mineral supply chains, and joint infrastructure financing.\n\n"
            "Diplomatic observers highlighted India's balancing role as a bridge between the Global South and major technology alliances."
        ),
        "image_url": "https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?w=800&q=80",
        "source": "Hindustan Times",
        "category": "Politics",
        "days_ago": 2,
        "reading_time": 4,
        "popularity_score": 0.87,
    },
    # --- Indian & Global Sports (Abundant Coverage) ---
    {
        "title": "IPL Mega Auction & Domestic T20 Reforms: Franchises Bet Big on Young Indian Pacers",
        "description": "Uncapped fast bowlers and wrist-spinners command record bids as franchises rebuild around Indian core talent.",
        "content": (
            "The latest IPL auction saw franchises aggressively target uncapped Indian pace bowlers and power-hitting all-rounders "
            "following standout performances in the Syed Mushtaq Ali Trophy.\n\n"
            "Team analysts noted that the Impact Player rule and flatter batting decks have placed a premium on death-overs "
            "yorker specialists and adaptable middle-order finishers."
        ),
        "image_url": "https://images.unsplash.com/photo-1531415074968-036ba1b575da?w=800&q=80",
        "source": "ESPNcricinfo",
        "category": "Sports",
        "days_ago": 0,
        "reading_time": 4,
        "popularity_score": 0.96,
    },
    {
        "title": "Neeraj Chopra & Indian Athletics Contingent Set New National Marks in Diamond League",
        "description": "India's javelin and track-and-field stars deliver podium finishes ahead of the Asian and World Championships.",
        "content": (
            "Olympic champion Neeraj Chopra headlined a strong showing by Indian track-and-field athletes at the Diamond League "
            "meet, launching an 89.4m throw to clinch gold. Rising steeplechase and 4x400m relay squads also clocked personal bests.\n\n"
            "Athletics Federation of India coaches credited overseas biomechanics camps and sports-science recovery programs."
        ),
        "image_url": "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?w=800&q=80",
        "source": "Sportstar",
        "category": "Sports",
        "days_ago": 0,
        "reading_time": 4,
        "popularity_score": 0.93,
    },
    {
        "title": "Indian Chess Prodigies Dominate FIDE Circuit as Gukesh & Praggnanandhaa Lead Rankings",
        "description": "A golden generation of Indian grandmasters sweeps classical and rapid events across Europe.",
        "content": (
            "India's young chess grandmasters continue to reshape the global leaderboard, with D. Gukesh, R. Praggnanandhaa, "
            "and Arjun Erigaisi all posting top-10 classical ratings.\n\n"
            "Chess analysts attribute India's surge to grassroots academy ecosystems, engine-assisted preparation, and fierce "
            "domestic competition."
        ),
        "image_url": "https://images.unsplash.com/photo-1529699211952-734e80c4d42b?w=800&q=80",
        "source": "ChessBase India",
        "category": "Sports",
        "days_ago": 1,
        "reading_time": 4,
        "popularity_score": 0.91,
    },
    {
        "title": "Pro Kabaddi League & Indian Super League (ISL) Hit Record Viewership Milestones",
        "description": "Regional fanbases and grassroots scouting propel domestic football and kabaddi leagues to new commercial highs.",
        "content": (
            "Both the Pro Kabaddi League and the Indian Super League reported record broadcast and digital streaming numbers this "
            "season, driven by fierce rivalries and emerging talent from tier-2 and tier-3 cities."
        ),
        "image_url": "https://images.unsplash.com/photo-1574629810360-7efbbe195018?w=800&q=80",
        "source": "Times of India Sports",
        "category": "Sports",
        "days_ago": 2,
        "reading_time": 3,
        "popularity_score": 0.87,
    },
]


def seed_database():
    """Initialize tables and populate demo articles and demo user if empty."""
    init_db()
    now = datetime.now(timezone.utc)

    with get_db() as db:
        # 1. Seed Articles (insert any new articles not yet in DB by title)
        existing_titles = {row[0] for row in db.query(Article.title).all()}
        for item in SAMPLE_ARTICLES:
            if item["title"] not in existing_titles:
                pub_date = now - timedelta(days=item["days_ago"], hours=item["reading_time"])
                article = Article(
                    title=item["title"],
                    description=item["description"],
                    content=item["content"],
                    image_url=item["image_url"],
                    source=item["source"],
                    category=item["category"],
                    published_at=pub_date,
                    reading_time=item["reading_time"],
                    popularity_score=item["popularity_score"],
                )
                db.add(article)
        db.flush()

        # 2. Seed Demo User if not present
        demo_email = "demo@newssphere.app"
        demo_user = db.query(User).filter(User.email == demo_email).first()
        if not demo_user:
            pw_hash = bcrypt.hashpw("Demo@1234".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            demo_user = User(
                name="Alex Rivera",
                email=demo_email,
                password_hash=pw_hash,
                onboarding_completed=True,
            )
            db.add(demo_user)
            db.flush()

            prefs = UserPreference(
                user_id=demo_user.id,
                preferred_categories=json.dumps(
                    ["Artificial Intelligence", "Technology", "Startups", "Science"]
                ),
                blocked_sources=json.dumps([]),
                hidden_categories=json.dumps([]),
                dark_mode=False,
                notifications_enabled=True,
            )
            db.add(prefs)

            # Followed topics
            for topic in ["Artificial Intelligence", "SpaceX", "Indian Startups", "Electric Vehicles"]:
                db.add(FollowedTopic(user_id=demo_user.id, topic_name=topic))

            # Sample activities & bookmarks
            articles = db.query(Article).limit(6).all()
            if len(articles) >= 4:
                db.add(
                    UserActivity(
                        user_id=demo_user.id,
                        article_id=articles[0].id,
                        activity_type="read",
                        reading_duration=185,
                        timestamp=now - timedelta(days=2),
                    )
                )
                db.add(
                    UserActivity(
                        user_id=demo_user.id,
                        article_id=articles[0].id,
                        activity_type="like",
                        reading_duration=0,
                        timestamp=now - timedelta(days=2),
                    )
                )
                db.add(
                    UserActivity(
                        user_id=demo_user.id,
                        article_id=articles[1].id,
                        activity_type="read",
                        reading_duration=240,
                        timestamp=now - timedelta(days=1),
                    )
                )
                db.add(
                    UserActivity(
                        user_id=demo_user.id,
                        article_id=articles[2].id,
                        activity_type="read",
                        reading_duration=150,
                        timestamp=now - timedelta(hours=5),
                    )
                )
                db.add(Bookmark(user_id=demo_user.id, article_id=articles[0].id))
                db.add(Bookmark(user_id=demo_user.id, article_id=articles[1].id))

            db.add(
                Notification(
                    user_id=demo_user.id,
                    message="New article in Artificial Intelligence: Next-Gen Multimodal AI Models Redefine Real-Time Code & Video Understanding",
                    is_read=False,
                )
            )
            db.add(
                Notification(
                    user_id=demo_user.id,
                    message="Topic alert for SpaceX: SpaceX Starship Completes Full Orbital Flight and Booster Catch",
                    is_read=False,
                )
            )


if __name__ == "__main__":
    seed_database()
    print("Database seeded successfully.")
