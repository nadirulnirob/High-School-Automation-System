from django.contrib import admin
from .models import *

admin.site.site_header = "Abdur Rahman High School Administration"
admin.site.site_title = "School Management"
admin.site.index_title = "School Management Dashboard"

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "full_name", "class_name", "section", "roll_number", "academic_year", "status")
    list_filter = ("class_name", "section", "academic_year", "status", "gender")
    search_fields = ("student_id", "full_name", "bangla_name", "guardian__full_name", "guardian__phone")
    ordering = ("class_name__numeric_level", "roll_number")

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("employee_id", "full_name", "designation", "department", "phone", "is_active")
    list_filter = ("designation", "department", "is_active")
    search_fields = ("employee_id", "full_name", "phone", "email")

@admin.register(ExamMark)
class ExamMarkAdmin(admin.ModelAdmin):
    list_display = ("exam", "student", "subject", "written", "mcq", "practical", "total", "grade", "grade_point")
    list_filter = ("exam", "subject", "grade")
    search_fields = ("student__full_name", "student__student_id", "subject__name")

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "date", "status", "marked_by")
    list_filter = ("date", "status", "student__class_name", "student__section")
    search_fields = ("student__full_name", "student__student_id")

@admin.register(StudentFee)
class StudentFeeAdmin(admin.ModelAdmin):
    list_display = ("student", "fee_type", "month", "amount", "due_date", "is_paid")
    list_filter = ("fee_type", "academic_year", "is_paid", "month")
    search_fields = ("student__full_name", "student__student_id")

@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ("title", "audience", "publish_date", "is_published")
    list_filter = ("audience", "is_published", "publish_date")
    search_fields = ("title", "body")

admin.site.register([
    UserProfile, AcademicYear, SchoolClass, StudentGroup, Section, Subject, Guardian,
    SubjectTeacher, ClassRoutine, TeacherAttendance, Exam, ResultSummary, PromotionRecord,
    SchoolEvent, FeeType, Payment, Book, BookIssue, SalaryPayment, Expense
])
