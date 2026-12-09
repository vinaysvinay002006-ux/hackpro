"""Grounded Parent Confidence Assistant providing realistic guidance without career guarantees."""

from typing import Dict, List


TOPIC_RESPONSES: List[tuple[tuple[str, ...], str, List[str]]] = [
    (
        ("education", "school", "study", "exam", "college", "degree"),
        "Sports and academics do not have to compete. Use ATHLETIX's Education & Sports Balance Planner to block school/college hours first, schedule morning training sessions, and reserve mandatory exam-month load reductions with your child's coach.",
        [
            "India offers sports quota admissions and attendance relaxations at many recognized universities for state/national medalists.",
            "Maintaining consistent school attendance protects long-term degree and career options.",
        ],
    ),
    (
        ("money", "expense", "cost", "fee", "financial", "scholarship", "sponsor"),
        "Training expenses can be managed systematically through government sports schemes, CSR sponsorships, and the ATHLETIX Sports Resource Exchange (where verified academies share unused shoes, kits, and gear free of cost).",
        [
            "Verify athlete identity and state/district achievements early to qualify for scholarships and verified CSR sponsors.",
            "Review estimated monthly costs transparently inside the Convince with Confidence proposal.",
        ],
    ),
    (
        ("career", "job", "future", "guarantee", "income", "alternative"),
        "Competitive sports careers are uncertain and no platform or academy can guarantee a professional contract or national team selection. That is why ATHLETIX emphasizes dual-track preparation and adjacent careers in sports.",
        [
            "Alternative sports careers include NIS Certified Coaching, Sports Science & Physiotherapy, Sports Management, Refereeing/Officiating, Event Operations, and Fitness Conditioning.",
            "Combining a degree with verified athletic credentials strengthens both sports and non-sports employment.",
        ],
    ),
    (
        ("safe", "safety", "girl", "women", "hostel", "travel", "coach", "trust"),
        "Athlete safety is foundational on ATHLETIX. Parents can verify coach NIS/federation credentials and academy registration status before enrollment, and female athletes have access to Safe Journey check-ins, trusted contacts, and strictly confidential Safety Officer reporting.",
        [
            "Only verified coaches and safety-checked academies show verified badges on ATHLETIX.",
            "Parents can request scheduled meetings with coaches directly via Parent Connect.",
        ],
    ),
    (
        ("injury", "rest", "sleep", "health", "fatigue"),
        "Safe athletic progression prioritizes sleep, age-appropriate workload, and recovery days. Overtraining increases injury risk, so ATHLETIX tracks rest blocks and encourages coach-supervised load adjustments rather than pushing through pain.",
        [
            "Any persistent pain or injury must be evaluated by a qualified sports medicine doctor or physiotherapist.",
        ],
    ),
]


def answer_parent_question(question: str) -> Dict[str, object]:
    """Return a grounded, transparent answer to a parent/guardian concern."""
    q = question.strip().lower()
    for keywords, summary, points in TOPIC_RESPONSES:
        if any(kw in q for kw in keywords):
            return {
                "answer": summary,
                "key_points": points,
                "disclaimer": "ATHLETIX provides informational guidance to support informed family discussions and never guarantees professional sports careers or scholarship approvals.",
            }

    return {
        "answer": (
            "Supporting a young athlete starts with three pillars: verified coaching/academy safety, "
            "protected academic continuity, and realistic financial planning via scholarships and shared equipment."
        ),
        "key_points": [
            "Ask the athlete to share a 'Convince with Confidence' proposal detailing monthly costs, coach credentials, and study hours.",
            "Check Verification Officer badges on any academy or coach before committing fees.",
            "Explore alternative careers in sports science, coaching, and sports management alongside competitive play.",
        ],
        "disclaimer": "ATHLETIX provides informational guidance to support informed family discussions and never guarantees professional sports careers or scholarship approvals.",
    }
