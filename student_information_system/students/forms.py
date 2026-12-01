import re

from django import forms
from django.core.exceptions import ValidationError
from .models import Student, Teacher


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'age',
            'course',
            'email',
            'year_level',
            'student_id',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['middle_name'].label = 'Middle name / initial'
        self.fields['middle_name'].help_text = 'Optional; up to 2 characters.'
        self.fields['age'].widget.attrs['min'] = 1
        self.fields['year_level'].widget.attrs['min'] = 1
        self.fields['student_id'].widget.attrs['placeholder'] = 'e.g. SC-23-001'
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def clean_course(self):
        return self.cleaned_data['course'].strip()


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'employee_id',
            'email',
            'department',
            'specialization',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['middle_name'].label = 'Middle name / initial'
        self.fields['middle_name'].help_text = 'Optional; up to 2 characters.'
        self.fields['employee_id'].label = 'Employee ID'
        self.fields['employee_id'].widget.attrs.update({
            'placeholder': 'e.g. 23-SC-E001',
            'pattern': r'23-SC-E\d{3,}',
        })
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        if not self.instance.pk and not self.initial.get('employee_id'):
            highest_number = 0
            for employee_id in Teacher.objects.values_list(
                'employee_id', flat=True
            ):
                match = re.fullmatch(r'23-SC-E(\d{3,})', employee_id)
                if match:
                    highest_number = max(highest_number, int(match.group(1)))
            self.initial['employee_id'] = f'23-SC-E{highest_number + 1:03d}'

    def clean_employee_id(self):
        employee_id = self.cleaned_data['employee_id'].strip().upper()
        if not re.fullmatch(r'23-SC-E\d{3,}', employee_id):
            raise ValidationError('Use the format 23-SC-E001 for the Employee ID.')
        return employee_id