
from functools import wraps

from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404

from .models import *


# ==========================================
# PUBLIC HOMEPAGE
# ==========================================

def home(request):
    notices = Notice.objects.filter(
        is_published=True
    ).order_by("-publish_date")[:5]

    teachers = Teacher.objects.filter(
        is_active=True
    )[:6]

    return render(request, "school/home.html", {
        "notices": notices,
        "teachers": teachers,
    })


# ==========================================
# ROLE CHECK SYSTEM
# ==========================================

def check_role(user, required_role):

    profile = getattr(user, "school_profile", None)

    if required_role == "ADMIN":
        return (
            user.is_superuser
            or (
                profile is not None
                and profile.role == "ADMIN"
            )
        )

    elif required_role == "TEACHER":
        teacher = getattr(user, "teacher_record", None)

        return (
            profile is not None
            and profile.role == "TEACHER"
            and teacher is not None
            and teacher.is_active
        )

    elif required_role == "STUDENT":
        student = getattr(user, "student_record", None)

        return (
            profile is not None
            and profile.role == "STUDENT"
            and student is not None
            and student.status == "ACTIVE"
        )

    # Parent permission
    elif required_role == "PARENT":
        guardian = getattr(user, "guardian_record", None)

        return (
            profile is not None
            and profile.role == "PARENT"
            and guardian is not None
        )

    return False


# ==========================================
# ROLE BASED LOGIN SYSTEM
# ==========================================

def role_login(request, required_role, template_name, redirect_url):

    if request.user.is_authenticated:
        if check_role(request.user, required_role):
            return redirect(redirect_url)

    form = AuthenticationForm(
        request=request,
        data=request.POST or None
    )

    if request.method == "POST" and form.is_valid():

        user = form.get_user()

        if check_role(user, required_role):
            login(request, user)
            return redirect(redirect_url)

        form.add_error(
            None,
            "You are not authorized to access this login portal."
        )

    return render(request, template_name, {
        "form": form,
        "role": required_role,
    })


# ==========================================
# ADMIN LOGIN
# ==========================================

def admin_login(request):
    return role_login(
        request,
        "ADMIN",
        "registration/admin_login.html",
        "dashboard"
    )


# ==========================================
# TEACHER LOGIN
# ==========================================

def teacher_login(request):
    return role_login(
        request,
        "TEACHER",
        "registration/teacher_login.html",
        "teacher_dashboard"
    )


# ==========================================
# STUDENT LOGIN
# ==========================================

def student_login(request):
    return role_login(
        request,
        "STUDENT",
        "registration/student_login.html",
        "student_dashboard"
    )


# ==========================================
# PARENT LOGIN
# ==========================================

def parent_login(request):
    return role_login(
        request,
        "PARENT",
        "registration/parent_login.html",
        "parent_dashboard"
    )


# ==========================================
# ROLE PERMISSION SYSTEM
# ==========================================

def role_required(required_role):

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            if not request.user.is_authenticated:

                login_pages = {
                    "ADMIN": "admin_login",
                    "TEACHER": "teacher_login",
                    "STUDENT": "student_login",
                    "PARENT": "parent_login",
                }

                return redirect(login_pages[required_role])

            if not check_role(request.user, required_role):
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@role_required("ADMIN")
def dashboard(request):

    context = {

        "student_count": Student.objects.filter(
            status="ACTIVE"
        ).count(),

        "teacher_count": Teacher.objects.filter(
            is_active=True
        ).count(),

        "class_count": SchoolClass.objects.count(),

        "notice_count": Notice.objects.filter(
            is_published=True
        ).count(),

        "recent_students": Student.objects.select_related(
            "class_name",
            "section"
        ).order_by("-created_at")[:6],

        "recent_notices": Notice.objects.filter(
            is_published=True
        ).order_by("-publish_date")[:5],

        "module_groups": [

            (
                "Academic",
                [
                    ("students", "Students"),
                    ("teachers", "Teacher List"),
                    ("classes", "Classes & Sections"),
                    ("subjects", "Subjects"),
                    ("routine", "Class Routine"),
                    ("exams", "Examinations"),
                    ("marks", "Marks & Grades"),
                    ("results", "Results"),
                    ("promotions", "Student Promotion"),
                ]
            ),

            (
                "Attendance",
                [
                    ("student-attendance", "Student Attendance"),
                    ("teacher-attendance", "Teacher Attendance"),
                ]
            ),

            (
                "Communication",
                [
                    ("notices", "Notices"),
                    ("events", "Holidays & Events"),
                ]
            ),

            (
                "Finance",
                [
                    ("fees", "Fees & Dues"),
                    ("payments", "Payments"),
                    ("salary", "Teacher Salary"),
                    ("expenses", "Expenses"),
                ]
            ),

            (
                "Library",
                [
                    ("library", "Books"),
                    ("book-issues", "Book Issue / Return"),
                ]
            ),
        ]
    }

    return render(
        request,
        "school/dashboard.html",
        context
    )


