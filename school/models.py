from django.conf import settings
from django.db import models
from django.utils import timezone
from decimal import Decimal
from django.contrib.auth.models import User

class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class UserProfile(TimeStamped):
    ROLE_CHOICES = [
        ("ADMIN", "Administrator"), ("TEACHER", "Teacher"),
        ("STUDENT", "Student"), ("PARENT", "Parent"), ("ACCOUNTANT", "Accountant"),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="school_profile")
    role = models.CharField(max_length=15, choices=ROLE_CHOICES, default="STUDENT")
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    def __str__(self): return f"{self.user} ({self.get_role_display()})"

class AcademicYear(TimeStamped):
    name = models.CharField(max_length=20, unique=True, help_text="Example: 2026")
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)
    def __str__(self): return self.name

class SchoolClass(TimeStamped):
    name = models.CharField(max_length=30, unique=True, help_text="Class 6, Class 7 ... Class 10")
    numeric_level = models.PositiveSmallIntegerField(unique=True)
    def __str__(self): return self.name
    class Meta: ordering = ["numeric_level"]

class StudentGroup(TimeStamped):
    name = models.CharField(max_length=40, unique=True, help_text="General, Science, Humanities, Business Studies")
    def __str__(self): return self.name

class Section(TimeStamped):
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE, related_name="sections")
    name = models.CharField(max_length=20)
    group = models.ForeignKey(StudentGroup, on_delete=models.SET_NULL, null=True, blank=True)
    class Meta:
        unique_together = ("school_class", "name", "group")
        ordering = ["school_class__numeric_level", "name"]
    def __str__(self): return f"{self.school_class} - {self.name}" + (f" ({self.group})" if self.group else "")

class Subject(TimeStamped):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    bangla_name = models.CharField(max_length=100, blank=True)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE, related_name="subjects")
    is_optional = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    def __str__(self): return f"{self.name} - {self.school_class}"

class Teacher(TimeStamped):
    DESIGNATION = [
        ("HEAD", "Head Teacher"), ("ASSISTANT_HEAD", "Assistant Head Teacher"),
        ("SENIOR", "Senior Teacher"), ("ASSISTANT", "Assistant Teacher"),
        ("GUEST", "Guest Teacher"), ("STAFF", "Other Staff"),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="teacher_record")
    employee_id = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=120)
    bangla_name = models.CharField(max_length=120, blank=True)
    designation = models.CharField(max_length=20, choices=DESIGNATION, default="ASSISTANT")
    department = models.CharField(max_length=80, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    gender = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    joining_date = models.DateField(null=True, blank=True)
    qualification = models.CharField(max_length=200, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return f"{self.full_name} ({self.employee_id})"

class Guardian(TimeStamped):
    RELATION = [("FATHER","Father"),("MOTHER","Mother"),("BROTHER","Brother"),("SISTER","Sister"),("OTHER","Other")]
    full_name = models.CharField(max_length=120)
    relation = models.CharField(max_length=15, choices=RELATION, default="FATHER")
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    occupation = models.CharField(max_length=100, blank=True)
    national_id = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    def __str__(self): return f"{self.full_name} - {self.phone}"
    user = models.OneToOneField(
    User,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="guardian_record"
)

class Student(TimeStamped):
    GENDER = [("MALE","Male"),("FEMALE","Female"),("OTHER","Other")]
    STATUS = [("ACTIVE","Active"),("INACTIVE","Inactive"),("TRANSFERRED","Transferred"),("GRADUATED","Graduated")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="student_record")
    student_id = models.CharField(max_length=30, unique=True)
    admission_number = models.CharField(max_length=30, blank=True)
    full_name = models.CharField(max_length=120)
    bangla_name = models.CharField(max_length=120, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER, blank=True)
    religion = models.CharField(max_length=40, blank=True)
    blood_group = models.CharField(max_length=5, blank=True)
    birth_registration_no = models.CharField(max_length=40, blank=True)
    class_name = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="students")
    section = models.ForeignKey(Section, on_delete=models.PROTECT, related_name="students", null=True, blank=True)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, related_name="students")
    roll_number = models.PositiveIntegerField()
    group = models.ForeignKey(StudentGroup, on_delete=models.SET_NULL, null=True, blank=True)
    guardian = models.ForeignKey(Guardian, on_delete=models.PROTECT, related_name="children", null=True, blank=True)
    present_address = models.TextField(blank=True)
    permanent_address = models.TextField(blank=True)
    previous_school = models.CharField(max_length=150, blank=True)
    admission_date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=15, choices=STATUS, default="ACTIVE")
    class Meta:
        ordering = ["class_name__numeric_level", "section__name", "roll_number"]
        unique_together = ("class_name", "section", "academic_year", "roll_number")
    def __str__(self): return f"{self.full_name} - {self.student_id}"

class SubjectTeacher(TimeStamped):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name="assignments")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    class Meta: unique_together = ("teacher", "subject", "section", "academic_year")
    def __str__(self): return f"{self.teacher} teaches {self.subject} ({self.section})"

class ClassRoutine(TimeStamped):
    DAYS = [(str(i), d) for i, d in enumerate(["Saturday","Sunday","Monday","Tuesday","Wednesday","Thursday","Friday"])]
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    day = models.CharField(max_length=1, choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=30, blank=True)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    def __str__(self): return f"{self.section} {self.get_day_display()} {self.start_time}"

class Attendance(TimeStamped):
    STATUS = [("PRESENT","Present"),("ABSENT","Absent"),("LATE","Late"),("LEAVE","Leave")]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attendance_records")
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=10, choices=STATUS, default="PRESENT")
    marked_by = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True)
    remarks = models.CharField(max_length=200, blank=True)
    class Meta: unique_together = ("student", "date")
    def __str__(self): return f"{self.student} - {self.date} - {self.status}"

