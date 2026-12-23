"""Unit tests for rule-based academic performance insights (core/insights.py)."""

import unittest

from core.insights import (
    compare_student_averages,
    find_highest_performing_student,
    find_lowest_performing_student,
    find_strongest_subject,
    find_students_needing_support,
    find_weakest_subject,
    generate_academic_insights,
)


class TestAcademicInsights(unittest.TestCase):
    """Tests for rule-based student and subject insight functions."""

    def setUp(self):
        self.students = [
            {
                "student_id": "GS-001",
                "name": "Alex Perera",
                "marks": {"Mathematics": 80, "Science": 85, "English": 75},
            },
            {
                "student_id": "GS-002",
                "name": "Nethmi Silva",
                "marks": {"Mathematics": 95, "Science": 92, "English": 98},
            },
            {
                "student_id": "GS-003",
                "name": "Kasun Fernando",
                "marks": {"Mathematics": 35, "Science": 45, "English": 55},
            },
        ]

    def test_generate_academic_insights_complete(self):
        insights = generate_academic_insights(self.students)

        self.assertEqual(insights["total_students"], 3)
        self.assertEqual(insights["highest_student"]["student_id"], "GS-002")
        self.assertEqual(insights["lowest_student"]["student_id"], "GS-003")
        self.assertEqual(insights["strongest_subject"]["subject"], "English")
        self.assertEqual(insights["weakest_subject"]["subject"], "Mathematics")
        self.assertEqual(insights["grade_distribution"]["A"], 2)
        self.assertEqual(insights["grade_distribution"]["D"], 1)

        # Only Kasun needs support (failed Mathematics and average < 50)
        support = insights["students_needing_support"]
        self.assertEqual(len(support), 1)
        self.assertEqual(support[0]["student_id"], "GS-003")
        self.assertTrue(len(support[0]["reasons"]) >= 2)

        # Student comparisons sorted highest average first
        comparisons = insights["student_comparisons"]
        self.assertEqual(len(comparisons), 3)
        self.assertEqual(comparisons[0]["student_id"], "GS-002")
        self.assertEqual(comparisons[0]["standing"], "Above Average")
        self.assertEqual(comparisons[-1]["student_id"], "GS-003")
        self.assertEqual(comparisons[-1]["standing"], "Below Average")

    def test_insights_with_empty_records(self):
        insights = generate_academic_insights([])
        self.assertEqual(insights["total_students"], 0)
        self.assertEqual(insights["class_average"], 0.0)
        self.assertIsNone(insights["highest_student"])
        self.assertIsNone(insights["lowest_student"])
        self.assertIsNone(insights["strongest_subject"])
        self.assertIsNone(insights["weakest_subject"])
        self.assertEqual(insights["students_needing_support"], [])
        self.assertEqual(insights["student_comparisons"], [])

    def test_subject_and_student_helper_edge_cases(self):
        self.assertIsNone(find_highest_performing_student([]))
        self.assertIsNone(find_lowest_performing_student([]))
        self.assertIsNone(find_strongest_subject({}))
        self.assertIsNone(find_weakest_subject({}))

        ungraded = [
            {
                "student_id": "GS-009",
                "name": "New Student",
                "subject_count": 0,
                "average_marks": 0.0,
                "grade": "N/A",
                "status": "Fail",
                "passed": False,
                "weak_subjects": [],
            }
        ]
        support = find_students_needing_support(ungraded)
        self.assertEqual(len(support), 1)
        self.assertIn("No subject marks recorded yet", support[0]["reasons"])
        self.assertEqual(compare_student_averages(ungraded, 70.0), [])


if __name__ == "__main__":
    unittest.main()