# ==========================================
# TEACHER DASHBOARD
# ==========================================

@role_required("TEACHER")
def teacher_dashboard(request):

    teacher = get_object_or_404(
        Teacher,
        user=request.user,
        is_active=True
    )

    assignments = SubjectTeacher.objects.filter(
        teacher=teacher
    ).select_related(
        "subject",
        "section",
        "academic_year"
    )

    notices = Notice.objects.filter(
        is_published=True,
        audience__in=["ALL", "TEACHER"]
    ).order_by("-publish_date")

    context = {

        "teacher": teacher,

        "assignments": assignments,

        "assignment_count": assignments.count(),

        "notice_count": notices.count(),

        "recent_notices": notices[:5],

        "attendance_count": TeacherAttendance.objects.filter(
            teacher=teacher
        ).count(),

        "recent_attendance": TeacherAttendance.objects.filter(
            teacher=teacher
        ).order_by("-date")[:10],
    }

    return render(
        request,
        "school/teacher_dashboard.html",
        context
    )


# ==========================================
# STUDENT DASHBOARD
# ==========================================

@role_required("STUDENT")
def student_dashboard(request):

    student = get_object_or_404(
        Student.objects.select_related(
            "class_name",
            "section",
            "academic_year"
        ),
        user=request.user,
        status="ACTIVE"
    )

    marks = student.exam_marks.select_related(
        "exam",
        "subject"
    ).order_by("-created_at")[:10]

    attendance = student.attendance_records.order_by(
        "-date"
    )[:10]

    fees = student.fees.select_related(
        "fee_type"
    ).order_by("-created_at")[:10]

    notices = Notice.objects.filter(
        is_published=True,
        audience__in=["ALL", "STUDENT"]
    ).order_by("-publish_date")[:5]

    context = {

        "student": student,
        "marks": marks,
        "attendance": attendance,
        "fees": fees,
        "notices": notices,
    }

    return render(
        request,
        "school/student_dashboard.html",
        context
    )


# ==========================================
# PARENT DASHBOARD
# ==========================================

@role_required("PARENT")
def parent_dashboard(request):

    guardian = get_object_or_404(
        Guardian,
        user=request.user
    )

    children = guardian.children.select_related(
        "class_name",
        "section",
        "academic_year"
    ).all()

    children_data = []

    for student in children:

        marks = student.exam_marks.select_related(
            "exam",
            "subject"
        ).order_by("-created_at")[:10]

        attendance = student.attendance_records.order_by(
            "-date"
        )[:10]

        fees = student.fees.select_related(
            "fee_type"
        ).order_by("-created_at")[:10]

        payments = Payment.objects.filter(
            fee__student=student
        ).select_related(
            "fee",
            "fee__fee_type"
        ).order_by("-paid_on")[:10]

        results = ResultSummary.objects.filter(
            student=student
        ).select_related(
            "exam"
        ).order_by("-created_at")[:10]

        children_data.append({
            "student": student,
            "marks": marks,
            "attendance": attendance,
            "fees": fees,
            "payments": payments,
            "results": results,
        })

    notices = Notice.objects.filter(
        is_published=True,
        audience__in=["ALL", "PARENT"]
    ).order_by("-publish_date")[:5]

    context = {
        "guardian": guardian,
        "children_data": children_data,
        "notices": notices,
    }

    return render(
        request,
        "school/parent_dashboard.html",
        context
    )


# ==========================================
# ADMIN MODULE CONFIGURATION
# ==========================================

