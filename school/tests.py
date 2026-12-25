from django.test import TestCase
from decimal import Decimal
from .models import grade_from_marks

class GradeCalculationTests(TestCase):
    def test_grade_boundaries(self):
        self.assertEqual(grade_from_marks(80), ("A+", Decimal("5.00")))
        self.assertEqual(grade_from_marks(70), ("A", Decimal("4.00")))
        self.assertEqual(grade_from_marks(33), ("D", Decimal("1.00")))
        self.assertEqual(grade_from_marks(32), ("F", Decimal("0.00")))