class TeacherAttendance(TimeStamped):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=10, choices=Attendance.STATUS, default="PRESENT")
    remarks = models.CharField(max_length=200, blank=True)
    class Meta: unique_together = ("teacher", "date")
    def __str__(self): return f"{self.teacher} - {self.date}"

class Exam(TimeStamped):
    TYPES = [("HALF_YEARLY","Half Yearly"),("ANNUAL","Annual"),("TEST","Test"),("MODEL","Model Test"),("PRE_TEST","Pre-Test"),("SSC","SSC")]
    name = models.CharField(max_length=100)
    exam_type = models.CharField(max_length=20, choices=TYPES)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    def __str__(self): return f"{self.name} - {self.school_class}"

class ExamMark(TimeStamped):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="marks")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="exam_marks")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT)
    written = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    mcq = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    practical = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    grade = models.CharField(max_length=3, blank=True)
    grade_point = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    def save(self, *args, **kwargs):
        self.total = self.written + self.mcq + self.practical
        self.grade, self.grade_point = grade_from_marks(self.total)
        super().save(*args, **kwargs)
    class Meta: unique_together = ("exam", "student", "subject")
    def __str__(self): return f"{self.student} / {self.exam} / {self.subject}"

class ResultSummary(TimeStamped):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    total_marks = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    gpa = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    final_grade = models.CharField(max_length=3, blank=True)
    is_pass = models.BooleanField(default=False)
    remarks = models.CharField(max_length=200, blank=True)
    class Meta: unique_together = ("exam", "student")
    def __str__(self): return f"{self.student} - {self.exam} GPA {self.gpa}"

class PromotionRecord(TimeStamped):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    from_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="promotions_from")
    to_class = models.ForeignKey(SchoolClass, on_delete=models.PROTECT, related_name="promotions_to")
    from_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, related_name="promotions_from")
    to_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, related_name="promotions_to")
    promoted_on = models.DateField(default=timezone.localdate)
    note = models.TextField(blank=True)
    def __str__(self): return f"{self.student}: {self.from_class} to {self.to_class}"

class Notice(TimeStamped):
    AUDIENCE = [("ALL","Everyone"),("STUDENT","Students"),("PARENT","Parents"),("TEACHER","Teachers")]
    title = models.CharField(max_length=180)
    body = models.TextField()
    audience = models.CharField(max_length=10, choices=AUDIENCE, default="ALL")
    publish_date = models.DateField(default=timezone.localdate)
    attachment = models.FileField(upload_to="notices/", blank=True, null=True)
    is_published = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self): return self.title

class SchoolEvent(TimeStamped):
    title = models.CharField(max_length=120)
    event_date = models.DateField()
    description = models.TextField(blank=True)
    event_type = models.CharField(max_length=40, blank=True, help_text="Holiday, cultural event, sports, meeting etc.")
    def __str__(self): return f"{self.title} ({self.event_date})"

class FeeType(TimeStamped):
    name = models.CharField(max_length=80, unique=True, help_text="Tuition, admission, session, exam, sports, library")
    def __str__(self): return self.name

class StudentFee(TimeStamped):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="fees")
    fee_type = models.ForeignKey(FeeType, on_delete=models.PROTECT)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT)
    month = models.CharField(max_length=20, blank=True, help_text="Optional: January, February...")
    amount = models.DecimalField(max_digits=9, decimal_places=2)
    due_date = models.DateField(null=True, blank=True)
    is_paid = models.BooleanField(default=False)
    def __str__(self): return f"{self.student} - {self.fee_type} - {self.amount}"

class Payment(TimeStamped):
    METHODS = [("CASH","Cash"),("BKASH","bKash"),("NAGAD","Nagad"),("ROCKET","Rocket"),("BANK","Bank"),("OTHER","Other")]
    fee = models.ForeignKey(StudentFee, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=9, decimal_places=2)
    paid_on = models.DateField(default=timezone.localdate)
    method = models.CharField(max_length=10, choices=METHODS, default="CASH")
    transaction_id = models.CharField(max_length=80, blank=True)
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self): return f"{self.fee} payment {self.amount}"

class Book(TimeStamped):
    isbn = models.CharField(max_length=30, blank=True)
    title = models.CharField(max_length=180)
    author = models.CharField(max_length=120, blank=True)
    category = models.CharField(max_length=80, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    available = models.PositiveIntegerField(default=1)
    def __str__(self): return self.title

class BookIssue(TimeStamped):
    book = models.ForeignKey(Book, on_delete=models.PROTECT)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    issue_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    fine = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    def __str__(self): return f"{self.book} -> {self.student}"

class SalaryPayment(TimeStamped):
    teacher = models.ForeignKey(Teacher, on_delete=models.PROTECT)
    month = models.CharField(max_length=20)
    year = models.PositiveIntegerField()
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2)
    allowance = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    deduction = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    paid_on = models.DateField(null=True, blank=True)
    note = models.TextField(blank=True)
    def __str__(self): return f"{self.teacher} - {self.month} {self.year}"

class Expense(TimeStamped):
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=80, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    expense_date = models.DateField(default=timezone.localdate)
    note = models.TextField(blank=True)
    def __str__(self): return f"{self.title} - {self.amount}"

def grade_from_marks(marks):
    if marks >= 80: return "A+", Decimal("5.00")
    if marks >= 70: return "A", Decimal("4.00")
    if marks >= 60: return "A-", Decimal("3.50")
    if marks >= 50: return "B", Decimal("3.00")
    if marks >= 40: return "C", Decimal("2.00")
    if marks >= 33: return "D", Decimal("1.00")
    return "F", Decimal("0.00")