MODULES = {

    "students": (
        "Students",
        Student,
        [
            "student_id",
            "full_name",
            "class_name",
            "section",
            "roll_number",
            "status"
        ]
    ),

    "teachers": (
        "Teacher Directory",
        Teacher,
        [
            "employee_id",
            "full_name",
            "designation",
            "department",
            "phone",
            "is_active"
        ]
    ),

    "classes": (
        "Classes & Sections",
        Section,
        [
            "school_class",
            "name",
            "group"
        ]
    ),

    "subjects": (
        "Subjects",
        Subject,
        [
            "code",
            "name",
            "school_class",
            "is_optional"
        ]
    ),

    "routine": (
        "Class Routine",
        ClassRoutine,
        [
            "section",
            "subject",
            "teacher",
            "day",
            "start_time",
            "end_time"
        ]
    ),

    "student-attendance": (
        "Student Attendance",
        Attendance,
        [
            "student",
            "date",
            "status"
        ]
    ),

    "teacher-attendance": (
        "Teacher Attendance",
        TeacherAttendance,
        [
            "teacher",
            "date",
            "status"
        ]
    ),

    "exams": (
        "Examinations",
        Exam,
        [
            "name",
            "exam_type",
            "school_class",
            "academic_year",
            "start_date"
        ]
    ),

    "marks": (
        "Marks & Grades",
        ExamMark,
        [
            "exam",
            "student",
            "subject",
            "total",
            "grade",
            "grade_point"
        ]
    ),

    "results": (
        "Result Summaries",
        ResultSummary,
        [
            "exam",
            "student",
            "total_marks",
            "gpa",
            "final_grade",
            "is_pass"
        ]
    ),

    "promotions": (
        "Student Promotions",
        PromotionRecord,
        [
            "student",
            "from_class",
            "to_class",
            "from_year",
            "to_year"
        ]
    ),

    "notices": (
        "Notices",
        Notice,
        [
            "title",
            "audience",
            "publish_date",
            "is_published"
        ]
    ),

    "events": (
        "Holiday & Events Calendar",
        SchoolEvent,
        [
            "title",
            "event_date",
            "event_type"
        ]
    ),

    "fees": (
        "Student Fees",
        StudentFee,
        [
            "student",
            "fee_type",
            "month",
            "amount",
            "due_date",
            "is_paid"
        ]
    ),

    "payments": (
        "Payments",
        Payment,
        [
            "fee",
            "amount",
            "paid_on",
            "method",
            "transaction_id"
        ]
    ),

    "library": (
        "Library Books",
        Book,
        [
            "title",
            "author",
            "category",
            "quantity",
            "available"
        ]
    ),

    "book-issues": (
        "Book Issue & Return",
        BookIssue,
        [
            "book",
            "student",
            "issue_date",
            "due_date",
            "return_date",
            "fine"
        ]
    ),

    "salary": (
        "Teacher Salary",
        SalaryPayment,
        [
            "teacher",
            "month",
            "year",
            "basic_salary",
            "allowance",
            "deduction",
            "paid_on"
        ]
    ),

    "expenses": (
        "School Expenses",
        Expense,
        [
            "title",
            "category",
            "amount",
            "expense_date"
        ]
    ),
}


# ==========================================
# ADMIN MODULE LIST
# ==========================================

@role_required("ADMIN")
def module_list(request, module):

    if module not in MODULES:
        raise Http404("Module not found")

    title, model, fields = MODULES[module]

    qs = model.objects.all()

    if module == "students":
        qs = qs.select_related(
            "class_name",
            "section",
            "academic_year"
        )

    if module == "teachers":
        qs = qs.filter(
            is_active=True
        )

    if module == "notices":
        qs = qs.order_by("-publish_date")

    if module == "student-attendance":
        qs = qs.select_related(
            "student"
        ).order_by("-date")

    if module == "marks":
        qs = qs.select_related(
            "student",
            "exam",
            "subject"
        )

    if module == "routine":
        qs = qs.select_related(
            "teacher",
            "subject",
            "section"
        )

    rows = []

    for obj in qs[:250]:
        rows.append([
            str(getattr(obj, field))
            for field in fields
        ])

    return render(
        request,
        "school/module_list.html",
        {
            "title": title,
            "fields": fields,
            "rows": rows,
            "module": module,
            "count": qs.count(),
        }
    )


# ==========================================
# STUDENT DETAILS - ADMIN ONLY
# ==========================================

@role_required("ADMIN")
def student_detail(request, pk):

    student = get_object_or_404(
        Student.objects.select_related(
            "class_name",
            "section",
            "academic_year",
            "guardian"
        ),
        pk=pk
    )

    marks = student.exam_marks.select_related(
        "exam",
        "subject"
    ).order_by("-exam__start_date")[:30]

    attendance = student.attendance_records.order_by(
        "-date"
    )[:20]

    fees = student.fees.select_related(
        "fee_type"
    ).order_by("-created_at")[:20]

    return render(
        request,
        "school/student_detail.html",
        {
            "student": student,
            "marks": marks,
            "attendance": attendance,
            "fees": fees,
        }
    )
