"""Generate 4 KJSIT IT Department docs + 2 untouched synthetic user test docs."""

from __future__ import annotations

from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
DOCS_DIR = DATA_DIR / "department_docs"
USER_DIR = DATA_DIR / "user_test_files"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
USER_DIR.mkdir(parents=True, exist_ok=True)


def generate_docs() -> None:
    (DOCS_DIR / "kjsit_it_exam_policy.md").write_text(
        """# KJSIT Department of Information Technology — Examination & Grading Policy

## Attendance Requirement
Students must maintain a minimum of 75% attendance in lectures and 75% in laboratory practicals per course to be eligible for End-Semester Examinations (ESE). Medical condonation of up to 10% requires a civil surgeon certificate submitted to the HOD within 5 working days of resuming classes.

## Passing Criteria & Internal Assessment
To pass any theory course, a student must score at least 40% in Internal Assessment (IA) and at least 40% in the End-Semester Examination (ESE) independently. Internal Assessment consists of two 20-mark tests (IA-1 and IA-2); the average of both tests is considered.

## Revaluation & Photocopy Window
Students may apply for answer-book photocopy or revaluation through the KJSIT Examination Cell within 7 working days of result declaration. The revaluation fee is INR 500 per subject.

## Capstone Project Evaluation Rubric
Final-year IT Capstone projects are graded out of 100 marks using the following table:

| Evaluation Component | Weightage | Evaluators |
| :--- | :--- | :--- |
| Problem Formulation & Literature Review | 20% | Internal Guide |
| System Architecture & Implementation | 40% | Internal + External Examiner |
| Testing, Benchmarks & Edge Cases | 20% | Department Panel |
| Technical Report & Viva-Voce Defense | 20% | External Examiner |
""",
        encoding="utf-8",
    )

    (DOCS_DIR / "kjsit_it_syllabus_sem5_6.md").write_text(
        """# KJSIT IT Department — Semester V & VI Core Syllabus Summary

## ITC501 — Operating Systems (4 Credits)
Course Code ITC501 covers process scheduling, deadlocks, virtual memory, file systems, and Linux kernel primitives. Prerequisite: Data Structures (ITC302).

## ITC502 — Computer Network Security (3 Credits)
Course Code ITC502 covers symmetric/asymmetric cryptography, TLS/SSL handshakes, firewalls, intrusion detection, and web security fundamentals.

## ITC503 — Database Management Systems (4 Credits)
Course Code ITC503 covers ER modeling, relational algebra, SQL normalization up to BCNF, ACID transactions, and concurrency control.

## ITL501 — DevOps & Cloud Lab (2 Credits)
Lab Course ITL501 covers Git workflows, Docker containerization, CI/CD pipelines with GitHub Actions, and automated pytest suites.

## ITC601 — Data Mining & Business Intelligence (3 Credits)
Course Code ITC601 covers data preprocessing, association rule mining (Apriori), classification trees, k-means clustering, and BI dashboards.
""",
        encoding="utf-8",
    )

    (DOCS_DIR / "kjsit_it_academic_calendar_2026.md").write_text(
        """# KJSIT IT Department — Academic Calendar (2026-2027)

## Odd Semester Key Dates
- Term Start: July 14, 2026
- Internal Assessment 1 (IA-1): September 7 to September 11, 2026
- Internal Assessment 2 (IA-2): October 19 to October 23, 2026
- Term Work & Oral/Practical Exams: November 2 to November 10, 2026
- End-Semester Theory Exams (ESE): November 18 to December 4, 2026

## Internship Credit Policy
Third-year and final-year IT students completing a minimum 6-week verified industry internship (minimum 240 hours) earn 2 elective credits after submitting an employer completion certificate and presenting a 10-minute review to the Internship Coordinator.
""",
        encoding="utf-8",
    )

    (DOCS_DIR / "kjsit_it_lab_and_faculty_guide.md").write_text(
        """# KJSIT IT Department — Lab Access & Faculty Support

## AI & GPU Computing Lab Hours
The IT Department AI & GPU Lab (Room 402, Ayurvihar Campus, Sion) is open Monday through Saturday from 8:30 AM to 6:00 PM. Students running training jobs beyond 6:00 PM must obtain written Lab In-Charge approval 24 hours in advance.

## Student Grievance & Academic Counseling
Students facing academic or timetable conflicts should meet their assigned Class Proctor during counseling hours (Tuesday and Thursday, 3:00 PM to 4:30 PM) or email the IT Department office desk.
""",
        encoding="utf-8",
    )

    # Untouched Synthetic User Test Documents (NOT tested by us!)
    (USER_DIR / "my_test_placement_policy.md").write_text(
        """# KJSIT Training & Placement Policy (Synthetic Test Document)

## Eligibility & CGPA Cutoff
Students with a cumulative CGPA of 6.5 or higher and zero active backlogs are eligible for Tier-1 campus placement drives.

## One-Student-One-Offer Rule
Once a student accepts a full-time offer, they may only apply to a dream-tier company offering at least 1.5x their current CTC package.
""",
        encoding="utf-8",
    )
    (USER_DIR / "my_test_hackathon_rules.txt").write_text(
        """KJSIT Annual AI Hackathon Rules (Synthetic Test Document)

Team Size: Each team must have between 2 and 4 students from KJSIT.
Duration: The hackathon runs for 24 hours starting Saturday 9:00 AM in the Main Auditorium.
Prize Pool: First place receives INR 25,000, second place INR 15,000, and third place INR 10,000.
""",
        encoding="utf-8",
    )
    print("Generated 4 KJSIT IT department docs + 2 untouched user test docs.")


if __name__ == "__main__":
    generate_docs()
