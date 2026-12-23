"""Unit tests for GradeSphere calculation engine (core/calculator.py)."""

import unittest

from core.calculator import (
    assign_grade,
    calculate_average_marks,
    calculate_total_marks,
    determine_pass_fail,
    find_class_weak_subjects,
    find_top_performers,
    find_weak_subjects,
    generate_class_summary,
    generate_student_summary,
    is_passing,
    validate_grading_scale,
    validate_mark,
    validate_marks_dict,
)


class TestValidation(unittest.TestCase):
    """Tests for mark, marks dictionary, and grading scale validation."""

    def test_validate_mark_accepts_valid_boundaries_and_numbers(self):
        self.assertEqual(validate_mark(0), 0.0)
        self.assertEqual(validate_mark(100), 100.0)
        self.assertEqual(validate_mark(75.5), 75.5)

    def test_validate_mark_rejects_out_of_range_and_invalid_types(self):
        invalid_values = [-1, -0.01, 100.01, 150, "85", None, True, False, [], float("nan"), float("inf")]
        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_mark(value)

    def test_validate_marks_dict_cleans_subject_names(self):
        cleaned = validate_marks_dict({"  Mathematics ": 90, "ICT": 82.5})
        self.assertEqual(cleaned, {"Mathematics": 90.0, "ICT": 82.5})

    def test_validate_marks_dict_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            validate_marks_dict(["Mathematics", 90])
        with self.assertRaises(ValueError):
            validate_marks_dict({"": 80})
        with self.assertRaises(ValueError):
            validate_marks_dict({"Math": 105})

    def test_validate_grading_scale_sorts_descending(self):
        unsorted = {"F": 0, "A": 85, "C": 55, "B": 70, "D": 40}
        result = validate_grading_scale(unsorted)
        self.assertEqual(result, [("A", 85.0), ("B", 70.0), ("C", 55.0), ("D", 40.0), ("F", 0.0)])

    def test_validate_grading_scale_rejects_empty_or_invalid(self):
        with self.assertRaises(ValueError):
            validate_grading_scale({})
        with self.assertRaises(ValueError):
            validate_grading_scale({"A": 120})


class TestTotalsAndAverages(unittest.TestCase):
    """Tests for total and average mark calculations."""

    def test_calculate_total_and_average_normal_marks(self):
        marks = {"Mathematics": 80, "Science": 70, "English": 90}
        self.assertEqual(calculate_total_marks(marks), 240.0)
        self.assertEqual(calculate_average_marks(marks), 80.0)

    def test_calculate_average_rounding(self):
        marks = {"Mathematics": 80, "Science": 81, "English": 81}
        self.assertEqual(calculate_total_marks(marks), 242.0)
        self.assertEqual(calculate_average_marks(marks), 80.67)

    def test_calculate_total_and_average_empty_marks(self):
        self.assertEqual(calculate_total_marks({}), 0.0)
        self.assertEqual(calculate_average_marks({}), 0.0)


class TestGradeAssignment(unittest.TestCase):
    """Tests for default and custom grading scales."""

    def test_default_grading_scale_boundaries(self):
        self.assertEqual(assign_grade(100), "A")
        self.assertEqual(assign_grade(80), "A")
        self.assertEqual(assign_grade(79.99), "B")
        self.assertEqual(assign_grade(65), "B")
        self.assertEqual(assign_grade(64.99), "C")
        self.assertEqual(assign_grade(50), "C")
        self.assertEqual(assign_grade(49.99), "D")
        self.assertEqual(assign_grade(40), "D")
        self.assertEqual(assign_grade(39.99), "F")
        self.assertEqual(assign_grade(0), "F")

    def test_custom_configurable_grading_scale(self):
        custom_scale = {"A": 90, "B": 75, "C": 60, "D": 45, "F": 0}
        self.assertEqual(assign_grade(92, grading_scale=custom_scale), "A")
        self.assertEqual(assign_grade(82, grading_scale=custom_scale), "B")
        self.assertEqual(assign_grade(44, grading_scale=custom_scale), "F")


