# Feature scope and alignment

## From the submitted Requirement Analysis (CSE 3324)
The source document describes a web application for Bangladeshi high schools, Classes 6–10. Its initial modules include student admission/management, teacher management, class/section, student/teacher attendance, subjects/routine, exams, marks/results, GPA/grades, report cards, promotion, notices, student/guardian portal, authentication/roles, dashboards and reports.

## From the supplied Use Case Diagram
Actors: Student, Parent, Teacher and Administrator.
Use cases represented: create user account, login/logout, view result, view academic report, monitor student progress, assign subject to teacher, send SMS/email to parents, upload attendance, upload marks and view attendance.

## Additional Bangladesh-school-oriented scope
This starter adds guardian contacts, Bangla names, birth registration number, groups, SSC exam category, fees with bKash/Nagad/Rocket/bank/cash payment method labels, library, staff designations, salary, expenses, holiday/event calendar and book lending.

## Deliberate limitations
- The starter uses Django Admin for record creation/editing to keep the first version reliable and easy to demonstrate.
- Role labels are stored in UserProfile, but detailed object-level permissions and separate student/parent portals should be implemented before real deployment.
- SSC board registration, board result import, automated SMS, online payment settlement, biometric attendance and government EMIS integration are not connected.
- Grade thresholds are starter defaults only. Confirm the current grading policy and subject/optional-subject rules before official use.
