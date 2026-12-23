"""Unit tests for student and subject management (core/student_manager.py)."""

import unittest

from core.student_manager import (
    add_or_update_subject_mark,
    add_student,
    delete_student,
    find_student_by_id,
    list_all_subjects,
    remove_subject_mark,
    search_students,
    update_student_marks,
    update_student_name,
)


class TestStudentManager(unittest.TestCase):
    """Tests for adding, editing, searching, and deleting students and subjects."""

    def setUp(self):
        self.students = []
        add_student(
            self.students,
            "GS-001",
            "Alex Perera",
            {"Mathematics": 85, "Science": 78},
        )

    def test_add_student_and_prevent_duplicates(self):
        added = add_student(self.students, "GS-002", "Nethmi Silva")
        self.assertEqual(added["student_id"], "GS-002")
        self.assertEqual(added["marks"], {})
        self.assertEqual(len(self.students), 2)

        # Case-insensitive duplicate check
        with self.assertRaises(ValueError):
            add_student(self.students, "gs-001", "Duplicate Student")

    def test_add_student_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            add_student(self.students, "", "No ID")
        with self.assertRaises(ValueError):
            add_student(self.students, "GS-003", "   ")
        with self.assertRaises(ValueError):
            add_student(self.students, "GS-003", "Bad Marks", {"Math": 120})

    def test_add_update_and_remove_subject_marks(self):
        add_or_update_subject_mark(self.students, "GS-001", "ICT", 92)
        self.assertEqual(self.students[0]["marks"]["ICT"], 92.0)

        # Update existing subject
        add_or_update_subject_mark(self.students, "GS-001", "Mathematics", 90)
        self.assertEqual(self.students[0]["marks"]["Mathematics"], 90.0)

        # Remove subject
        remove_subject_mark(self.students, "GS-001", "Science")
        self.assertNotIn("Science", self.students[0]["marks"])

        with self.assertRaises(ValueError):
            remove_subject_mark(self.students, "GS-001", "NonExistent")

    def test_update_student_marks_merge_and_replace(self):
        update_student_marks(self.students, "GS-001", {"English": 88}, replace=False)
        self.assertIn("Mathematics", self.students[0]["marks"])
        self.assertEqual(self.students[0]["marks"]["English"], 88.0)

        update_student_marks(self.students, "GS-001", {"History": 70}, replace=True)
        self.assertEqual(self.students[0]["marks"], {"History": 70.0})

    def test_update_name_search_list_subjects_and_delete(self):
        update_student_name(self.students, "GS-001", "Alex D. Perera")
        found = find_student_by_id(self.students, "gs-001")
        self.assertEqual(found["name"], "Alex D. Perera")

        self.assertEqual(list_all_subjects(self.students), ["Mathematics", "Science"])
        self.assertEqual(len(search_students(self.students, "perera")), 1)
        self.assertEqual(len(search_students(self.students, "")), 1)

        self.assertTrue(delete_student(self.students, "GS-001"))
        self.assertFalse(delete_student(self.students, "GS-001"))
        self.assertEqual(len(self.students), 0)


if __name__ == "__main__":
    unittest.main()