class TestPassFailDetermination(unittest.TestCase):
    """Tests for the consistent pass/fail rule (average >= 40 and every subject >= 40)."""

    def test_pass_when_all_subjects_and_average_meet_threshold(self):
        marks = {"Mathematics": 40, "Science": 40, "English": 40}
        self.assertTrue(is_passing(marks))
        self.assertEqual(determine_pass_fail(marks), "Pass")

    def test_fail_when_average_is_high_but_one_subject_is_below_40(self):
        marks = {"Mathematics": 95, "Science": 90, "English": 39}
        self.assertFalse(is_passing(marks))
        self.assertEqual(determine_pass_fail(marks), "Fail")

    def test_fail_when_marks_are_empty(self):
        self.assertFalse(is_passing({}))
        self.assertEqual(determine_pass_fail({}), "Fail")

    def test_custom_pass_mark(self):
        marks = {"Mathematics": 55, "Science": 60}
        self.assertTrue(is_passing(marks, pass_mark=50))
        self.assertFalse(is_passing(marks, pass_mark=60))


class TestAnalyticsAndSummaries(unittest.TestCase):
    """Tests for weak subjects, top performers, and student/class summaries."""

    def setUp(self):
        self.students = [
            {
                "student_id": "GS-001",
                "name": "Alex Perera",
                "marks": {"Mathematics": 85, "Science": 90, "English": 80},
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

    def test_find_weak_subjects_for_student(self):
        weak = find_weak_subjects({"Mathematics": 35, "Science": 45, "English": 60}, threshold=50)
        self.assertEqual(
            weak,
            [
                {"subject": "Mathematics", "mark": 35.0},
                {"subject": "Science", "mark": 45.0},
            ],
        )

    def test_find_weak_subjects_empty_marks(self):
        self.assertEqual(find_weak_subjects({}), [])

    def test_find_class_weak_subjects(self):
        weak = find_class_weak_subjects(self.students, threshold=75)
        self.assertEqual(len(weak), 1)
        self.assertEqual(weak[0]["subject"], "Mathematics")
        self.assertEqual(weak[0]["average"], 71.67)
        self.assertEqual(weak[0]["student_count"], 3)

    def test_find_top_performers(self):
        top_two = find_top_performers(self.students, top_n=2)
        self.assertEqual(len(top_two), 2)
        self.assertEqual(top_two[0]["student_id"], "GS-002")
        self.assertEqual(top_two[1]["student_id"], "GS-001")

    def test_find_top_performers_empty_and_invalid_top_n(self):
        self.assertEqual(find_top_performers([]), [])
        with self.assertRaises(ValueError):
            find_top_performers(self.students, top_n=0)

    def test_generate_student_summary(self):
        summary = generate_student_summary(self.students[2])
        self.assertEqual(summary["student_id"], "GS-003")
        self.assertEqual(summary["total_marks"], 135.0)
        self.assertEqual(summary["average_marks"], 45.0)
        self.assertEqual(summary["grade"], "D")
        self.assertFalse(summary["passed"])
        self.assertEqual(summary["status"], "Fail")
        self.assertEqual(summary["highest_subject"], {"subject": "English", "mark": 55.0})
        self.assertEqual(summary["lowest_subject"], {"subject": "Mathematics", "mark": 35.0})
        self.assertEqual(len(summary["weak_subjects"]), 2)

    def test_generate_student_summary_with_no_marks(self):
        empty_student = {"student_id": "GS-004", "name": "Empty Marks", "marks": {}}
        summary = generate_student_summary(empty_student)
        self.assertEqual(summary["total_marks"], 0.0)
        self.assertEqual(summary["average_marks"], 0.0)
        self.assertEqual(summary["grade"], "N/A")
        self.assertFalse(summary["passed"])
        self.assertEqual(summary["status"], "Fail")
        self.assertIsNone(summary["highest_subject"])
        self.assertIsNone(summary["lowest_subject"])

    def test_generate_class_summary(self):
        summary = generate_class_summary(self.students, top_n=2)
        self.assertEqual(summary["total_students"], 3)
        self.assertEqual(summary["passed_count"], 2)
        self.assertEqual(summary["failed_count"], 1)
        self.assertEqual(summary["pass_rate"], 66.67)
        self.assertEqual(summary["grade_distribution"]["A"], 2)
        self.assertEqual(summary["grade_distribution"]["D"], 1)
        self.assertEqual(len(summary["top_performers"]), 2)

    def test_generate_class_summary_empty_records(self):
        summary = generate_class_summary([])
        self.assertEqual(summary["total_students"], 0)
        self.assertEqual(summary["pass_rate"], 0.0)
        self.assertEqual(summary["class_average"], 0.0)
        self.assertEqual(summary["top_performers"], [])
        self.assertEqual(summary["weak_subjects"], [])


if __name__ == "__main__":
    unittest.main()
