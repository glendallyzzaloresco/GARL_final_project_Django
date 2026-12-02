from django.test import TestCase
from django.urls import reverse
from .models import Student, Teacher


class InformationPageTests(TestCase):
    def test_root_redirects_to_home(self):
        response = self.client.get('/')

        self.assertRedirects(response, reverse('home'))

    def test_home_page_shows_navigation_and_student_actions(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'students/home.html')
        self.assertContains(response, 'School records,')
        self.assertContains(response, reverse('student_list'))
        self.assertContains(response, reverse('teacher_list'))
        self.assertContains(response, reverse('about'))

    def test_about_page_explains_system_sections(self):
        response = self.client.get(reverse('about'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'students/about.html')
        self.assertContains(response, 'Student records')
        self.assertContains(response, 'Teacher directory')


class StudentCrudViewTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            first_name='Alex',
            middle_name='J',
            last_name='Rivera',
            age=20,
            course='Computer Science',
            email='alex@example.com',
            year_level=2,
            student_id='23-SC-S001',
        )

    def test_student_form_shows_student_id_example(self):
        response = self.client.get(reverse('student_create'))

        self.assertContains(response, 'placeholder="e.g. 23-SC-S001"')
        self.assertEqual(
            response.context['form']['student_id'].value(),
            '23-SC-S002',
        )

    def test_update_student(self):
        response = self.client.post(
            reverse('student_update', args=[self.student.pk]),
            {
                'first_name': 'Alex',
                'middle_name': 'T',
                'last_name': 'Rivera Updated',
                'age': 21,
                'course': 'Information Systems',
                'email': 'alex.updated@example.com',
                'year_level': 3,
                'student_id': '23-SC-S001',
            },
            follow=True,
        )

        self.assertRedirects(response, reverse('student_list'))
        self.assertContains(response, 'Student updated successfully.')
        self.student.refresh_from_db()
        self.assertEqual(self.student.full_name, 'Alex T Rivera Updated')
        self.assertEqual(self.student.year_level, 3)

    def test_create_student_shows_success_message(self):
        response = self.client.post(
            reverse('student_create'),
            {
                'first_name': 'Taylor',
                'middle_name': '',
                'last_name': 'Morgan',
                'age': 19,
                'course': 'Computer Science',
                'email': 'taylor@example.com',
                'year_level': 1,
                'student_id': '23-SC-S002',
            },
            follow=True,
        )

        self.assertRedirects(response, reverse('student_list'))
        self.assertContains(response, 'Student added successfully.')

    def test_student_list_shows_update_and_delete_links(self):
        response = self.client.get(reverse('student_list'))

        self.assertContains(response, 'Alex J Rivera')
        self.assertContains(response, 'Student table pagination')
        self.assertContains(response, 'Showing 1–1 of 1 students')
        self.assertContains(response, 'aria-disabled="true">Next</span>')
        self.assertContains(
            response,
            reverse('student_update', args=[self.student.pk]),
        )
        self.assertContains(
            response,
            reverse('student_delete', args=[self.student.pk]),
        )

    def test_delete_requires_confirmation_then_deletes(self):
        delete_url = reverse('student_delete', args=[self.student.pk])

        response = self.client.get(delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

        response = self.client.post(delete_url, follow=True)

        self.assertRedirects(response, reverse('student_list'))
        self.assertContains(response, 'Student deleted successfully.')
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())

    def test_student_list_filters_by_course_and_paginates(self):
        for index in range(10):
            Student.objects.create(
                first_name='Computer',
                last_name=f'Student {index}',
                age=20,
                course='Computer Science',
                email=f'computer{index}@example.com',
                student_id=f'23-SC-S{index + 2:03d}',
            )
        Student.objects.create(
            first_name='Art',
            last_name='Student',
            age=20,
            course='Fine Arts',
            email='art@example.com',
            student_id='23-SC-S012',
        )

        response = self.client.get(
            reverse('student_list'),
            {'course': 'Computer Science'},
        )

        self.assertEqual(response.context['total_count'], 11)
        self.assertEqual(len(response.context['students']), 10)
        self.assertTrue(response.context['page_obj'].has_next())
        self.assertTrue(
            all(
                student.course == 'Computer Science'
                for student in response.context['students']
            )
        )

    def test_new_student_course_appears_in_filter_and_can_be_selected(self):
        Student.objects.create(
            first_name='Taylor',
            last_name='Morgan',
            age=19,
            course='Fine Arts',
            email='taylor.arts@example.com',
            student_id='23-SC-S002',
        )

        response = self.client.get(reverse('student_list'))

        self.assertContains(response, 'value="Fine Arts"')
        filtered_response = self.client.get(
            reverse('student_list'),
            {'course': 'Fine Arts'},
        )

        self.assertEqual(filtered_response.context['total_count'], 1)
        self.assertEqual(
            [student.course for student in filtered_response.context['students']],
            ['Fine Arts'],
        )

    def test_middle_name_is_limited_to_two_characters(self):
        response = self.client.post(
            reverse('student_create'),
            {
                'first_name': 'Taylor',
                'middle_name': 'ABC',
                'last_name': 'Morgan',
                'age': 19,
                'course': 'Computer Science',
                'email': 'long.middle@example.com',
                'year_level': 1,
                'student_id': '23-SC-S002',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Student.objects.filter(email='long.middle@example.com').exists()
        )


class TeacherCrudViewTests(TestCase):
    def setUp(self):
        self.teacher = Teacher.objects.create(
            first_name='Jordan',
            middle_name='M',
            last_name='Lee',
            employee_id='23-SC-E001',
            email='jordan@example.com',
            department='Science',
            specialization='Biology',
        )

    def teacher_data(self, **overrides):
        data = {
            'first_name': 'Jordan',
            'middle_name': 'M',
            'last_name': 'Lee',
            'employee_id': '23-SC-E001',
            'email': 'jordan@example.com',
            'department': 'Science',
            'specialization': 'Biology',
        }
        data.update(overrides)
        return data

    def test_create_teacher_and_auto_increment_employee_id(self):
        response = self.client.get(reverse('teacher_create'))
        self.assertEqual(
            response.context['form']['employee_id'].value(),
            '23-SC-E002',
        )
        self.assertNotContains(response, 'Contact number')
        self.assertNotContains(response, 'Date hired')

        response = self.client.post(
            reverse('teacher_create'),
            self.teacher_data(
                first_name='Taylor',
                middle_name='',
                last_name='Morgan',
                employee_id='23-SC-E002',
                email='taylor@example.com',
            ),
            follow=True,
        )

        self.assertRedirects(response, reverse('teacher_list'))
        self.assertContains(response, 'Teacher added successfully.')
        self.assertTrue(
            Teacher.objects.filter(employee_id='23-SC-E002').exists()
        )

    def test_update_teacher_fields_and_employee_id(self):
        response = self.client.post(
            reverse('teacher_update', args=[self.teacher.pk]),
            self.teacher_data(
                employee_id='23-SC-E2001',
                department='Engineering',
            ),
            follow=True,
        )

        self.assertRedirects(response, reverse('teacher_list'))
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.employee_id, '23-SC-E2001')
        self.assertEqual(self.teacher.department, 'Engineering')

    def test_teacher_email_and_employee_id_must_be_unique(self):
        duplicate_email = self.client.post(
            reverse('teacher_create'),
            self.teacher_data(
                first_name='Taylor',
                employee_id='23-SC-E002',
            ),
        )
        self.assertEqual(duplicate_email.status_code, 200)
        self.assertEqual(Teacher.objects.count(), 1)

        duplicate_id = self.client.post(
            reverse('teacher_create'),
            self.teacher_data(
                first_name='Taylor',
                employee_id='23-SC-E001',
                email='taylor@example.com',
            ),
        )
        self.assertEqual(duplicate_id.status_code, 200)
        self.assertEqual(Teacher.objects.count(), 1)

    def test_teacher_delete_requires_confirmation_then_deletes(self):
        delete_url = reverse('teacher_delete', args=[self.teacher.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(Teacher.objects.filter(pk=self.teacher.pk).exists())

        response = self.client.post(delete_url, follow=True)

        self.assertRedirects(response, reverse('teacher_list'))
        self.assertContains(response, 'Teacher deleted successfully.')
        self.assertFalse(Teacher.objects.filter(pk=self.teacher.pk).exists())

    def test_teacher_list_paginates_and_displays_full_name(self):
        for index in range(10):
            Teacher.objects.create(
                first_name=f'Teacher{index}',
                employee_id=f'23-SC-E{2000 + index:03d}',
                email=f'teacher{index}@example.com',
                department='Science',
                specialization='Physics',
            )

        response = self.client.get(reverse('teacher_list'))

        self.assertEqual(response.context['total_count'], 11)
        self.assertEqual(len(response.context['teachers']), 10)
        self.assertTrue(response.context['page_obj'].has_next())
        self.assertContains(response, 'Jordan M Lee')
        self.assertContains(response, 'Teacher table pagination')
        self.assertContains(response, 'records-card')

    def test_teacher_list_filters_by_department_and_keeps_filter_in_pagination(self):
        for index in range(11):
            Teacher.objects.create(
                first_name=f'EducationTeacher{index}',
                employee_id=f'23-SC-E{3000 + index:03d}',
                email=f'education{index}@example.com',
                department='Education',
                specialization='Teaching',
            )

        response = self.client.get(
            reverse('teacher_list'),
            {'department': 'Education'},
        )

        self.assertEqual(response.context['total_count'], 11)
        self.assertEqual(len(response.context['teachers']), 10)
        self.assertTrue(response.context['page_obj'].has_next())
        self.assertTrue(
            all(
                teacher.department == 'Education'
                for teacher in response.context['teachers']
            )
        )
        self.assertContains(response, 'value="Education" selected')
        self.assertContains(response, 'department=Education&amp;page=2')

    def test_employee_id_must_use_format(self):
        response = self.client.post(
            reverse('teacher_create'),
            self.teacher_data(
                first_name='Taylor',
                employee_id='2',
                email='taylor@example.com',
            ),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Teacher.objects.filter(email='taylor@example.com').exists()
        )
